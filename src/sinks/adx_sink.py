from __future__ import annotations

import json
from typing import Dict, List

from azure.kusto.data import KustoConnectionStringBuilder
from azure.kusto.ingest import (IngestionProperties, KustoIngestClient,
                                KustoStreamingIngestClient, StreamDescriptor)

from src.config.settings import AdxConfig


def _get_streaming_client(cfg: AdxConfig) -> KustoStreamingIngestClient:
    kcsb = KustoConnectionStringBuilder.with_aad_managed_service_identity(
        cfg.cluster_uri
    )
    return KustoStreamingIngestClient(kcsb)


def _get_queued_client(cfg: AdxConfig) -> KustoIngestClient:
    kcsb = KustoConnectionStringBuilder.with_aad_managed_service_identity(
        cfg.ingest_uri
    )
    return KustoIngestClient(kcsb)


def ingest_rows_streaming(cfg: AdxConfig, table: str, rows: List[Dict]) -> None:
    if not rows:
        return
    client = _get_streaming_client(cfg)
    data = "\n".join(json.dumps(r, default=str) for r in rows)
    stream = StreamDescriptor.from_bytes(data.encode("utf-8"))
    props = IngestionProperties(database=cfg.database, table=table, data_format="json")
    client.ingest_from_stream(stream, ingestion_properties=props)


