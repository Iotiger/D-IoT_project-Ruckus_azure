CREATE TABLE IF NOT EXISTS access_points (
    id INT IDENTITY(1,1) PRIMARY KEY,
    observed_at DATETIMEOFFSET NOT NULL,
    ap_name NVARCHAR(128) NULL,
    mac_address NVARCHAR(32) NULL,
    ip_address NVARCHAR(64) NULL,
    model NVARCHAR(64) NULL,
    firmware_version NVARCHAR(64) NULL,
    status NVARCHAR(32) NULL,
    ssid_list NVARCHAR(512) NULL,
    uptime NVARCHAR(64) NULL
);

CREATE INDEX IX_access_points_mac_time ON access_points (mac_address, observed_at);

CREATE TABLE IF NOT EXISTS clients (
    id INT IDENTITY(1,1) PRIMARY KEY,
    observed_at DATETIMEOFFSET NOT NULL,
    client_name NVARCHAR(128) NULL,
    mac_address NVARCHAR(32) NULL,
    ip_address NVARCHAR(64) NULL,
    connected_ap NVARCHAR(128) NULL,
    ssid NVARCHAR(128) NULL,
    connection_status NVARCHAR(32) NULL,
    signal_strength INT NULL
);

CREATE INDEX IX_clients_mac_time ON clients (mac_address, observed_at);


