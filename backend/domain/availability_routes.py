"""Publish ride dates and available inspected bicycles."""
from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import availability

router = APIRouter(tags=["Ride and spare availability"])


@router.get("/rides")
def rides(_actor=Depends(allow())):
    with transaction() as conn:
        return conn.execute("SELECT * FROM rides ORDER BY departure,code").fetchall()


@router.post("/rides", status_code=201)
def add_ride(body: availability.Ride, _actor=Depends(allow("admin"))):
    with transaction() as conn:
        return availability.add_ride(conn, body)


@router.get("/spares")
def spares(_actor=Depends(allow())):
    with transaction() as conn:
        return conn.execute("SELECT * FROM spares ORDER BY code").fetchall()


@router.post("/spares", status_code=201)
def add_spare(body: availability.Standby, _actor=Depends(allow("admin"))):
    with transaction() as conn:
        return availability.enter(conn, body)
