"""FastAPI application exposing the reservation API.

Deployed as an AWS Lambda function behind API Gateway via Mangum.
"""

from __future__ import annotations

import logging
import os
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from mangum import Mangum

from . import __version__
from .models import (
    ErrorResponse,
    Flight,
    HealthResponse,
    Reservation,
    ReservationCreate,
)
from .store import store

logger = logging.getLogger("reservation")
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

# API Gateway will strip the stage prefix, but CloudFront forwards
# /reservation/api/* to the API. We mount routes under /api to match.
app = FastAPI(
    title="Flight Reservation API",
    version=__version__,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

# CORS: in production CloudFront serves both UI and API under the same origin,
# so cross-origin requests should not occur. Allow localhost for dev only.
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,https://maneeshonline.com",
    ).split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """Apply OWASP-recommended security response headers."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Strict-Transport-Security"] = (
        "max-age=63072000; includeSubDomains; preload"
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error processing %s %s", request.method, request.url)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error="internal_error").model_dump(),
    )


@app.get("/api/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse(status="ok", version=__version__)


@app.get("/api/flights", response_model=List[Flight], tags=["flights"])
async def list_flights(
    origin: Optional[str] = None,
    destination: Optional[str] = None,
) -> List[Flight]:
    return store.list_flights(origin=origin, destination=destination)


@app.get("/api/flights/{flight_id}", response_model=Flight, tags=["flights"])
async def get_flight(flight_id: str) -> Flight:
    flight = store.get_flight(flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    return flight


@app.post(
    "/api/reservations",
    response_model=Reservation,
    status_code=status.HTTP_201_CREATED,
    tags=["reservations"],
)
async def create_reservation(payload: ReservationCreate) -> Reservation:
    flight = store.get_flight(payload.flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    try:
        return store.create_reservation(
            flight=flight,
            passenger_name=payload.passenger_name,
            passenger_email=payload.passenger_email,
            seats=payload.seats,
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e


@app.get("/api/reservations", response_model=List[Reservation], tags=["reservations"])
async def list_reservations() -> List[Reservation]:
    return store.list_reservations()


@app.get(
    "/api/reservations/{reservation_id}",
    response_model=Reservation,
    tags=["reservations"],
)
async def get_reservation(reservation_id: str) -> Reservation:
    reservation = store.get_reservation(reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation


@app.delete(
    "/api/reservations/{reservation_id}",
    response_model=Reservation,
    tags=["reservations"],
)
async def cancel_reservation(reservation_id: str) -> Reservation:
    reservation = store.cancel_reservation(reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation


# Lambda entrypoint — API Gateway HTTP API (v2) event format.
handler = Mangum(app, lifespan="off")
