"""Link the survival curve and its source digest to a specific intake."""
from hashlib import sha256
import json

from psycopg.types.json import Jsonb

from core.errors import DomainError
from domain import history, repair_book, survival


def run(conn, code):
    repair = repair_book.get(conn, code)
    sample = history.samples(conn, repair["kind"])
    stats = survival.curve(sample)
    return conn.execute(
        "INSERT INTO repair_forecasts(repair,stats,sample_hash) VALUES(%s,%s,%s) RETURNING *",
        (code, Jsonb(stats), sha256(json.dumps(sample, sort_keys=True).encode()).hexdigest()),
    ).fetchone()


def get(conn, ident):
    item = conn.execute("SELECT * FROM repair_forecasts WHERE id=%s", (ident,)).fetchone()
    if item is None:
        raise DomainError(404, "Repair forecast not found")
    return item
