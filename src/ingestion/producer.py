from __future__ import annotations

import json
from typing import Any, Dict

from azure.eventhub import EventData, EventHubProducerClient

from src.config.settings import Settings, load_settings
from src.utils.logging import get_logger


logger = get_logger(__name__)


def _get_producer(cfg: Settings) -> EventHubProducerClient:
    if cfg.eventhub.connection_string:
        return EventHubProducerClient.from_connection_string(
            conn_str=cfg.eventhub.connection_string, eventhub_name=cfg.eventhub.name
        )
    # AAD auth
    from azure.identity import DefaultAzureCredential

    cred = DefaultAzureCredential()
    fqdn = f"{cfg.eventhub.namespace}.servicebus.windows.net"
    return EventHubProducerClient(fully_qualified_namespace=fqdn, eventhub_name=cfg.eventhub.name, credential=cred)


def send_json(payload: Dict[str, Any], settings: Settings | None = None) -> None:
    cfg = settings or load_settings()
    producer = _get_producer(cfg)
    body = json.dumps(payload, separators=(",", ":"))
    event = EventData(body)
    with producer:
        producer.send_batch([event])
    logger.info("Sent event to Event Hub %s/%s", cfg.eventhub.namespace, cfg.eventhub.name)


