from getpass import getpass
import psycopg
from extract import extract_weather, transform_weather
import pandas as pd
from datetime import date, timedelta

password = getpass("Database Password: ")

start_date = date.fromisoformat("2026-11-21")
end_date = date.fromisoformat("2026-11-22")
next_date = end_date + timedelta(days=1)
start_timestamp = pd.to_datetime(start_date, utc=True)
end_timestamp_exclusive = pd.to_datetime(next_date, utc=True)
expected_rows  = ((end_date - start_date).days + 1) * 24
expected_timestamps = pd.date_range(
    start=start_timestamp,
    end=end_timestamp_exclusive,
    freq="h",
    inclusive="left",
    tz="UTC"
)

with psycopg.connect(dbname="weather", user="weather_user", password=password, host="localhost") as conn:
    print("connection confirmed")

    with conn.cursor() as cur:
        cur.execute("SELECT site_id, site_name, latitude, longitude FROM sites")
        sites = cur.fetchall()
        for site_id, site_name, latitude, longitude in sites:
            print(site_id)
            print(site_name)
            print(latitude)
            print(longitude)
            res = extract_weather(latitude, longitude, start_date.isoformat(), end_date.isoformat())
            transformed_res = transform_weather(res, site_id)
            print(transformed_res)

            transformed_res = transformed_res[["site_id", "timestamp", "temperature_2m", "wind_speed_10m", "wind_gusts_10m", "precipitation", "returned_latitude", "returned_longitude"]]

            # Check that API loads 24 rows for each day
            if len(transformed_res) != expected_rows:
                raise ValueError(f"Site {site_id}: expected rows = {expected_rows}, received rows = {len(transformed_res)}")

            # Check that the same recording isn't recorded more than once
            if any(transformed_res["timestamp"].duplicated()):
                raise ValueError(f"Duplicate timestamps found for site {site_id}")

            # Check that all timestamps are there for the requested range
            if set(expected_timestamps) != set(transformed_res["timestamp"]):
                raise ValueError(f"Site {site_id} does not have the expected timestamps")
            
            # Delete existing recordings for the site and requested date range
            cur.execute("""
                DELETE FROM recordings
                WHERE timestamp >= %s
                AND timestamp < %s
                AND site_id = %s
                """, (start_timestamp, end_timestamp_exclusive, site_id))

            # Insert each hur of data 
            for row in transformed_res.itertuples(index=False, name=None):
                cleaned_row = []
                for val in row:
                    if pd.isna(val):
                        cleaned_row.append(None)
                    else:
                        cleaned_row.append(val)
                cleaned_row = tuple(cleaned_row)
                cur.execute( 
                    "INSERT INTO recordings (site_id, timestamp, temperature_2m, wind_speed_10m, wind_gusts_10m, precipitation, returned_latitude, returned_longitude) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    cleaned_row
                )
        