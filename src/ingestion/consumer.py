from __future__ import annotations

import asyncio
import json
from typing import Any, Dict

from azure.eventhub.aio import EventHubConsumerClient

from src.config.settings import Settings, load_settings
from src.normalization.ruckus_normalizer import normalize_access_points, normalize_clients
from src.sinks.adx_sink import ingest_rows_streaming
from src.sinks.sql_sink import get_engine, init_schema, insert_access_points, insert_clients
from src.utils.logging import get_logger


logger = get_logger(__name__)


class TelemetryConsumer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.sql_engine = get_engine(settings.sql)
        init_schema(self.sql_engine)

    async def _on_event(self, partition_context, event) -> None:
        try:
            body = event.body_as_str(encoding="UTF-8")
            payload: Dict[str, Any] = json.loads(body)
        except Exception as exc:
            logger.error("Failed to parse message: %s", exc)
            await partition_context.update_checkpoint(event)
            return

        ap_rows = normalize_access_points(payload)
        client_rows = normalize_clients(payload)

        try:
            insert_access_points(self.sql_engine, ap_rows)
            insert_clients(self.sql_engine, client_rows)
        except Exception as exc:
            logger.error("SQL insert error: %s", exc)

        try:
            ingest_rows_streaming(self.settings.adx, "AccessPointMetrics", ap_rows)
            ingest_rows_streaming(self.settings.adx, "ClientMetrics", client_rows)
        except Exception as exc:
            logger.error("ADX ingest error: %s", exc)

        await partition_context.update_checkpoint(event)

    def _build_client(self) -> EventHubConsumerClient:
        if self.settings.eventhub.connection_string:
            return EventHubConsumerClient.from_connection_string(
                conn_str=self.settings.eventhub.connection_string,
                consumer_group="$Default",
                eventhub_name=self.settings.eventhub.name,
            )
        from azure.identity import DefaultAzureCredential

        cred = DefaultAzureCredential()
        fqdn = f"{self.settings.eventhub.namespace}.servicebus.windows.net"
        return EventHubConsumerClient(
            fully_qualified_namespace=fqdn,
            consumer_group="$Default",
            eventhub_name=self.settings.eventhub.name,
            credential=cred,
        )

    async def run(self) -> None:
        client = self._build_client()
        async with client:
            await client.receive(
                on_event=self._on_event,
                starting_position="-1",  # from beginning for PoC
            )


async def main_async() -> None:
    settings = load_settings()
    consumer = TelemetryConsumer(settings)
    await consumer.run()


def main() -> None:
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        logger.info("Consumer stopped")


if __name__ == "__main__":
    main()








































































