## Azure Wi‑Fi Telemetry PoC (Ruckus → Event Hub → SQL/ADX)

This project scaffolds a modular, production-lean Python stack to ingest Ruckus SmartZone telemetry, normalize it, and land into Azure SQL (relational KPIs) and Azure Data Explorer (ADX) for fast time-series analytics. It is ready to run on a Linux Azure VM.

### High-level flow
- Ruckus SmartZone emits telemetry (or we simulate it) → Azure Event Hub
- Consumer normalizes messages → routes to:
  - Azure SQL Database: structured tables for relational queries and KPIs
  - Azure Data Explorer (ADX): time-series at scale, KQL dashboards/alerts

### Repo layout
```
src/
  config/
    settings.py         # Env + Key Vault config loader
    keyvault.py         # Helpers to fetch secrets from Azure Key Vault
  ingestion/
    producer.py         # Event Hub producer (sync) for sample/simulator
    consumer.py         # Event Hub consumer (async) → normalization → sinks
  normalization/
    ruckus_normalizer.py# JSON → flat rows for SQL/ADX
  sinks/
    sql_sink.py         # SQLAlchemy insert upserts
    adx_sink.py         # ADX ingest (queued or direct)
  utils/
    logging.py          # Structured logging
scripts/
  send_sample.py        # Sends provided sample JSON → Event Hub
  run_consumer.py       # Starts the consumer loop
infra/
  sql_schema.sql        # Azure SQL schema (tables, indexes)
  adx.kql               # ADX DB, tables, ingestion mappings
.env.example            # Example environment variables
requirements.txt        # Python dependencies
```

### Prerequisites
- Linux VM with Python 3.10+
- Azure resources (already existing per your list):
  - Event Hub namespace `ehns-wifi-poc` (+ Event Hub `evh-wifi-telemetry`)
  - Azure SQL Server `sql-wifi-poc-new`, DB `db-wifi-poc`
  - ADX cluster `adx-wifi-poc` (+ database `wifi_poc`)
  - Key Vault `kv-wifi-poc` (optional but recommended)
- RBAC: VM Managed Identity or service principal with access to Event Hubs, SQL, ADX, Key Vault

### Quick start (on the VM)
1) Clone and install
```
sudo apt update && sudo apt install -y python3-venv unixodbc-dev
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) Configure environment
Copy `.env.example` to `.env` and fill values. If using Managed Identity and Key Vault, you can leave most secrets blank and set the secret names instead.

3) Create SQL schema and ADX objects
```
# Azure SQL (use Azure Cloud Shell or your workstation):
# Execute contents of infra/sql_schema.sql against db-wifi-poc

# ADX (Web UI or az kusto cli):
# Execute contents of infra/adx.kql in the wifi_poc database
```

4) Send sample message and run consumer
```
# In one shell: send sample payload once
python -m scripts.send_sample

# In another shell: run the consumer
python -m scripts.run_consumer
```

### Configuration
Use `.env` for local development on the VM. The loader supports two modes:
- Environment-only: provide connection strings/usernames/passwords
- Key Vault-backed: provide Key Vault name and secret names; values are resolved via `DefaultAzureCredential`

Key variables (see `.env.example`):
- EVENTHUB_NAMESPACE, EVENTHUB_NAME, EVENTHUB_CONN_STR (or use AAD)
- SQL_SERVER, SQL_DB, SQL_USERNAME/SQL_PASSWORD or SQL_CONN_STR
- ADX_CLUSTER_URI, ADX_DB, ADX_INGEST_URI
- KEYVAULT_NAME and per-secret names if using Key Vault

### What gets stored
- Azure SQL: `access_points`, `clients` with computed `observed_at` and normalization fields
- ADX: `AccessPointMetrics`, `ClientMetrics` tables using JSON mapping

### Next steps (PoC → MVP)
- Add anomaly detection (e.g., median absolute deviation) and push alerts to Azure Monitor
- Forecasting (Prophet or ARIMA) on ADX-exported features for SLA prediction
- Add Power BI dashboards over SQL and ADX semantic model








































































