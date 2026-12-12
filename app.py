
import streamlit as st
import pandas as pd

from weather import get_weather, get_daily_forecast
from recommendations import (
    load_activities,
    recommend_activities
)

st.set_page_config(
    page_title="Winter Explorer",
    page_icon="❄️",
    layout="wide"
)

st.title("❄️ Winter Explorer")
st.subheader("Your Smart Winter Adventure Planner")
st.markdown(
    """
    <p style="
        font-size: 26px;
        font-weight: 700;
        font-style: italic;
        color: #38BDF8;
        letter-spacing: 0.5px;
        margin-top: 8px;
        margin-bottom: 24px;
    ">
        Don't hibernate. Explore smarter.
    </p>
    """,
    unsafe_allow_html=True
)


@st.cache_data(ttl=900)
def load_weather(latitude, longitude):
    return get_weather(latitude, longitude)


@st.cache_data
def load_activity_data():
    return load_activities()


activities = load_activity_data()

locations = {
    "Providence": (41.8240, -71.4128),
    "Lincoln": (41.9210, -71.4350),
    "Warwick": (41.7001, -71.4162),
    "Bristol": (41.6771, -71.2662),
    "Jamestown": (41.4970, -71.3673)
}

# Sidebar
with st.sidebar:

    st.header("🧭 Plan Your Adventure")

    location = st.selectbox(
        "Forecast reference location",
        list(locations.keys())
    )

    selected_activities = st.multiselect(
        "Preferred activities",
        sorted(activities["activity"].unique())
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Any", "Easy", "Moderate"]
    )

    available_hours = st.slider(
        "Available activity time (hours)",
        min_value=1.0,
        max_value=8.0,
        value=3.0,
        step=0.5
    )

    family_only = st.checkbox(
        "Family-friendly activities only"
    )

    snow_confirmed = st.checkbox(
        "I have confirmed adequate snow cover"
    )

    st.caption(
        "Leave activities unselected to explore all options."
    )

latitude, longitude = locations[location]

try:
    weather = load_weather(latitude, longitude)
    current = weather["current"]
    forecast = get_daily_forecast(weather)

except Exception as error:
    st.error(f"Unable to load weather: {error}")
    st.stop()


# Current weather
st.header(f"📍 {location}, Rhode Island")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Temperature",
    f"{current['temperature_2m']} °F"
)

c2.metric(
    "Feels Like",
    f"{current['apparent_temperature']} °F"
)

c3.metric(
    "Wind",
    f"{current['wind_speed_10m']} mph"
)

c4.metric(
    "Today's Sunset",
    forecast.iloc[0]["sunset"].strftime("%I:%M %p")
)

# Adventure date
selected_date = st.selectbox(
    "📅 When would you like to explore?",
    forecast["time"].dt.date.tolist(),
    format_func=lambda date: date.strftime("%A, %B %d")
)

day_weather = forecast[
    forecast["time"].dt.date == selected_date
].iloc[0]

st.subheader("Your Adventure Day")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "High Temperature",
    f"{day_weather['temperature_2m_max']} °F"
)

c2.metric(
    "Maximum Wind",
    f"{day_weather['wind_speed_10m_max']} mph"
)

c3.metric(
    "Precipitation",
    f"{day_weather['precipitation_probability_max']}%"
)

c4.metric(
    "Daylight",
    f"{day_weather['daylight_hours']:.1f} hrs"
)

# Generate recommendations
results = recommend_activities(
    activities=activities,
    weather=day_weather,
    selected_activities=selected_activities,
    difficulty=difficulty,
    available_hours=available_hours,
    family_only=family_only,
    snow_confirmed=snow_confirmed
)

st.divider()

recommendation_tab, map_tab, forecast_tab = st.tabs([
    "🏔️ Recommended Adventures",
    "🗺️ Explore Map",
    "🌤️ Weather Forecast"
])

with recommendation_tab:

    if results.empty:
        st.info(
            "No matching activities. Try changing your "
            "preferences or selecting a different date."
        )

    else:
        st.subheader(
            f"{len(results)} matching adventures"
        )

        for _, activity in results.iterrows():

            with st.container(border=True):

                left, right = st.columns([4, 1])

                with left:
                    st.markdown(f"### {activity['name']}")

                    st.write(
                        f"📍 {activity['city']} | "
                        f"{activity['activity']} | "
                        f"{activity['difficulty']} | "
                        f"{activity['duration_hours']} hrs"
                    )

                    st.write(activity["description"])

                    st.caption(activity["reasons"])

                    st.link_button(
                        "Visit official website",
                        activity["website"]
                    )

                with right:
                    st.metric(
                        "Suitability",
                        f"{activity['score']}/100"
                    )

                    st.progress(activity["score"])

with map_tab:

    if not results.empty:
        st.map(
            results[
                ["latitude", "longitude"]
            ].drop_duplicates(),
            zoom=9
        )
    else:
        st.info("No matching destinations to display.")

with forecast_tab:

    st.subheader("7-Day Temperature Forecast")

    st.line_chart(
        forecast.set_index("time")[
            ["temperature_2m_max", "temperature_2m_min"]
        ]
    )

    display_forecast = forecast[
        [
            "time",
            "temperature_2m_max",
            "temperature_2m_min",
            "wind_speed_10m_max",
            "precipitation_probability_max",
            "daylight_hours"
        ]
    ].copy()

    display_forecast.columns = [
        "Date",
        "High (°F)",
        "Low (°F)",
        "Max Wind (mph)",
        "Precipitation (%)",
        "Daylight (hrs)"
    ]

    st.dataframe(
        display_forecast,
        hide_index=True
    )

st.divider()

st.caption(
    "Weather data: Open-Meteo | "
    "Activity information: Official park websites"
)

st.caption(
    "Recommendations use a regional forecast and estimated "
    "activity durations. Check destination-specific weather, "
    "trail conditions and opening hours before visiting."
)
