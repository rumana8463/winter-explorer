
from pathlib import Path

import pandas as pd


DATA_PATH = (
    Path(__file__).parent / "data" / "activities.csv"
)


def load_activities():
    return pd.read_csv(DATA_PATH)


def recommend_activities(
    activities,
    weather,
    selected_activities,
    difficulty,
    available_hours,
    family_only=False,
    snow_confirmed=False
):
    results = []

    temperature = float(weather["temperature_2m_max"])
    wind = float(weather["wind_speed_10m_max"])
    precipitation = float(
        weather["precipitation_probability_max"]
    )
    daylight = float(weather["daylight_hours"])
    weather_code = int(weather["weather_code"])

    # Suppress recommendations for selected hazardous
    # forecast conditions, including freezing rain.
    if weather_code in [56, 57, 66, 67, 95, 96, 99]:
        return pd.DataFrame()

    for _, activity in activities.iterrows():

        # Apply user preference filters
        if (
            selected_activities
            and activity["activity"] not in selected_activities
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

        if activity["requires_snow"] and not snow_confirmed:
            continue

        if activity["duration_hours"] > daylight:
            continue

        # Calculate a heuristic suitability score
        score = 100
        reasons = []

        if temperature >= 40:
            reasons.append("Milder winter temperatures")
        elif temperature >= 25:
            score -= 10
            reasons.append("Dress in warm layers")
        else:
            score -= 25
            reasons.append("Very cold temperatures")

        if wind >= 20:
            if activity["exposure"] == "Exposed":
                score -= 30
                reasons.append("Exposed to stronger winds")
            else:
                score -= 15
        elif wind >= 10:
            score -= 10
        else:
            reasons.append("Relatively light winds")

        if precipitation >= 70:
            score -= 25
            reasons.append("High precipitation probability")
        elif precipitation >= 40:
            score -= 10
        else:
            reasons.append("Lower precipitation probability")

        if activity["exposure"] == "Sheltered":
            reasons.append("Woodland setting")

        if activity["requires_snow"]:
            reasons.append("Requires adequate snow cover")

        if activity["family_friendly"]:
            reasons.append("Family-friendly option")

        result = activity.to_dict()

        result["score"] = max(0, min(100, score))
        result["reasons"] = "; ".join(reasons)

        results.append(result)

    if not results:
        return pd.DataFrame()

    return (
        pd.DataFrame(results)
        .sort_values("score", ascending=False)
        .reset_index(drop=True)
    )


if __name__ == "__main__":

    sample_weather = {
        "temperature_2m_max": 35,
        "wind_speed_10m_max": 8,
        "precipitation_probability_max": 10,
        "daylight_hours": 9,
        "weather_code": 2
    }

    results = recommend_activities(
        activities=load_activities(),
        weather=sample_weather,
        selected_activities=["Hiking", "Walking"],
        difficulty="Any",
        available_hours=3
    )

    print(results[
        ["name", "activity", "score", "reasons"]
    ].to_string(index=False))
