"""Compose workshop, ride, estimate, and standby handover operations."""
from fastapi import APIRouter

from domain import availability_routes, forecast_routes, promise_routes, repair_routes

router = APIRouter()
for group in (availability_routes, repair_routes, forecast_routes, promise_routes):
    router.include_router(group.router)
