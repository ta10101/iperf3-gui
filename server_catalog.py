"""
Public iperf3 server list: parsing, download and local cache.

Data source: https://iperf3serverlist.net (R0GGER/public-iperf3-servers, MIT).
The app ships with a snapshot (server_data.py) and can fetch the live list on request.
"""

from __future__ import annotations

import json
import os
import re
import ssl
import sys
import urllib.request
from collections import Counter
from dataclasses import dataclass, replace
from datetime import date

from server_data import SERVERS, SNAPSHOT_DATE

SERVER_LIST_URL = "https://export.iperf3serverlist.net/listed_iperf3_servers.json"
MAX_LIST_BYTES = 5 * 1024 * 1024
# A much shorter list than this means a broken export, not a real update.
MIN_SERVERS = 20

REGION_ORDER = ["Europe", "North America", "Latin America", "Asia", "Oceania", "Africa"]
DEFAULT_HOST = "ping.online.net"

COUNTRY_NAMES = {
    "AE": "UAE", "AO": "Angola", "AR": "Argentina", "AT": "Austria", "AU": "Australia",
    "AZ": "Azerbaijan", "BE": "Belgium", "BG": "Bulgaria", "BR": "Brazil", "CA": "Canada",
    "CH": "Switzerland", "CL": "Chile", "CN": "China", "CO": "Colombia", "CY": "Cyprus",
    "CZ": "Czechia", "DE": "Germany", "DK": "Denmark", "EC": "Ecuador", "EE": "Estonia",
    "EG": "Egypt", "ES": "Spain", "FI": "Finland", "FR": "France", "GB": "United Kingdom",
    "GQ": "Equatorial Guinea", "GR": "Greece", "HK": "Hong Kong", "HR": "Croatia",
    "HU": "Hungary", "ID": "Indonesia", "IE": "Ireland", "IL": "Israel", "IN": "India",
    "IS": "Iceland", "IT": "Italy", "JM": "Jamaica", "JP": "Japan", "KE": "Kenya",
    "KR": "South Korea", "KZ": "Kazakhstan", "LT": "Lithuania", "LU": "Luxembourg",
    "LV": "Latvia", "MA": "Morocco", "MD": "Moldova", "MN": "Mongolia", "MU": "Mauritius",
    "MX": "Mexico", "MY": "Malaysia", "NC": "New Caledonia", "NG": "Nigeria",
    "NL": "Netherlands", "NO": "Norway", "NZ": "New Zealand", "PA": "Panama", "PE": "Peru",
    "PH": "Philippines", "PL": "Poland", "PT": "Portugal", "RO": "Romania", "RS": "Serbia",
    "SE": "Sweden", "SG": "Singapore", "SI": "Slovenia", "SK": "Slovakia", "TH": "Thailand",
    "TR": "Turkey", "TW": "Taiwan", "UA": "Ukraine", "US": "United States",
    "UZ": "Uzbekistan", "VN": "Vietnam", "ZA": "South Africa",
}

# The upstream list files this London server under its operator's country.
_COUNTRY_FIXES = {"speedtestlondon.telecom.mu": "GB"}

# Hosts end up on the iperf3 command line: must not start with "-" or contain spaces.
_HOST_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9.:-]{0,252}[A-Za-z0-9])?")
_PORT_RE = re.compile(r"(\d{1,5})(?:-(\d{1,5}))?")


@dataclass(frozen=True)
class ServerPreset:
    title: str
    host: str
    port_low: int
    port_high: int
    udp: bool = False
    ipv6: bool = False
    speed: str = ""

    @property
    def port(self) -> str:
        """Default port: iperf3's usual 5201 when the server offers it."""
        return str(5201 if self.port_low <= 5201 <= self.port_high else self.port_low)

    @property
    def note(self) -> str:
        ports = (
            f"port {self.port_low}"
            if self.port_low == self.port_high
            else f"ports {self.port_low}–{self.port_high}"
        )
        parts = [ports]
        if self.speed:
            parts.append(f"{self.speed} Gbit/s")
        parts.append("UDP listed" if self.udp else "UDP not listed")
        parts.append("IPv6 listed" if self.ipv6 else "IPv6 not listed")
        return "Server offers: " + ", ".join(parts) + "."


def _clean(value: object, limit: int = 60) -> str:
    text = "".join(c for c in str(value or "") if c.isprintable())
    return " ".join(text.split())[:limit]


def parse_servers(entries: object) -> dict[str, list[ServerPreset]]:
    """Turn the upstream JSON into {region: presets}. Malformed entries are skipped."""
    if not isinstance(entries, list):
        raise ValueError("Server list is not a JSON array.")
    found: dict[str, list[ServerPreset]] = {}
    seen: set[str] = set()
    for e in entries:
        if not isinstance(e, dict):
            continue
        host = str(e.get("IP/HOST") or "").strip()
        ports = _PORT_RE.fullmatch(str(e.get("PORT") or "").strip())
        region = _clean(e.get("CONTINENT"))
        if not _HOST_RE.fullmatch(host) or not ports or not region or host.lower() in seen:
            continue
        low = int(ports[1])
        high = int(ports[2] or ports[1])
        if not 1 <= low <= high <= 65535:
            continue
        seen.add(host.lower())
        code = _COUNTRY_FIXES.get(host, _clean(e.get("COUNTRY")).upper())
        title = f"{COUNTRY_NAMES.get(code, code)} — {_clean(e.get('SITE'))}"
        provider = _clean(e.get("PROVIDER"))
        if provider:
            title += f" ({provider})"
        options = {o.strip() for o in str(e.get("OPTIONS") or "").split(",")}
        found.setdefault(region, []).append(
            ServerPreset(title, host, low, high, "-u" in options, "-6" in options, _clean(e.get("GB/S"), 12))
        )

    order = [r for r in REGION_ORDER if r in found] + sorted(set(found) - set(REGION_ORDER))
    result: dict[str, list[ServerPreset]] = {}
    for region in order:
        # The combobox looks servers up by title, so titles must be unique.
        counts = Counter(p.title for p in found[region])
        presets = [
            replace(p, title=f"{p.title} — {p.host}") if counts[p.title] > 1 else p for p in found[region]
        ]
        result[region] = sorted(presets, key=lambda p: p.title.casefold())
    return result


def count_servers(catalog: dict[str, list[ServerPreset]]) -> int:
    return sum(len(v) for v in catalog.values())


def default_preset(presets: list[ServerPreset]) -> ServerPreset:
    return next((p for p in presets if p.host == DEFAULT_HOST), presets[0])


def find_by_host(catalog: dict[str, list[ServerPreset]], host: str) -> ServerPreset | None:
    return next((p for presets in catalog.values() for p in presets if p.host == host), None)


def _parse_checked(raw: bytes) -> dict[str, list[ServerPreset]]:
    catalog = parse_servers(json.loads(raw.decode("utf-8-sig")))
    if count_servers(catalog) < MIN_SERVERS:
        raise ValueError("Server list has too few usable entries.")
    return catalog


def _ssl_context() -> ssl.SSLContext:
    """Python in the Mac app has no certificates of its own; macOS ships them in this file."""
    system_certs = "/etc/ssl/cert.pem"
    if sys.platform == "darwin" and os.path.isfile(system_certs):
        return ssl.create_default_context(cafile=system_certs)
    return ssl.create_default_context()


def cache_path() -> str:
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    elif sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Caches")
    else:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return os.path.join(base, "iperf3-gui", "servers.json")


def download_catalog() -> dict[str, list[ServerPreset]]:
    """Fetch the live list and cache it. Raises OSError or ValueError on failure."""
    req = urllib.request.Request(SERVER_LIST_URL, headers={"User-Agent": "iperf3-gui"})
    with urllib.request.urlopen(req, timeout=20, context=_ssl_context()) as resp:
        raw = resp.read(MAX_LIST_BYTES + 1)
    if len(raw) > MAX_LIST_BYTES:
        raise ValueError("Server list is unexpectedly large.")
    catalog = _parse_checked(raw)
    path = cache_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".partial", "wb") as f:
            f.write(raw)
        os.replace(path + ".partial", path)
    except OSError:
        pass  # Still usable for this session.
    return catalog


def load_catalog() -> tuple[dict[str, list[ServerPreset]], str]:
    """Newest local list: the cached download, unless the app ships a newer snapshot."""
    try:
        path = cache_path()
        cached_on = date.fromtimestamp(os.path.getmtime(path)).isoformat()
        if cached_on >= SNAPSHOT_DATE:
            with open(path, "rb") as f:
                return _parse_checked(f.read(MAX_LIST_BYTES)), f"downloaded {cached_on}"
    except (OSError, ValueError):
        pass
    return parse_servers(SERVERS), f"built in, {SNAPSHOT_DATE}"
