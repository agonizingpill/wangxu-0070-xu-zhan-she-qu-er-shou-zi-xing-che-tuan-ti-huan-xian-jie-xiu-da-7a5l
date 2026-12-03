"""Make and fulfil a commitment for a specific rider and physical spare."""
from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import handover, promises

router = APIRouter(tags=["Standby commitment"])


@router.post("/repairs/{code}/promises", status_code=201)
def reserve(code: str, body: promises.Commitment, actor=Depends(allow("admin"))):
    with transaction() as conn:
        return promises.reserve(conn, code, body, actor["username"])


@router.get("/promises/{ident}")
def detail(ident: int, _actor=Depends(allow())):
    with transaction() as conn:
        data = promises.get(conn, ident)
        out = conn.execute("SELECT * FROM checkout_slips WHERE promise=%s", (ident,)).fetchone()
        back = conn.execute("SELECT * FROM return_slips WHERE promise=%s", (ident,)).fetchone()
        return {"promise": data, "checkout": out, "return": back}


@router.post("/promises/{ident}/cancel")
def cancel(ident: int, _actor=Depends(allow("admin"))):
    with transaction() as conn:
        return promises.cancel(conn, ident)


@router.post("/promises/{ident}/checkout", status_code=201)
def checkout(ident: int, body: handover.Checkout, actor=Depends(allow("operator", "admin"))):
    with transaction() as conn:
        return handover.send(conn, ident, body, actor["username"])


@router.post("/promises/{ident}/return", status_code=201)
def return_spare(ident: int, body: handover.Return, actor=Depends(allow("operator", "admin"))):
    with transaction() as conn:
        return handover.receive(conn, ident, body, actor["username"])
