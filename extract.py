import requests
import pandas as pd

def extract_weather(latitude, longitude, start_date, end_date):
    url = 'https://archive-api.open-meteo.com/v1/archive'
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": ["temperature_2m", "wind_speed_10m", "wind_gusts_10m", "precipitation"],
        "timezone": "GMT"
    }

    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status() # if bad response exception is raised
    print("Request Successful") #if good response code continues
    data = r.json()
    return data


def transform_weather(data, site_id):
    df = pd.DataFrame.from_dict(data["hourly"])
    cols = df.columns
    for heading in ["time", "temperature_2m", "wind_speed_10m", "wind_gusts_10m", "precipitation"]:
        if heading not in cols:
            raise ValueError(f"{heading} not present in extracted data")

    df["site_id"] = site_id
    df["returned_latitude"] = data["latitude"]
    df["returned_longitude"] = data["longitude"]

    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.rename(columns={"time": "timestamp"})
    
    return df

if __name__ == "__main__":
    result = extract_weather(56.70003, -2.5, "2026-11-20", "2026-11-22")
    transformed_res = transform_weather(result, 1)

    print(transformed_res)
    print(transformed_res.shape)
    print(transformed_res.dtypes)

