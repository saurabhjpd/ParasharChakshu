"""Offline deterministic city/place gazetteer (decision D-10, FR-103).

Zero third-party API calls; maps place queries to (latitude, longitude, IANA zone).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Place:
    name: str
    region: str
    country: str
    latitude: float
    longitude: float
    zone: str


_GAZETTEER: tuple[Place, ...] = (
    Place("New Delhi", "Delhi", "IN", 28.6139, 77.2090, "Asia/Kolkata"),
    Place("Delhi", "Delhi", "IN", 28.6139, 77.2090, "Asia/Kolkata"),
    Place("Mumbai", "Maharashtra", "IN", 19.0760, 72.8777, "Asia/Kolkata"),
    Place("Bengaluru", "Karnataka", "IN", 12.9716, 77.5946, "Asia/Kolkata"),
    Place("Bangalore", "Karnataka", "IN", 12.9716, 77.5946, "Asia/Kolkata"),
    Place("Chennai", "Tamil Nadu", "IN", 13.0827, 80.2707, "Asia/Kolkata"),
    Place("Kolkata", "West Bengal", "IN", 22.5726, 88.3639, "Asia/Kolkata"),
    Place("Hyderabad", "Telangana", "IN", 17.3850, 78.4867, "Asia/Kolkata"),
    Place("Pune", "Maharashtra", "IN", 18.5204, 73.8567, "Asia/Kolkata"),
    Place("Ahmedabad", "Gujarat", "IN", 23.0225, 72.5714, "Asia/Kolkata"),
    Place("Jaipur", "Rajasthan", "IN", 26.9124, 75.7873, "Asia/Kolkata"),
    Place("Lucknow", "Uttar Pradesh", "IN", 26.8467, 80.9462, "Asia/Kolkata"),
    Place("Varanasi", "Uttar Pradesh", "IN", 25.3176, 82.9739, "Asia/Kolkata"),
    Place("Patna", "Bihar", "IN", 25.5941, 85.1376, "Asia/Kolkata"),
    Place("Bhopal", "Madhya Pradesh", "IN", 23.2599, 77.4126, "Asia/Kolkata"),
    Place("Indore", "Madhya Pradesh", "IN", 22.7196, 75.8577, "Asia/Kolkata"),
    Place("Ujjain", "Madhya Pradesh", "IN", 23.1765, 75.7885, "Asia/Kolkata"),
    Place("Surat", "Gujarat", "IN", 21.1702, 72.8311, "Asia/Kolkata"),
    Place("Nagpur", "Maharashtra", "IN", 21.1458, 79.0882, "Asia/Kolkata"),
    Place("Chandigarh", "Chandigarh", "IN", 30.7333, 76.7794, "Asia/Kolkata"),
    Place("Kochi", "Kerala", "IN", 9.9312, 76.2673, "Asia/Kolkata"),
    Place("Thiruvananthapuram", "Kerala", "IN", 8.5241, 76.9366, "Asia/Kolkata"),
    Place("Bhubaneswar", "Odisha", "IN", 20.2961, 85.8245, "Asia/Kolkata"),
    Place("Guwahati", "Assam", "IN", 26.1445, 91.7362, "Asia/Kolkata"),
    Place("Amritsar", "Punjab", "IN", 31.6340, 74.8723, "Asia/Kolkata"),
    Place("Dehradun", "Uttarakhand", "IN", 30.3165, 78.0322, "Asia/Kolkata"),
    Place("Haridwar", "Uttarakhand", "IN", 29.9457, 78.1642, "Asia/Kolkata"),
    Place("Ranchi", "Jharkhand", "IN", 23.3441, 85.3096, "Asia/Kolkata"),
    Place("Srinagar", "Jammu and Kashmir", "IN", 34.0837, 74.7973, "Asia/Kolkata"),
    Place("Visakhapatnam", "Andhra Pradesh", "IN", 17.6868, 83.2185, "Asia/Kolkata"),
    Place("Kathmandu", "Bagmati", "NP", 27.7172, 85.3240, "Asia/Kathmandu"),
    Place("Colombo", "Western", "LK", 6.9271, 79.8612, "Asia/Colombo"),
    Place("Dhaka", "Dhaka", "BD", 23.8103, 90.4125, "Asia/Dhaka"),
    Place("London", "England", "GB", 51.5074, -0.1278, "Europe/London"),
    Place("New York", "New York", "US", 40.7128, -74.0060, "America/New_York"),
    Place("San Francisco", "California", "US", 37.7749, -122.4194, "America/Los_Angeles"),
    Place("Chicago", "Illinois", "US", 41.8781, -87.6298, "America/Chicago"),
    Place("Toronto", "Ontario", "CA", 43.6532, -79.3832, "America/Toronto"),
    Place("Dubai", "Dubai", "AE", 25.2048, 55.2708, "Asia/Dubai"),
    Place("Singapore", "Singapore", "SG", 1.3521, 103.8198, "Asia/Singapore"),
    Place("Tokyo", "Tokyo", "JP", 35.6762, 139.6503, "Asia/Tokyo"),
    Place("Sydney", "New South Wales", "AU", -33.8688, 151.2093, "Australia/Sydney"),
    Place("Tromso", "Troms", "NO", 69.6492, 18.9553, "Europe/Oslo"),
)


def search_places(query: str, limit: int = 10) -> list[Place]:
    """Deterministic prefix-first, substring-second search over the offline gazetteer."""
    q = query.strip().casefold()
    if not q or limit <= 0:
        return []
    prefix = [p for p in _GAZETTEER if p.name.casefold().startswith(q)]
    contains = [
        p for p in _GAZETTEER if q in p.name.casefold() and not p.name.casefold().startswith(q)
    ]
    return (prefix + contains)[:limit]
