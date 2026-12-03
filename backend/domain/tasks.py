"""Durable product-limit survival estimate."""
from core.errors import DomainError
from domain.forecasts import run as estimate


def run(conn, kind, payload):
    if kind == "repair_date":
        return estimate(conn, payload["code"], payload.get("revision"), payload.get("sample"))
    raise DomainError(422, "Unknown workshop task")
