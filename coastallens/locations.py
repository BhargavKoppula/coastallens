"""Named geographic query anchors. These are not instrument stations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CoastalLocation:
    name: str
    latitude: float
    longitude: float
    region: str


LOCATIONS = (
    CoastalLocation("Visakhapatnam", 17.6868, 83.2185, "Andhra Pradesh"),
    CoastalLocation("Kakinada", 16.9891, 82.2475, "Andhra Pradesh"),
    CoastalLocation("Machilipatnam", 16.1905, 81.1362, "Andhra Pradesh"),
    CoastalLocation("Chennai", 13.0827, 80.2707, "Tamil Nadu"),
)


def validate_bbox(south: float, north: float, west: float, east: float) -> None:
    """Raise ValueError unless geographic bounds are ordered and valid."""
    if not (-90 <= south < north <= 90):
        raise ValueError("Latitude bounds must satisfy -90 <= south < north <= 90.")
    if not (-180 <= west < east <= 180):
        raise ValueError("Longitude bounds must satisfy -180 <= west < east <= 180.")
