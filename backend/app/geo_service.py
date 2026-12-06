"""Approximate visitor location for /api/visitor.svg.

The IP is used only for one lookup and is never stored: the in-memory cache is keyed
by a salted hash and expires after a few minutes.
"""

from __future__ import annotations

import hashlib
import ipaddress
import logging
import secrets

import httpx
from cachetools import TTLCache
from fastapi import Request

from .config import settings

log = logging.getLogger(__name__)

_SALT = secrets.token_bytes(16)  # new on every start, so hashes cannot be linked across restarts
_cache: TTLCache[str, str] = TTLCache(maxsize=2048, ttl=settings.geo_cache_seconds)


def client_ip(request: Request) -> str | None:
    # Traefik overwrites X-Real-Ip and *appends* the client to X-Forwarded-For, so the
    # rightmost entry is the one the proxy saw; leftmost entries can be forged by the client.
    if settings.behind_cloudflare and (value := request.headers.get("cf-connecting-ip")):
        return value.strip()
    if settings.trust_proxy_headers:
        if value := request.headers.get("x-real-ip"):
            return value.strip()
        if forwarded := request.headers.get("x-forwarded-for"):
            return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else None


def _is_public(ip: str) -> bool:
    try:
        return ipaddress.ip_address(ip).is_global
    except ValueError:
        return False


def _label(data: dict) -> str | None:
    city = data.get("city")
    region = data.get("region_code") or data.get("region")
    country = data.get("country_code") or data.get("countryCode")
    if not (city or country):
        return None
    place = ", ".join(p for p in (city, region) if p)
    return f"{place} - {country}".upper() if place and country else (place or country).upper()


async def visitor_label(request: Request) -> str:
    ip = client_ip(request)
    cf_country = (request.headers.get("cf-ipcountry") or "").upper()
    if not ip or not _is_public(ip):
        return "REDE LOCAL"
    key = hashlib.sha256(_SALT + ip.encode()).hexdigest()
    if (cached := _cache.get(key)) is not None:
        return cached
    label = None
    try:
        async with httpx.AsyncClient(timeout=settings.geo_timeout) as client:
            resp = await client.get(settings.geo_api_url.format(ip=ip), headers={"User-Agent": "git-readme-studio"})
            if resp.status_code == 200:
                data = resp.json()
                # ipapi.co signals failures with "error": true; ipwho.is with "success": false
                if not data.get("error") and data.get("success", True) is not False:
                    label = _label(data)
    except (httpx.HTTPError, ValueError) as exc:
        log.info("geo lookup failed: %s", exc)
    label = label or (cf_country if cf_country and cf_country != "XX" else "LOCAL DESCONHECIDO")
    _cache[key] = label
    return label
