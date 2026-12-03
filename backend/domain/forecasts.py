"""Link the survival curve and its source digest to a specific intake."""
from datetime import datetime, timezone
from hashlib import sha256
import json

from psycopg.types.json import Jsonb

from core.errors import DomainError
from domain import history, repair_book, survival


def digest(sample):
    return sha256(json.dumps(sample, sort_keys=True).encode()).hexdigest()


def row_to_json(row):
    """Make a forecast record safe for the job's jsonb result."""
    item = dict(row)
    for name in ("invalidated_at",):
        value = item.get(name)
        if value is not None:
            item[name] = value.isoformat()
    return item


def run(conn, code, revision=None, sample=None):
    """Estimate from the reference cohort captured when the job was queued.

    The shared generation lock orders this insert against corrections: if an
    amendment already committed, the result is recorded but immediately
    retired, so a late answer from an old sample can never back a promise.
    A job queued before snapshots were introduced reads the cohort live.
    """
    repair = repair_book.get(conn, code)
    kind = repair["kind"]
    if sample is None or revision is None:
        revision = history.revision(conn, kind, lock=True)
        sample = [dict(row) for row in history.samples(conn, kind)]
    stats = survival.curve(sample)
    current = history.revision(conn, kind, lock=True)
    superseded = revision != current
    row = conn.execute(
        "INSERT INTO repair_forecasts(repair,stats,sample_hash,sample_revision,invalidated_at) "
        "VALUES(%s,%s,%s,%s,%s) RETURNING *",
        (code, Jsonb(stats), digest(sample), revision,
         datetime.now(timezone.utc) if superseded else None),
    ).fetchone()
    return row_to_json(row)


def get(conn, ident):
    item = conn.execute("SELECT * FROM repair_forecasts WHERE id=%s", (ident,)).fetchone()
    if item is None:
        raise DomainError(404, "Repair forecast not found")
    return item


def ensure_current(conn, quote, kind, *, lock=False):
    """Reject a quote drawn from a cohort that has since been corrected."""
    generation = history.revision(conn, kind, lock=lock)
    if quote["invalidated_at"] is not None or quote["sample_revision"] != generation:
        raise DomainError(409, "This forecast draws on a superseded reference sample")
    return generation
