"""Tiny geo helpers. No paid API — just a toy city table for demos."""

from __future__ import annotations

# lat, lon roughly — good enough to show "impossible travel" math
CITY_COORDS: dict[str, tuple[float, float]] = {
    "lagos": (6.5244, 3.3792),
    "abuja": (9.0765, 7.3986),
    "london": (51.5074, -0.1278),
    "new_york": (40.7128, -74.0060),
    "nairobi": (-1.2921, 36.8219),
    "dubai": (25.2048, 55.2708),
    "berlin": (52.52, 13.405),
    "singapore": (1.3521, 103.8198),
}


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    from math import asin, cos, radians, sin, sqrt

    lat1, lon1 = map(radians, a)
    lat2, lon2 = map(radians, b)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(h))


def city_distance_km(city_a: str, city_b: str) -> float | None:
    a = CITY_COORDS.get(city_a.lower().replace(" ", "_"))
    b = CITY_COORDS.get(city_b.lower().replace(" ", "_"))
    if not a or not b:
        return None
    return haversine_km(a, b)
