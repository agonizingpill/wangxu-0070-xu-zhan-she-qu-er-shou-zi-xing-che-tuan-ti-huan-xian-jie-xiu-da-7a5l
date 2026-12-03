"""Bounds from actual ride commitments and inspected standby bicycles."""
from datetime import date

from pydantic import BaseModel, Field, model_validator

from core.errors import DomainError
from domain.repair_book import Code, Fit


class Ride(BaseModel):
    code: str = Field(pattern=Code)
    route_name: str = Field(min_length=3, max_length=90)
    departure: date
    return_day: date

    @model_validator(mode="after")
    def window(self):
        if self.return_day < self.departure:
            raise ValueError("Ride must end on or after departure")
        return self


class Standby(BaseModel):
    code: str = Field(pattern=Code)
    fit: Fit
    inspection_ref: str = Field(pattern=Code)
    inspected_on: date


def spare(conn, code, *, lock=False):
    sql = "SELECT * FROM spares WHERE code=%s"
    row = conn.execute(sql + (" FOR UPDATE" if lock else ""), (code,)).fetchone()
    if row is None:
        raise DomainError(404, "Standby bicycle not found")
    return row


def ride(conn, code):
    return conn.execute("SELECT * FROM rides WHERE code=%s", (code,)).fetchone()


def add_ride(conn, item):
    return conn.execute("INSERT INTO rides VALUES(%s,%s,%s,%s) RETURNING *",
                        (item.code, item.route_name, item.departure, item.return_day)).fetchone()


def enter(conn, item):
    return conn.execute("INSERT INTO spares VALUES(%s,%s,%s,%s) RETURNING *",
                        (item.code, item.fit, item.inspection_ref, item.inspected_on)).fetchone()


def conflict(conn, code, start, end):
    return conn.execute(
        "SELECT id FROM promises WHERE spare=%s AND (stage='checked_out' "
        "OR (stage='reserved' AND starts_on<=%s AND due_on>=%s)) LIMIT 1",
        (code, end, start),
    ).fetchone()
