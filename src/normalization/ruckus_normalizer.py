from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Iterable, Iterator, List


def _parse_ts(ts: str | None) -> datetime:
    if not ts:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return datetime.now(timezone.utc)


def normalize_access_points(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    ts = _parse_ts(payload.get("timestamp"))
    aps = payload.get("data", {}).get("accessPoints", []) or []
    rows: List[Dict[str, Any]] = []
    for ap in aps:
        rows.append(
            {
                "observed_at": ts,
                "ap_name": ap.get("apName"),
                "mac_address": ap.get("macAddress"),
                "ip_address": ap.get("ipAddress"),
                "model": ap.get("model"),
                "firmware_version": ap.get("firmwareVersion"),
                "status": ap.get("status"),
                "ssid_list": ",".join(ap.get("ssidList", []) or []),
                "uptime": ap.get("uptime"),
            }
        )
    return rows


def normalize_clients(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    ts = _parse_ts(payload.get("timestamp"))
    clients = payload.get("data", {}).get("clients", []) or []
    rows: List[Dict[str, Any]] = []
    for c in clients:
        rows.append(
            {
                "observed_at": ts,
                "client_name": c.get("clientName"),
                "mac_address": c.get("macAddress"),
                "ip_address": c.get("ipAddress"),
                "connected_ap": c.get("connectedAp"),
                "ssid": c.get("ssid"),
                "connection_status": c.get("connectionStatus"),
                "signal_strength": c.get("signalStrength"),
            }
        )
    return rows








































































