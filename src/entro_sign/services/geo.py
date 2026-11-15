from math import asin, cos, radians, sin, sqrt


def haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    latitude1 = radians(lat1)
    latitude2 = radians(lat2)
    delta_latitude = latitude2 - latitude1
    delta_longitude = radians(lng2 - lng1)
    a = (
        sin(delta_latitude / 2) ** 2
        + cos(latitude1) * cos(latitude2) * sin(delta_longitude / 2) ** 2
    )
    return 2 * 6_371_000 * asin(sqrt(min(1.0, max(0.0, a))))
