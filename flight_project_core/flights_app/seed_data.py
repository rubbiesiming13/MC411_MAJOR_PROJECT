from .models import FlightData
from datetime import date

def load_flights():
    FlightData.objects.bulk_create([
        FlightData(
            airline="Air Niugini",
            route="Port Moresby - Lae",
            departure_date=date(2026, 6, 1),
            booking_date=date(2026, 5, 1),
            price=450
        ),
        FlightData(
            airline="PNG Air",
            route="Port Moresby - Madang",
            departure_date=date(2026, 6, 5),
            booking_date=date(2026, 5, 1),
            price=500
        ),
    ])