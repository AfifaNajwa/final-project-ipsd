-- 1. Clean Fact Table (Level Event)
CREATE TABLE IF NOT EXISTS earthquake_events (
    event_id VARCHAR(100) PRIMARY KEY,
    time_utc TIMESTAMPTZ NOT NULL,
    event_date_utc DATE NOT NULL,
    event_hour_utc INT NOT NULL,
    day_of_week VARCHAR(20) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    depth_km DOUBLE PRECISION NOT NULL,
    magnitude DOUBLE PRECISION NOT NULL,
    mag_category VARCHAR(30) NOT NULL,
    depth_category VARCHAR(30) NOT NULL,
    place TEXT,
    region_extracted VARCHAR(150),
    tsunami INT,
    alert VARCHAR(30),
    event_type VARCHAR(50),
    ingested_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Quarantine Table (Untuk mencatat data yang ditolak oleh Quality Gate)
CREATE TABLE IF NOT EXISTS earthquake_quarantine (
    quarantine_id SERIAL PRIMARY KEY,
    run_id VARCHAR(100) NOT NULL,
    event_id VARCHAR(100),
    raw_place TEXT,
    magnitude DOUBLE PRECISION,
    depth_km DOUBLE PRECISION,
    rejection_reason TEXT NOT NULL,
    logged_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Summary Table: Berdasarkan Kategori Magnitudo
CREATE TABLE IF NOT EXISTS summary_by_magnitude (
    mag_category VARCHAR(30) PRIMARY KEY,
    event_count INT NOT NULL,
    avg_magnitude DOUBLE PRECISION,
    max_magnitude DOUBLE PRECISION,
    avg_depth_km DOUBLE PRECISION,
    tsunami_events INT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. Summary Table: Berdasarkan Kategori Kedalaman
CREATE TABLE IF NOT EXISTS summary_by_depth (
    depth_category VARCHAR(30) PRIMARY KEY,
    event_count INT NOT NULL,
    avg_magnitude DOUBLE PRECISION,
    avg_depth_km DOUBLE PRECISION,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. Summary Table: Tren Harian UTC
CREATE TABLE IF NOT EXISTS summary_daily_utc (
    event_date_utc DATE PRIMARY KEY,
    event_count INT NOT NULL,
    avg_magnitude DOUBLE PRECISION,
    max_magnitude DOUBLE PRECISION,
    tsunami_events INT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 6. Summary Table: Berdasarkan Wilayah / Region
CREATE TABLE IF NOT EXISTS summary_by_region (
    region_extracted VARCHAR(150) PRIMARY KEY,
    event_count INT NOT NULL,
    avg_magnitude DOUBLE PRECISION,
    max_magnitude DOUBLE PRECISION,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 7. Pipeline Run-Audit Table
CREATE TABLE IF NOT EXISTS pipeline_run_audit (
    run_id VARCHAR(100) PRIMARY KEY,
    window_start_utc TIMESTAMPTZ NOT NULL,
    window_end_utc TIMESTAMPTZ NOT NULL,
    raw_count INT NOT NULL,
    clean_count INT NOT NULL,
    rejected_count INT NOT NULL,
    execution_duration_sec DOUBLE PRECISION NOT NULL,
    status VARCHAR(30) NOT NULL,
    run_timestamp TIMESTAMPTZ DEFAULT NOW()
);
