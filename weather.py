
import requests
import pandas as pd

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(latitude, longitude, forecast_days=7):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "apparent_temperature",
            "weather_code",
            "wind_speed_10m",
            "precipitation"
        ],
        "daily": [
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max",
            "snowfall_sum",
            "wind_speed_10m_max",
            "sunrise",
            "sunset"
        ],
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": "auto",
        "forecast_days": forecast_days
    }

    response = requests.get(
        WEATHER_API_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def get_daily_forecast(weather_data):
    df = pd.DataFrame(weather_data["daily"])

    df["time"] = pd.to_datetime(df["time"])
    df["sunrise"] = pd.to_datetime(df["sunrise"])
    df["sunset"] = pd.to_datetime(df["sunset"])

    df["daylight_hours"] = (
        df["sunset"] - df["sunrise"]
    ).dt.total_seconds() / 3600

    return df


if __name__ == "__main__":
    weather = get_weather(41.8240, -71.4128)

    print("Current Weather:")
    print(weather["current"])

    print("\n7-Day Forecast:")
    print(get_daily_forecast(weather).to_string(index=False))
