CREATE TABLE sites (
    site_id SMALLINT NOT NULL PRIMARY KEY,
    site_name TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL CHECK (latitude >= -90 AND latitude <= 90),
    longitude DOUBLE PRECISION NOT NULL CHECK (longitude >= -180 AND longitude <= 180)
);

CREATE TABLE recordings (
    site_id SMALLINT REFERENCES sites (site_id),
    timestamp TIMESTAMPTZ NOT NULL,
    temperature_2m REAL,
    wind_speed_10m REAL CHECK (wind_speed_10m >= 0),
    wind_gusts_10m REAL CHECK (wind_gusts_10m >= 0),
    precipitation REAL CHECK (precipitation >= 0),
    returned_latitude DOUBLE PRECISION NOT NULL CHECK (returned_latitude >= -90 AND returned_latitude <= 90),
    returned_longitude DOUBLE PRECISION NOT NULL CHECK (returned_longitude >= -180 AND returned_longitude <= 180),
    PRIMARY KEY (site_id, timestamp)
);

