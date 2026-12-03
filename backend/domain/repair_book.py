"""Repair intake and independent real completion record."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from core.errors import DomainError

Code = r"^[A-Z0-9-]{3,30}$"
Kind = Literal["fender", "rack", "lamp_mount"]
Fit = Literal["compact", "regular", "long"]


class Intake(BaseModel):
    code: str = Field(pattern=Code)
    rider: str = Field(pattern=Code)
    own_bike: str = Field(pattern=Code)
    ride: str = Field(pattern=Code)
    admitted: date
    kind: Kind
    fit: Fit


class Finished(BaseModel):
    finished: date


def get(conn, code, *, lock=False):
    sql = "SELECT * FROM repairs WHERE code=%s"
    row = conn.execute(sql + (" FOR UPDATE" if lock else ""), (code,)).fetchone()
    if row is None:
        raise DomainError(404, "Repair intake not found")
    return row


def add(conn, item):
    return conn.execute(
        "INSERT INTO repairs(code,rider,own_bike,ride,admitted,kind,fit) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING *",
        (item.code, item.rider, item.own_bike, item.ride, item.admitted, item.kind, item.fit),
    ).fetchone()


def finish(conn, code, day):
    job = get(conn, code, lock=True)
    if job["state"] != "workshop" or day < job["admitted"]:
        raise DomainError(409, "Repair must be inducted before a valid completion day")
    return conn.execute("UPDATE repairs SET state='ready',finished=%s WHERE code=%s RETURNING *",
                        (day, code)).fetchone()
