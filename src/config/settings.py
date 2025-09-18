import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

from .keyvault import get_secret


load_dotenv(override=False)


@dataclass
class EventHubConfig:
    namespace: str
    name: str
    connection_string: Optional[str]


@dataclass
class SqlConfig:
    server: str
    database: str
    auth_mode: str  # 'aad' or 'sql'
    username: Optional[str]
    password: Optional[str]
    connection_string: Optional[str]


@dataclass
class AdxConfig:
    cluster_uri: str
    ingest_uri: str
    database: str


@dataclass
class Settings:
    use_managed_identity: bool
    keyvault_name: Optional[str]
    kv_secret_eventhub_conn: Optional[str]
    kv_secret_sql_conn: Optional[str]

    eventhub: EventHubConfig
    sql: SqlConfig
    adx: AdxConfig


def _resolve_from_kv(vault: Optional[str], secret_name: Optional[str], fallback: Optional[str]) -> Optional[str]:
    if vault and secret_name:
        try:
            return get_secret(vault, secret_name)
        except Exception:
            return fallback
    return fallback


def load_settings() -> Settings:
    use_mi = os.getenv("USE_MANAGED_IDENTITY", "true").lower() == "true"
    kv_name = os.getenv("KEYVAULT_NAME")
    kv_eh = os.getenv("KV_SECRET_EVENTHUB_CONN")
    kv_sql = os.getenv("KV_SECRET_SQL_CONN")

    eh_conn_env = os.getenv("EVENTHUB_CONN_STR")
    eh_conn = _resolve_from_kv(kv_name, kv_eh, eh_conn_env)

    sql_conn_env = os.getenv("SQL_CONN_STR")
    sql_conn = _resolve_from_kv(kv_name, kv_sql, sql_conn_env)

    eventhub = EventHubConfig(
        namespace=os.getenv("EVENTHUB_NAMESPACE", ""),
        name=os.getenv("EVENTHUB_NAME", ""),
        connection_string=eh_conn,
    )

    sql = SqlConfig(
        server=os.getenv("SQL_SERVER", ""),
        database=os.getenv("SQL_DB", ""),
        auth_mode=os.getenv("SQL_AUTH", "aad"),
        username=os.getenv("SQL_USERNAME"),
        password=os.getenv("SQL_PASSWORD"),
        connection_string=sql_conn,
    )

    adx = AdxConfig(
        cluster_uri=os.getenv("ADX_CLUSTER_URI", ""),
        ingest_uri=os.getenv("ADX_INGEST_URI", os.getenv("ADX_CLUSTER_URI", "")),
        database=os.getenv("ADX_DB", "wifi_poc"),
    )

    return Settings(
        use_managed_identity=use_mi,
        keyvault_name=kv_name,
        kv_secret_eventhub_conn=kv_eh,
        kv_secret_sql_conn=kv_sql,
        eventhub=eventhub,
        sql=sql,
        adx=adx,
    )


