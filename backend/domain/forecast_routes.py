"""Capture censored reference work and request a repair date estimate."""
from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from core.jobs import enqueue
from domain import forecasts, history, repair_book

router = APIRouter(tags=["Survival estimate"])


@router.post("/reference-repairs", status_code=201)
def reference(body: history.Observation, _actor=Depends(allow("admin"))):
    with transaction() as conn:
        return history.record(conn, body)


@router.post("/repairs/{code}/forecasts", status_code=202)
def estimate(code: str, _actor=Depends(allow("operator", "admin"))):
    with transaction() as conn:
        repair_book.get(conn, code)
        return enqueue(conn, "repair_date", {"code": code})


@router.get("/forecasts/{ident}")
def forecast(ident: int, _actor=Depends(allow())):
    with transaction() as conn:
        return forecasts.get(conn, ident)
