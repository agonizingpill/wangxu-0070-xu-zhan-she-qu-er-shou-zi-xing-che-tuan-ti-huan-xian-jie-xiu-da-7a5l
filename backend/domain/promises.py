"""Reserve standby equipment only when a defensible repair pledge is possible."""
from datetime import date, timedelta

from pydantic import BaseModel, Field

from core.errors import DomainError
from domain import availability, forecasts, repair_book


class Commitment(BaseModel):
    quote: int = Field(gt=0)
    spare: str = Field(pattern=repair_book.Code)
    promised_by: date


def get(conn, ident, *, lock=False):
    sql = "SELECT * FROM promises WHERE id=%s"
    row = conn.execute(sql + (" FOR UPDATE" if lock else ""), (ident,)).fetchone()
    if row is None:
        raise DomainError(404, "Repair promise not found")
    return row


def reserve(conn, code, body, actor):
    repair = repair_book.get(conn, code, lock=True)
    if repair["state"] != "received":
        raise DomainError(409, "This repair already has an active commitment or is complete")
    # Hold the cohort generation steady while validating the quote: a
    # correction either commits before this snapshot (quote rejected) or
    # waits for this reservation to commit, so first write wins.
    quote = forecasts.get(conn, body.quote)
    duration = quote["stats"]["duration_days"]
    if quote["repair"] != code or duration is None:
        raise DomainError(409, "Promise requires an estimable repair window from its own history")
    forecasts.ensure_current(conn, quote, repair["kind"], lock=True)
    if body.promised_by < repair["admitted"] + timedelta(days=duration):
        raise DomainError(409, "Requested commitment is earlier than the modeled completion threshold")
    travel = availability.ride(conn, repair["ride"])
    if body.promised_by > travel["return_day"]:
        raise DomainError(409, "The promised repair is later than the group's return handover")
    if repair["admitted"] > travel["departure"]:
        raise DomainError(409, "Ride already departed before intake")
    spare = availability.spare(conn, body.spare, lock=True)
    if spare["fit"] != repair["fit"] or not travel["departure"] - timedelta(days=30) <= spare["inspected_on"] <= travel["departure"]:
        raise DomainError(409, "Standby frame fit or workshop inspection does not match this rider")
    if availability.conflict(conn, body.spare, travel["departure"], travel["return_day"]):
        raise DomainError(409, "Standby bicycle is already pledged for this interval")
    if conn.execute(
        "SELECT id FROM promises WHERE rider=%s AND stage='checked_out' LIMIT 1", (repair["rider"],),
    ).fetchone():
        raise DomainError(409, "Rider already has an unreturned standby bicycle")
    conn.execute("UPDATE repairs SET state='workshop' WHERE code=%s", (code,))
    return conn.execute(
        "INSERT INTO promises(repair,spare,quote,rider,starts_on,due_on,return_work,pledged_by) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *",
        (code, body.spare, body.quote, repair["rider"], travel["departure"], travel["return_day"],
         body.promised_by, actor),
    ).fetchone()


def cancel(conn, ident):
    item = get(conn, ident, lock=True)
    if item["stage"] != "reserved":
        raise DomainError(409, "Only a standby reservation that has not left may be cancelled")
    repair = repair_book.get(conn, item["repair"], lock=True)
    if repair["state"] != "workshop":
        raise DomainError(409, "The recorded repair is already complete")
    conn.execute("UPDATE repairs SET state='received' WHERE code=%s", (repair["code"],))
    return conn.execute("UPDATE promises SET stage='cancelled' WHERE id=%s RETURNING *", (ident,)).fetchone()
