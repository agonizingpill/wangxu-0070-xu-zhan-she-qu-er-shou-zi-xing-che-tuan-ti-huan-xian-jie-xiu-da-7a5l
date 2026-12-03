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


@router.patch("/reference-repairs/{ref}")
@router.put("/reference-repairs/{ref}")
def correct(ref: str, body: history.Correction, _actor=Depends(allow("admin"))):
    with transaction() as conn:
        return history.correct(conn, ref, body)


@router.post("/repairs/{code}/forecasts", status_code=202)
def estimate(code: str, _actor=Depends(allow("operator", "admin"))):
    with transaction() as conn:
        repair = repair_book.get(conn, code)
        # Capture one coherent cohort now; the worker computes from this
        # snapshot and the generation it belonged to.
        revision = history.revision(conn, repair["kind"], lock=True)
        sample = [dict(row) for row in history.samples(conn, repair["kind"])]
        return enqueue(conn, "repair_date", {
            "code": code, "revision": revision, "sample": sample,
        })


@router.get("/forecasts/{ident}")
def forecast(ident: int, _actor=Depends(allow())):
    with transaction() as conn:
        return forecasts.get(conn, ident)
