"""Extract daily UK weather from Open-Meteo and load it into Snowflake (bronze layer)."""
import os
import requests
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from dotenv import load_dotenv

load_dotenv()

URL = "https://archive-api.open-meteo.com/v1/archive"
CITIES = {
    "London": (51.51, -0.13),
    "Manchester": (53.48, -2.24),
    "Birmingham": (52.49, -1.89),
    "Edinburgh": (55.95, -3.19),
    "Cardiff": (51.48, -3.18),
}
PARAMS = {
    "start_date": "2024-11-01",
    "end_date": "2026-10-31",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
    "timezone": "Europe/London",
}

def get_connection():
    """Connect to Snowflake using the settings in .env"""
    settings = dict(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
    )
    if os.getenv("SNOWFLAKE_AUTH") == "sso":
        settings["authenticator"] = "externalbrowser"
    else:
        settings["private_key_file"] = os.path.expanduser(os.getenv("SNOWFLAKE_PRIVATE_KEY_FILE"))
    return snowflake.connector.connect(**settings)

def extract():
    frames = []
    for city, (lat, lon) in CITIES.items():
        print(f"Fetching {city}...")
        r = requests.get(URL, params={**PARAMS, "latitude": lat, "longitude": lon}, timeout=30)
        r.raise_for_status()
        df = pd.DataFrame(r.json()["daily"])
        df["city"] = city
        frames.append(df)
    return pd.concat(frames, ignore_index=True)

def load(df):
    df = df.rename(columns={"time": "weather_date"})
    df["loaded_at"] = pd.Timestamp.now()
    df.columns = [c.upper() for c in df.columns]

    conn = get_connection()
    try:
        success, _, n_rows, _ = write_pandas(
            conn, df, "RAW_WEATHER",
            auto_create_table=True, overwrite=True, use_logical_type=True,
        )
        print(f"Loaded {n_rows} rows (success={success})")
    finally:
        conn.close()   # always close, even if the load fails

if __name__ == "__main__":
    load(extract() )
    