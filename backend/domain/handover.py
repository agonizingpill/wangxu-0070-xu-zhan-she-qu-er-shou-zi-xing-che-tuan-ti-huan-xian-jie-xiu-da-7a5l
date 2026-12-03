"""Register physical check-out and receipt with paired evidence."""
from datetime import date

from pydantic import BaseModel, Field

from core.errors import DomainError
from domain import availability, promises, repair_book


class Checkout(BaseModel):
    form_code: str = Field(pattern=repair_book.Code)
    out_day: date


class Return(BaseModel):
    form_code: str = Field(pattern=repair_book.Code)
    returned_on: date
    state_note: str = Field(min_length=6, max_length=220)


def send(conn, ident, body, actor):
    item = promises.get(conn, ident, lock=True)
    availability.spare(conn, item["spare"], lock=True)
    if item["stage"] != "reserved" or not item["starts_on"] <= body.out_day <= item["due_on"]:
        raise DomainError(409, "Standby bike pickup requires a reservation in its actual group window")
    other = conn.execute("SELECT 1 FROM promises WHERE spare=%s AND stage='checked_out'", (item["spare"],)).fetchone()
    if other:
        raise DomainError(409, "Earlier borrower has not returned this standby bicycle")
    conn.execute("UPDATE promises SET stage='checked_out' WHERE id=%s", (ident,))
    return conn.execute("INSERT INTO checkout_slips VALUES(%s,%s,%s,%s) RETURNING *",
                        (ident, body.form_code, body.out_day, actor)).fetchone()


def receive(conn, ident, body, actor):
    item = promises.get(conn, ident, lock=True)
    availability.spare(conn, item["spare"], lock=True)
    earlier = conn.execute("SELECT out_day FROM checkout_slips WHERE promise=%s", (ident,)).fetchone()
    if item["stage"] != "checked_out" or body.returned_on < earlier["out_day"]:
        raise DomainError(409, "Return must follow the recorded physical checkout")
    conn.execute("UPDATE promises SET stage='returned' WHERE id=%s", (ident,))
    slip = conn.execute(
        "INSERT INTO return_slips VALUES(%s,%s,%s,%s,%s) RETURNING *",
        (ident, body.form_code, body.returned_on, body.state_note, actor),
    ).fetchone()
    return dict(slip, overdue=body.returned_on > item["due_on"])
