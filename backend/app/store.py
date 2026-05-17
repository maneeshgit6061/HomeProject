"""In-memory data store for flights and reservations.

NOTE: This is a demo store. Because Lambda containers are stateless and
ephemeral, this state will not persist between cold starts. It is intended
purely to demonstrate application structure. Swap with DynamoDB for real use.
"""

from __future__ import annotations

import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from .models import Flight, Reservation


class ReservationStore:
    """Thread-safe in-memory store seeded with sample flights."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._flights: Dict[str, Flight] = {}
        self._reservations: Dict[str, Reservation] = {}
        self._seed()

    def _seed(self) -> None:
        base = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
        samples = [
            Flight(
                airline="SkyJet",
                origin="JFK",
                destination="LAX",
                departure=base + timedelta(days=1, hours=8),
                arrival=base + timedelta(days=1, hours=14),
                price_usd=329.00,
                seats_available=42,
            ),
            Flight(
                airline="BluePeak",
                origin="SFO",
                destination="ORD",
                departure=base + timedelta(days=2, hours=6),
                arrival=base + timedelta(days=2, hours=12),
                price_usd=249.50,
                seats_available=30,
            ),
            Flight(
                airline="AeroNova",
                origin="BOS",
                destination="SEA",
                departure=base + timedelta(days=3, hours=10),
                arrival=base + timedelta(days=3, hours=16),
                price_usd=389.00,
                seats_available=18,
            ),
            Flight(
                airline="SkyJet",
                origin="LAX",
                destination="JFK",
                departure=base + timedelta(days=4, hours=7),
                arrival=base + timedelta(days=4, hours=15),
                price_usd=349.00,
                seats_available=25,
            ),
        ]
        for f in samples:
            self._flights[f.flight_id] = f

    # ---------- Flights ----------
    def list_flights(
        self, origin: Optional[str] = None, destination: Optional[str] = None
    ) -> List[Flight]:
        with self._lock:
            results = list(self._flights.values())
        if origin:
            results = [f for f in results if f.origin == origin.upper()]
        if destination:
            results = [f for f in results if f.destination == destination.upper()]
        return sorted(results, key=lambda f: f.departure)

    def get_flight(self, flight_id: str) -> Optional[Flight]:
        with self._lock:
            return self._flights.get(flight_id)

    # ---------- Reservations ----------
    def create_reservation(
        self, flight: Flight, passenger_name: str, passenger_email: str, seats: int
    ) -> Reservation:
        with self._lock:
            if flight.seats_available < seats:
                raise ValueError("Not enough seats available")
            flight.seats_available -= seats
            reservation = Reservation(
                flight_id=flight.flight_id,
                passenger_name=passenger_name,
                passenger_email=passenger_email,
                seats=seats,
                total_price_usd=round(flight.price_usd * seats, 2),
            )
            self._reservations[reservation.reservation_id] = reservation
            return reservation

    def list_reservations(self) -> List[Reservation]:
        with self._lock:
            return sorted(
                self._reservations.values(),
                key=lambda r: r.created_at,
                reverse=True,
            )

    def get_reservation(self, reservation_id: str) -> Optional[Reservation]:
        with self._lock:
            return self._reservations.get(reservation_id)

    def cancel_reservation(self, reservation_id: str) -> Optional[Reservation]:
        with self._lock:
            reservation = self._reservations.get(reservation_id)
            if not reservation or reservation.status == "CANCELLED":
                return reservation
            flight = self._flights.get(reservation.flight_id)
            if flight:
                flight.seats_available += reservation.seats
            reservation.status = "CANCELLED"
            return reservation


# Module-level singleton reused across warm Lambda invocations.
store = ReservationStore()
