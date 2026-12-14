CREATE TABLE IF NOT EXISTS dim_city (
    city_key INTEGER PRIMARY KEY, city VARCHAR UNIQUE NOT NULL,
    latitude DOUBLE, longitude DOUBLE);
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY, full_date DATE, year INTEGER, month INTEGER,
    day INTEGER, day_name VARCHAR, is_weekend BOOLEAN);
CREATE TABLE IF NOT EXISTS dim_time (
    hour_key INTEGER PRIMARY KEY, day_part VARCHAR);
CREATE TABLE IF NOT EXISTS fact_air_quality (
    city_key INTEGER NOT NULL REFERENCES dim_city(city_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    hour_key INTEGER NOT NULL REFERENCES dim_time(hour_key),
    pm2_5 DOUBLE, pm10 DOUBLE, carbon_monoxide DOUBLE, nitrogen_dioxide DOUBLE,
    sulphur_dioxide DOUBLE, ozone DOUBLE, is_outlier BOOLEAN,
    source_file VARCHAR, ingested_at VARCHAR,  -- lineage
    PRIMARY KEY (city_key, date_key, hour_key));
