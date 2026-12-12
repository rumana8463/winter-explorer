
import streamlit as st
import pandas as pd
import pydeck as pdk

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


def temperature_gauge(label, temperature):

    temperature = float(temperature)

    min_temp = -20
    max_temp = 60

    position = max(
        0, min(100,
            (temperature - min_temp)
            / (max_temp - min_temp) * 100
        )
    )

    if temperature <= 0:
        color = "#818CF8"
    elif temperature <= 32:
        color = "#38BDF8"
    elif temperature <= 45:
        color = "#BAE6FD"
    else:
        color = "#FACC15"

    st.markdown(
        f"""
            <div style="padding: 8px 0 20px 0;">

            <div style="font-size: 15px; color: #BDD8E9;">
                {label}
            </div>

            <div style="font-size: 36px; font-weight: 700;
                        color: {color}; margin-bottom: 18px;">
                {temperature:.1f}°F
            </div>

            <div style="
                position: relative;
                height: 14px;
                border-radius: 10px;
                background: linear-gradient(
                    to right,
                    #4338CA 0%,
                    #38BDF8 35%,
                    #BAE6FD 65%,
                    #FACC15 82%,
                    #F97316 100%
                );
            ">

            <div style="
                position: absolute;
                left: 65%;
                top: -5px;
                height: 24px;
                border-left: 2px dashed white;
            "></div>

            <div style="
                position: absolute;
                left: {position}%;
                top: 50%;
                transform: translate(-50%, -50%);
                width: 18px;
                height: 18px;
                border: 3px solid white;
                border-radius: 50%;
                background: #0B1929;
                box-shadow: 0 0 8px rgba(255,255,255,0.5);
            "></div>

            </div>

            <div style="
                position: relative;
                height: 25px;
                margin-top: 8px;
                font-size: 11px;
                color: #BDD8E9;
            ">
                <span style="position:absolute; left:0;">
                    -20°F
                </span>
                <span style="position:absolute; left:65%;
                            transform:translateX(-50%);">
                    32°F
                </span>
                <span style="position:absolute; right:0;">
                    60°F
                </span>
            </div>

            </div>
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

with c1:
    temperature_gauge(
        "🌡️ Temperature",
        current["temperature_2m"]
    )

with c2:
    temperature_gauge(
        "❄️ Feels Like",
        current["apparent_temperature"]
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

# Weather conditions
c1, c2, c3, c4 = st.columns(4)

with c1:
    temperature_gauge(
        "🌡️ High Temperature",
        day_weather["temperature_2m_max"]
    )

with c2:
    temperature_gauge(
        "❄️ Low Temperature",
        day_weather["temperature_2m_min"]
    )

c3.metric(
    "💨 Maximum Wind",
    f"{day_weather['wind_speed_10m_max']} mph"
)

c4.metric(
    "🌨️ Precipitation",
    f"{day_weather['precipitation_probability_max']}%"
)

# Daylight information
c1, c2, c3 = st.columns(3)

c1.metric(
    "🌅 Sunrise",
    day_weather["sunrise"].strftime("%I:%M %p").lstrip("0")
)

c2.metric(
    "🌇 Sunset",
    day_weather["sunset"].strftime("%I:%M %p").lstrip("0")
)

total_minutes = round(day_weather["daylight_hours"] * 60)
hours, minutes = divmod(total_minutes, 60)

c3.metric(
    "☀️ Total Daylight",
    f"{hours}h {minutes}m"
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

    st.subheader("Explore Winter Destinations")
    st.info(
        "Hover over a marker for a quick preview. "
        "Click the marker to view full activity details below the map.",
        icon="ℹ️"
    )

    if not results.empty:

        # Group activities by destination
        map_data = (
            results.groupby(
                ["name", "city", "latitude", "longitude"],
                as_index=False
            )
            .agg(
                activities=("activity", lambda x: ", ".join(sorted(set(x)))),
                best_score=("score", "max"),
                activity_count=("activity", "count")
            )
        )

        # Create interactive map markers
        layer = pdk.Layer(
            "ScatterplotLayer",
            id="destinations",
            data=map_data,
            get_position="[longitude, latitude]",
            get_fill_color=[56, 189, 248, 220],
            get_line_color=[234, 246, 255],
            get_radius=450,
            radius_min_pixels=8,
            radius_max_pixels=18,
            line_width_min_pixels=2,
            stroked=True,
            filled=True,
            pickable=True,
            auto_highlight=True,
            highlight_color=[255, 215, 0, 220]
        )

        # Center the map on recommended destinations
        view_state = pdk.ViewState(
            latitude=map_data["latitude"].mean(),
            longitude=map_data["longitude"].mean(),
            zoom=9,
            pitch=0,
            bearing=0
        )

        # Hover tooltip
        tooltip = {
            "html": """
                <b style="font-size:16px;">{name}</b><br/>
                {city}, Rhode Island<br/><br/>
                <b>Activities:</b> {activities}<br/>
                <b>Weather suitability:</b> {best_score}/100<br/><br/>
                <span style="color:#38BDF8;">
                    Click the map marker for details ↓
                </span>
            """,
            "style": {
                "backgroundColor": "#162D43",
                "color": "#EAF6FF",
                "fontSize": "12px",
                "padding": "10px",
                "borderRadius": "8px",
                "maxWidth": "280px"
            }
        }

        # Render the interactive map
        deck = pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            tooltip=tooltip,
            map_style=None
        )

        event = st.pydeck_chart(
            deck,
            height=500,
            selection_mode="single-object",
            on_select="rerun",
            key="destination_map"
        )

        # Retrieve the clicked destination
        selected = event.selection.objects.get(
            "destinations", []
        )

        if selected:

            destination = selected[0]

            destination_activities = results[
                (results["name"] == destination["name"])
                & (results["city"] == destination["city"])
                & (results["latitude"] == destination["latitude"])
                & (results["longitude"] == destination["longitude"])
            ]

            if not destination_activities.empty:

                st.divider()
                st.header(f"📍 {destination['name']}")
                st.caption(f"{destination['city']}, Rhode Island")

                for _, activity in destination_activities.iterrows():

                    with st.container(border=True):

                        st.subheader(activity["activity"])

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Difficulty",
                            activity["difficulty"]
                        )

                        col2.metric(
                            "Duration",
                            f"{activity['duration_hours']} hrs"
                        )

                        col3.metric(
                            "Suitability",
                            f"{activity['score']}/100"
                        )

                        st.progress(int(activity["score"]))
                        st.write(activity["description"])
                        st.caption(activity["reasons"])

                        if activity["family_friendly"]:
                            st.write("👨‍👩‍👧 Family-friendly")

                        if activity["requires_snow"]:
                            st.write("❄️ Requires adequate snow cover")

                st.link_button(
                    "🌐 Visit official website",
                    destination_activities.iloc[0]["website"]
                )

                directions_url = (
                    "https://www.google.com/maps/dir/"
                    "?api=1"
                    f"&destination={destination['latitude']},"
                    f"{destination['longitude']}"
                )

                st.link_button(
                    "🚗 Get directions",
                    directions_url
                )

        else:
            st.info("Select a destination on the map to see its details.")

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
