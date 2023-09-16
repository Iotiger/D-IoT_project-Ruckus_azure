from __future__ import annotations

from typing import Dict, Iterable, List

from sqlalchemy import URL, Column, DateTime, Integer, MetaData, String, Table, create_engine, insert
from sqlalchemy.engine import Engine

from src.config.settings import SqlConfig


metadata = MetaData()

access_points = Table(
    "access_points",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("observed_at", DateTime(timezone=True), nullable=False),
    Column("ap_name", String(128)),
    Column("mac_address", String(32), index=True),
    Column("ip_address", String(64)),
    Column("model", String(64)),
    Column("firmware_version", String(64)),
    Column("status", String(32)),
    Column("ssid_list", String(512)),
    Column("uptime", String(64)),
)

clients = Table(
    "clients",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("observed_at", DateTime(timezone=True), nullable=False),
    Column("client_name", String(128)),
    Column("mac_address", String(32), index=True),
    Column("ip_address", String(64)),
    Column("connected_ap", String(128)),
    Column("ssid", String(128)),
    Column("connection_status", String(32)),
    Column("signal_strength", Integer, nullable=True),
)


def _build_sqlalchemy_url(cfg: SqlConfig) -> URL | str:
    if cfg.connection_string:
        return cfg.connection_string
    if cfg.auth_mode.lower() == "sql" and cfg.username and cfg.password:
        return URL.create(
            "mssql+pyodbc",
            username=cfg.username,
            password=cfg.password,
            host=cfg.server,
            database=cfg.database,
            query={"driver": "ODBC Driver 18 for SQL Server", "Encrypt": "yes", "TrustServerCertificate": "no"},
        )
    # Default to AAD managed identity / service principal via ODBC token later
    # For SQLAlchemy URL we still need the DSN-ish string
    return f"mssql+pyodbc://@{cfg.server}/{cfg.database}?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no"


def get_engine(cfg: SqlConfig) -> Engine:
    url = _build_sqlalchemy_url(cfg)
    engine = create_engine(url, fast_executemany=True)
    return engine


def init_schema(engine: Engine) -> None:
    metadata.create_all(engine)


def insert_access_points(engine: Engine, rows: List[Dict]) -> None:
    if not rows:
        return
    with engine.begin() as conn:
        conn.execute(insert(access_points), rows)


def insert_clients(engine: Engine, rows: List[Dict]) -> None:
    if not rows:
        return
    with engine.begin() as conn:
        conn.execute(insert(clients), rows)







































































