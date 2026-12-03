"""Record completed work and still-open right-censored histories."""
from pydantic import BaseModel, Field

from domain.repair_book import Code, Kind


class Observation(BaseModel):
    ref: str = Field(pattern=Code)
    kind: Kind
    observed_days: int = Field(ge=1, le=120)
    done: bool


def record(conn, item):
    return conn.execute("INSERT INTO repair_history VALUES(%s,%s,%s,%s) RETURNING *",
                        (item.ref, item.kind, item.observed_days, item.done)).fetchone()


def samples(conn, kind):
    return conn.execute("SELECT * FROM repair_history WHERE kind=%s ORDER BY ref", (kind,)).fetchall()
