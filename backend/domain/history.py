"""Record completed work and still-open right-censored histories."""
from pydantic import BaseModel, Field, model_validator

from core.errors import DomainError
from domain.repair_book import Code, Kind


class Observation(BaseModel):
    ref: str = Field(pattern=Code)
    kind: Kind
    observed_days: int = Field(ge=1, le=120)
    done: bool


class Correction(BaseModel):
    observed_days: int | None = Field(default=None, ge=1, le=120)
    done: bool | None = None

    @model_validator(mode="after")
    def changed(self):
        if self.observed_days is None and self.done is None:
            raise ValueError("Correct at least one of observed_days or done")
        return self


def record(conn, item):
    return conn.execute("INSERT INTO repair_history VALUES(%s,%s,%s,%s) RETURNING *",
                        (item.ref, item.kind, item.observed_days, item.done)).fetchone()


def samples(conn, kind):
    return conn.execute("SELECT * FROM repair_history WHERE kind=%s ORDER BY ref", (kind,)).fetchall()


def revision(conn, kind, *, lock=False):
    """Current generation of a kind's reference cohort.

    A shared lock lets a snapshot reader hold the cohort steady while it
    computes: a correction that changes the cohort must wait for it.
    """
    sql = "SELECT revision FROM reference_generations WHERE kind=%s"
    row = conn.execute(sql + (" FOR SHARE" if lock else ""), (kind,)).fetchone()
    if row is None:
        raise DomainError(409, "Reference cohort is not available")
    return row["revision"]


def correct(conn, ref, item):
    """Amend a reference observation and immediately retire older estimates."""
    existing = conn.execute("SELECT * FROM repair_history WHERE ref=%s FOR UPDATE",
                            (ref,)).fetchone()
    if existing is None:
        raise DomainError(404, "Reference repair not found")
    fields = item.model_dump(exclude_none=True)
    if not fields:
        raise DomainError(409, "Correct at least one of observed_days or done")
    updated = conn.execute(
        "UPDATE repair_history SET "
        + ", ".join(f"{name}=%s" for name in fields)
        + " WHERE ref=%s RETURNING *",
        (*fields.values(), ref),
    ).fetchone()
    generation = conn.execute(
        "UPDATE reference_generations SET revision=revision+1 WHERE kind=%s RETURNING revision",
        (existing["kind"],),
    ).fetchone()["revision"]
    conn.execute(
        "UPDATE repair_forecasts SET invalidated_at=now() "
        "FROM repairs WHERE repairs.code=repair_forecasts.repair AND repairs.kind=%s "
        "AND repair_forecasts.invalidated_at IS NULL",
        (existing["kind"],),
    )
    return dict(updated, revision=generation)
