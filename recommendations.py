
from pathlib import Path

import pandas as pd

import math


DATA_PATH = (
    Path(__file__).parent / "data" / "activities.csv"
)


def load_activities():
    return pd.read_csv(DATA_PATH).drop_duplicates(
        subset=[
            "name",
            "city",
            "activity",
            "latitude",
            "longitude"
        ]
    ).reset_index(drop=True)


def find_best_window(
    hourly,
    sunrise,
    sunset,
    duration_hours,
    exposure,
    local_now
):

    best_window = None

    hourly = hourly.sort_values("time")

    earliest_start = max(
        sunrise,
        local_now
    ).ceil("h")

    # Finish 30 minutes before sunset
    latest_end = sunset - pd.Timedelta(minutes=30)

    required_hours = math.ceil(duration_hours)

    required_columns = [
        "temperature_2m",
        "apparent_temperature",
        "wind_chill",
        "wind_speed_10m",
        "wind_gusts_10m",
        "precipitation_probability",
        "weather_code"
    ]

    hazardous_codes = {
        48, 56, 57, 65, 66, 67,
        75, 82, 86, 95, 96, 97, 99
    }

    for start in hourly["time"]:

        if start < earliest_start:
            continue

        end = start + pd.Timedelta(
            hours=duration_hours
        )

        if end > latest_end:
            continue

        sample_end = start + pd.Timedelta(
            hours=required_hours
        )

        window = hourly[
            (hourly["time"] >= start)
            & (hourly["time"] <= sample_end)
        ]

        if len(window) != required_hours + 1:
            continue

        if window[required_columns].isna().any().any():
            continue

        if window["weather_code"].isin(
            hazardous_codes
        ).any():
            continue

        lowest_temperature = min(
            window["apparent_temperature"].min(),
            window["wind_chill"].min()
        )

        maximum_wind = window[
            "wind_speed_10m"
        ].max()

        maximum_gust = window[
            "wind_gusts_10m"
        ].max()

        precipitation = window[
            "precipitation_probability"
        ].max()

        # Conservative application screening rules
        if lowest_temperature <= -15:
            continue

        if maximum_gust >= 45:
            continue

        score = 100
        reasons = []

        # Cold exposure
        if lowest_temperature >= 40:
            reasons.append("Milder perceived temperature")

        elif lowest_temperature >= 32:
            score -= 5

        elif lowest_temperature >= 20:
            score -= 15
            reasons.append("Cold conditions")

        elif lowest_temperature >= 10:
            score -= 25
            reasons.append("Dress for very cold conditions")

        else:
            score -= 40
            reasons.append("Significant cold exposure")

        # Sustained wind
        if maximum_wind >= 20:
            score -= 25 if exposure == "Exposed" else 15

        elif maximum_wind >= 10:
            score -= 10

        else:
            reasons.append("Relatively light winds")

        # Wind gusts
        if maximum_gust >= 30:
            score -= 20
            reasons.append("Strong wind gusts")

        elif maximum_gust >= 20:
            score -= 10

        # Precipitation
        if precipitation >= 70:
            score -= 25
            reasons.append("High precipitation probability")

        elif precipitation >= 40:
            score -= 10

        else:
            reasons.append("Lower precipitation probability")

        score = max(0, min(100, score))

        candidate = {
            "start": start,
            "end": end,
            "score": score,
            "temperature_min": window[
                "temperature_2m"
            ].min(),
            "temperature_max": window[
                "temperature_2m"
            ].max(),
            "feels_like_min": lowest_temperature,
            "wind_max": maximum_wind,
            "gust_max": maximum_gust,
            "precipitation_max": precipitation,
            "snow_depth": window[
                "snow_depth_inches"
            ].min(),
            "reasons": reasons
        }

        if (
            best_window is None
            or score > best_window["score"]
        ):
            best_window = candidate

    return best_window



def recommend_activities(
    activities,
    weather,
    selected_activities,
    difficulty,
    available_hours,
    family_only=False,
    snow_confirmed=False,
    *,
    hourly,
    local_now
):

    results = []

    for _, activity in activities.iterrows():

        # User preference filters
        if (
            selected_activities
            and activity["activity"]
            not in selected_activities
        ):
            continue

        if (
            difficulty != "Any"
            and activity["difficulty"] != difficulty
        ):
            continue

        if activity["duration_hours"] > available_hours:
            continue

        if family_only and not activity["family_friendly"]:
            continue

        # Find the most favorable activity time
        best = find_best_window(
            hourly=hourly,
            sunrise=weather["sunrise"],
            sunset=weather["sunset"],
            duration_hours=activity["duration_hours"],
            exposure=activity["exposure"],
            local_now=local_now
        )

        if best is None:
            best = {
                "start": pd.NaT,
                "end": pd.NaT,
                "score": None,
                "temperature_min": float("nan"),
                "temperature_max": float("nan"),
                "feels_like_min": float("nan"),
                "wind_max": float("nan"),
                "gust_max": float("nan"),
                "precipitation_max": float("nan"),
                "snow_depth": float("nan"),
                "reasons": [
                    "No suitable daylight activity window found "
                    "for the selected date."
                ]
            }

        score = best["score"]
        reasons = best["reasons"].copy()

        availability = "No special snow requirement"

        # Downhill skiing
        if activity["activity"] in [
            "Downhill skiing",
            "Ice skating",
            "Snow tubing"
        ]:

            availability = "Check venue operations"

            reasons.append(
                "Verify venue operating status"
            )

        # Natural snow activities
        elif activity["requires_snow"]:

            if snow_confirmed:
                availability = "Snow cover confirmed by user"

            else:
                availability = "Snow cover unconfirmed"

                reasons.append(
                    "Confirm adequate snow cover"
                )

            if pd.notna(best["snow_depth"]):
                reasons.append(
                    f"Regional estimated minimum snow depth: "
                    f"{best['snow_depth']:.1f} inches"
                )

                if best["snow_depth"] < 1:
                    reasons.append(
                        "Forecast suggests little natural snow"
                    )

        if activity["exposure"] == "Sheltered":
            reasons.append("Sheltered woodland setting")

        if activity["family_friendly"]:
            reasons.append("Family-friendly option")

        result = activity.to_dict()

        result.update({
            "score": score,
            "availability": availability,
            "reasons": "; ".join(reasons),
            "best_start": best["start"],
            "best_end": best["end"],
            "window_temp_min": best["temperature_min"],
            "window_temp_max": best["temperature_max"],
            "window_feels_like": best["feels_like_min"],
            "window_wind": best["wind_max"],
            "window_gust": best["gust_max"],
            "window_precipitation": best["precipitation_max"],
            "window_snow_depth": best["snow_depth"]
        })

        results.append(result)

    if not results:
        return pd.DataFrame()

    return (
        pd.DataFrame(results)
        .sort_values("score", ascending=False)
        .reset_index(drop=True)
    )


def build_adventure_outlook(
    activities,
    forecast,
    hourly_forecast,
    selected_activities,
    difficulty,
    available_hours,
    family_only,
    snow_confirmed,
    local_now
):

    outlook = []

    for _, day in forecast.iterrows():

        adventure_date = day["time"].date()

        day_hourly = hourly_forecast[
            hourly_forecast["time"].dt.date
            == adventure_date
        ]

        daily_results = recommend_activities(
            activities=activities,
            weather=day,
            selected_activities=selected_activities,
            difficulty=difficulty,
            available_hours=available_hours,
            family_only=family_only,
            snow_confirmed=snow_confirmed,
            hourly=day_hourly,
            local_now=local_now
        )

                # Only consider activities with valid adventure windows
        if not daily_results.empty:
            daily_results = daily_results[
                daily_results["best_start"].notna()
                & daily_results["best_end"].notna()
                & daily_results["score"].notna()
            ]

        if daily_results.empty:
            outlook.append({
                "date": adventure_date,
                "score": None,
                "matches": 0,
                "destination": None,
                "activity": None,
                "best_time": None,
                "availability": None
            })
            continue

        best = daily_results.iloc[0]

        start = best["best_start"].strftime(
            "%I:%M %p"
        ).lstrip("0")

        end = best["best_end"].strftime(
            "%I:%M %p"
        ).lstrip("0")

        outlook.append({
            "date": adventure_date,
            "score": int(best["score"]),
            "matches": len(daily_results),
            "destination": best["name"],
            "activity": best["activity"],
            "best_time": f"{start} – {end}",
            "availability": best["availability"]
        })

    return outlook
