from decimal import Decimal, InvalidOperation
from django.conf import settings
from django.core.cache import cache

try:
    from django.contrib.gis.geoip2 import GeoIP2
except Exception:  # pragma: no cover
    GeoIP2 = None


_geoip_reader = None


def _get_geoip_reader():
    global _geoip_reader
    if _geoip_reader is not None:
        return _geoip_reader
    if GeoIP2 is None or not getattr(settings, "GEOIP_PATH", None):
        return None
    try:
        _geoip_reader = GeoIP2()
        return _geoip_reader
    except Exception:
        return None


def _parse_coordinate(raw_value: str | None, min_val: Decimal, max_val: Decimal) -> Decimal | None:
    if not raw_value:
        return None
    try:
        val = Decimal(raw_value.strip())
    except InvalidOperation:
        return None
    if val < min_val or val > max_val:
        return None
    return val.quantize(Decimal("0.000001"))


def resolve_request_location(request, ip_address: str | None) -> dict:
    """
    Qaytaradigan lug'at:
    {
        "country": str,
        "region": str,
        "city": str,
        "latitude": Decimal | None,
        "longitude": Decimal | None,
        "location_source": "gps" | "geoip" | "unknown",
    }
    """
    lat = _parse_coordinate(request.headers.get("X-Latitude"), Decimal("-90"), Decimal("90"))
    lon = _parse_coordinate(request.headers.get("X-Longitude"), Decimal("-180"), Decimal("180"))

    geo_data = {
        "country": "",
        "region": "",
        "city": "",
        "latitude": None,
        "longitude": None,
        "location_source": "unknown",
    }

    if ip_address and ip_address not in {"127.0.0.1", "::1"}:
        cache_key = f"geoip:{ip_address}"
        cached = cache.get(cache_key)
        if cached is not None:
            geo_data.update(cached)
        else:
            reader = _get_geoip_reader()
            if reader is not None:
                try:
                    city_info = reader.city(ip_address)
                    region_name = ""
                    subdivisions = city_info.get("subdivisions") or []
                    if subdivisions and isinstance(subdivisions, list):
                        region_name = subdivisions[0].get("names", {}).get("en", "") or ""
                    elif city_info.get("region"):
                        region_name = str(city_info["region"])

                    parsed = {
                        "country": city_info.get("country_name") or "",
                        "region": region_name,
                        "city": city_info.get("city") or "",
                        "latitude": (
                            Decimal(str(city_info["latitude"])).quantize(Decimal("0.000001"))
                            if city_info.get("latitude") is not None
                            else None
                        ),
                        "longitude": (
                            Decimal(str(city_info["longitude"])).quantize(Decimal("0.000001"))
                            if city_info.get("longitude") is not None
                            else None
                        ),
                        "location_source": "geoip",
                    }
                    cache.set(cache_key, parsed, timeout=86400)
                    geo_data.update(parsed)
                except Exception:
                    cache.set(cache_key, geo_data, timeout=3600)

    # Agar frontend/mobil ilovadan aniq GPS koordinatalar kelgan bo'lsa, ustunlik beramiz
    if lat is not None and lon is not None:
        geo_data["latitude"] = lat
        geo_data["longitude"] = lon
        geo_data["location_source"] = "gps"

    return geo_data