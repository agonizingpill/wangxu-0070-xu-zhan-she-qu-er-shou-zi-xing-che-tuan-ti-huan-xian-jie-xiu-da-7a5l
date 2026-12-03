"""Record a real workshop repair and consume its completion evidence."""
from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import repair_book

router = APIRouter(prefix="/repairs", tags=["Repair book"])


@router.post("", status_code=201)
def admit(body: repair_book.Intake, _actor=Depends(allow("operator", "admin"))):
    with transaction() as conn:
        return repair_book.add(conn, body)


@router.get("/{code}")
def detail(code: str, _actor=Depends(allow())):
    with transaction() as conn:
        return repair_book.get(conn, code)


@router.post("/{code}/finish")
def finish(code: str, body: repair_book.Finished, _actor=Depends(allow("admin"))):
    with transaction() as conn:
        return repair_book.finish(conn, code, body.finished)
