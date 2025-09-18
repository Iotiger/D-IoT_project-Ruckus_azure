from __future__ import annotations

from src.ingestion.producer import send_json


SAMPLE = {
    "status": "ok",
    "timestamp": "2025-09-18T06:00:00Z",
    "data": {
        "accessPoints": [
            {
                "apName": "AP-001",
                "macAddress": "00:1A:2B:3C:4D:5E",
                "ipAddress": "192.168.1.101",
                "model": "R750",
                "firmwareVersion": "SZ-5.3.2.0",
                "status": "online",
                "ssidList": ["WiFi-Guest", "WiFi-Internal"],
                "uptime": "48:23:15",
            },
            {
                "apName": "AP-002",
                "macAddress": "00:1A:2B:3C:4D:5F",
                "ipAddress": "192.168.1.102",
                "model": "R750",
                "firmwareVersion": "SZ-5.3.2.0",
                "status": "offline",
                "ssidList": ["WiFi-Guest", "WiFi-Internal"],
                "uptime": "0:00:00",
            },
        ],
        "clients": [
            {
                "clientName": "Device-01",
                "macAddress": "AA:BB:CC:DD:EE:FF",
                "ipAddress": "192.168.1.150",
                "connectedAp": "AP-001",
                "ssid": "WiFi-Internal",
                "connectionStatus": "connected",
                "signalStrength": -65,
            },
            {
                "clientName": "Device-02",
                "macAddress": "11:22:33:44:55:66",
                "ipAddress": "192.168.1.151",
                "connectedAp": "AP-002",
                "ssid": "WiFi-Guest",
                "connectionStatus": "disconnected",
                "signalStrength": None,
            },
        ],
    },
}


def main() -> None:
    send_json(SAMPLE)


if __name__ == "__main__":
    main()


