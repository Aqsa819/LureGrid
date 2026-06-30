"""
Geo-IP module — resolves attacker IP addresses to country/city using a free API.
"""

import requests

# Simple in-memory cache so we don't hit the API repeatedly for the same IP
_geo_cache = {}


def lookup_ip(ip_address):
    """
    Resolve an IP address to (country, city).
    Returns (None, None) on failure or for private/local IPs.
    """
    if ip_address in _geo_cache:
        return _geo_cache[ip_address]

    # Skip lookups for local/private IPs (common during local testing)
    if (ip_address.startswith("127.") or ip_address.startswith("192.168.")
            or ip_address.startswith("10.") or ip_address == "localhost"):
        result = ("Local", "Local")
        _geo_cache[ip_address] = result
        return result

    try:
        resp = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=3)
        data = resp.json()
        if data.get("status") == "success":
            result = (data.get("country", "Unknown"), data.get("city", "Unknown"))
        else:
            result = ("Unknown", "Unknown")
    except Exception:
        result = ("Unknown", "Unknown")

    _geo_cache[ip_address] = result
    return result
