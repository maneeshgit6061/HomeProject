"""Pydantic models for the flight reservation API."""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, EmailStr, Field, field_validator


class Flight(BaseModel):
    """Represents a single flight offered by the system."""

    flight_id: str = Field(default_factory=lambda: str(uuid4()))
    airline: str = Field(min_length=2, max_length=64)
    origin: str = Field(min_length=3, max_length=3, description="IATA code")
    destination: str = Field(min_length=3, max_length=3, description="IATA code")
    departure: datetime
    arrival: datetime
    price_usd: float = Field(ge=0)
    seats_available: int = Field(ge=0)

    @field_validator("origin", "destination")
    @classmethod
    def upper_iata(cls, v: str) -> str:
        return v.upper()


class ReservationCreate(BaseModel):
    """Request payload to create a reservation."""

    flight_id: str
    passenger_name: str = Field(min_length=1, max_length=128)
    passenger_email: EmailStr
    seats: int = Field(default=1, ge=1, le=9)


class Reservation(BaseModel):
    """A confirmed reservation record."""

    reservation_id: str = Field(default_factory=lambda: str(uuid4()))
    flight_id: str
    passenger_name: str
    passenger_email: EmailStr
    seats: int
    total_price_usd: float
    status: str = "CONFIRMED"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
