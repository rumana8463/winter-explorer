
import streamlit as st
import pandas as pd
import pydeck as pdk
import altair as alt
from packing import generate_packing_list
import requests

from weather import (
    get_weather, 
    get_daily_forecast, 
    get_hourly_forecast)

from recommendations import (
    load_activities,
    recommend_activities,
    build_adventure_outlook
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



def display_packing_list(activity, context):

    if pd.isna(activity["best_start"]):
        return

    packing = generate_packing_list(activity)

    unique_id = (
        f"{context}_"
        f"{activity['name']}_"
        f"{activity['city']}_"
        f"{activity['activity']}_"
        f"{activity['best_start'].date()}"
    )

    with st.expander(
        "🎒 Your Personalized Packing List",
        expanded=False
    ):

        st.caption(
            f"Customized for {activity['activity']} "
            f"with perceived temperatures as low as "
            f"{activity['window_feels_like']:.0f}°F "
            f"and gusts up to "
            f"{activity['window_gust']:.0f} mph."
        )

        left, right = st.columns(2)

        with left:

            st.markdown("### 🧥 Clothing")

            for index, item in enumerate(
                packing["clothing"]
            ):

                st.checkbox(
                    item,
                    key=f"{unique_id}_clothing_{index}_{item}"
                )

        with right:

            st.markdown("### 🎒 Equipment")

            for index, item in enumerate(
                packing["equipment"]
            ):

                st.checkbox(
                    item,
                    key=f"{unique_id}_equipment_{index}_{item}"
                )

        st.caption(
            "Suggested essentials based on forecast "
            "conditions and activity type. Adjust for "
            "actual terrain, conditions and personal needs."
        )


def display_daylight_timeline(activity, day_weather):

    if pd.isna(activity["best_start"]):
        return

    sunrise = day_weather["sunrise"]
    sunset = day_weather["sunset"]

    start = activity["best_start"]
    end = activity["best_end"]

    daylight_seconds = (
        sunset - sunrise
    ).total_seconds()

    if daylight_seconds <= 0:
        return

    start_position = (
        (start - sunrise).total_seconds()
        / daylight_seconds * 100
    )

    end_position = (
        (end - sunrise).total_seconds()
        / daylight_seconds * 100
    )

    start_position = max(0, min(100, start_position))
    end_position = max(0, min(100, end_position))

    width = max(0, end_position - start_position)

    sunrise_text = sunrise.strftime(
        "%I:%M %p"
    ).lstrip("0")

    sunset_text = sunset.strftime(
        "%I:%M %p"
    ).lstrip("0")

    remaining = round(
        (sunset - end).total_seconds() / 60
    )

    hours, minutes = divmod(max(0, remaining), 60)

    st.markdown(
        f"""
            <div style="padding: 12px 0;">

            <div style="
                color: #FACC15;
                font-size: 15px;
                text-align: center;
                font-weight: 600;
            ">
                ☀️ Available Daylight
            </div>

            <svg viewBox="0 0 320 70"
                style="width:100%; height:70px;">
                <path d="M10 65 Q160 -55 310 65"
                    fill="none"
                    stroke="#FACC15"
                    stroke-width="2"
                    stroke-dasharray="5 5"/>
                <circle cx="160" cy="5" r="5"
                        fill="#FACC15"/>
            </svg>

            <div style="
                position: relative;
                height: 16px;
                border-radius: 10px;
                background: linear-gradient(
                    to right,
                    #FB923C,
                    #FACC15,
                    #FB923C
                );
            ">

            <div style="
                position: absolute;
                left: {start_position}%;
                width: {width}%;
                height: 100%;
                background-color: #38BDF8;
                border-radius: 5px;
                box-shadow: 0 0 8px #38BDF8;
            "></div>

            </div>

            <div style="
                display: flex;
                justify-content: space-between;
                margin-top: 8px;
                color: #BDD8E9;
                font-size: 13px;
            ">
                <span>🌅 {sunrise_text}</span>
                <span>🌇 {sunset_text}</span>
            </div>

            <div style="
                text-align: center;
                color: #38BDF8;
                font-size: 13px;
                margin-top: 10px;
            ">
                ■ Recommended adventure window
            </div>

            <div style="
                text-align: center;
                color: #BDD8E9;
                font-size: 13px;
                margin-top: 5px;
            ">
                {hours}h {minutes}m of daylight remaining
                after your adventure
            </div>

            </div>
        """,
        unsafe_allow_html=True
    )


def display_adventure_window(activity):

    if pd.isna(activity["best_start"]):
        st.info(
            "🕒 No recommended time window for this date. "
            "Explore another date for better conditions "
            "or more available daylight."
        )
        return

    start = activity["best_start"].strftime("%I:%M %p").lstrip("0")
    end = activity["best_end"].strftime("%I:%M %p").lstrip("0")

    st.markdown(
        f"""
        <div style="
            background-color: #DCECF7;
            border-left: 4px solid #0284C7;
            border-radius: 8px;
            padding: 14px;
            margin: 12px 0;
        ">
            <div style="color: #0369A1; font-size: 14px;">
                ☀️ Recommended Adventure Time
            </div>
            <div style="
                color: #12344D;
                font-size: 24px;
                font-weight: 700;
            ">
                {start} – {end}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Temperature Range",
        f"{activity['window_temp_min']:.0f}–"
        f"{activity['window_temp_max']:.0f}°F"
    )

    c2.metric(
        "Lowest Perceived Temp",
        f"{activity['window_feels_like']:.0f}°F"
    )

    c3.metric(
        "Maximum Gusts",
        f"{activity['window_gust']:.0f} mph"
    )

    st.caption(
        f"Maximum precipitation probability: "
        f"{activity['window_precipitation']:.0f}%"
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

            <div style="font-size: 15px; color: #12344D;">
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
                color: #12344D;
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


@st.cache_data(ttl=3600)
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
    hourly_forecast = get_hourly_forecast(weather)

#except Exception as error:
except requests.exceptions.HTTPError as e:
    if e.response is not None and e.response.status_code == 429:
        st.warning(
            "Weather service is temporarily busy. "
            "Please try again later."
        )
    else:
        st.error("Weather data is temporarily unavailable.")

    st.stop()

except Exception as e:
    st.error("Unable to retrieve weather data.")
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
    format_func=lambda date: date.strftime("%A, %B %d"),
    key="adventure_date"
)

day_weather = forecast[
    forecast["time"].dt.date == selected_date
].iloc[0]

day_hourly = hourly_forecast[
    hourly_forecast["time"].dt.date == selected_date
].copy()

local_now = pd.Timestamp.now(
    tz=weather["timezone"]
).tz_localize(None)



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


st.subheader("❄️ Winter Conditions")


with st.expander(
    "📈 Explore Hourly Weather Conditions",
    expanded=False
):

    
    st.subheader("Hourly Temperature Forecast")

    temperature_chart = day_hourly[
        [
            "time",
            "temperature_2m",
            "apparent_temperature",
            "wind_chill"
        ]
    ].rename(columns={
        "temperature_2m": "Temperature",
        "apparent_temperature": "Feels Like",
        "wind_chill": "Wind Chill"
    })

    temperature_chart = temperature_chart.melt(
        id_vars="time",
        var_name="Metric",
        value_name="Temperature_Value"
    )

    chart = alt.Chart(temperature_chart).mark_line(
        point=True,
        strokeWidth=2.5
    ).encode(
        x=alt.X(
            "time:T",
            title="Time of Day",
            axis=alt.Axis(
                format="%I %p",
                tickCount=8,
                labelAngle=0
            )
        ),
        y=alt.Y(
            "Temperature_Value:Q",
            title="Temperature (°F)",
            scale=alt.Scale(zero=False)
        ),
        color=alt.Color(
            "Metric:N",
            scale=alt.Scale(
                domain=[
                    "Temperature",
                    "Feels Like",
                    "Wind Chill"
                ],
                range=[
                    "#0284C7",
                    "#D97706",
                    "#7C3AED"
                ]
            ),
            legend=alt.Legend(
                orient="top",
                title=None
            )
        ),
        tooltip=[
            alt.Tooltip(
                "time:T",
                title="Time",
                format="%I:%M %p"
            ),
            alt.Tooltip("Metric:N"),
            alt.Tooltip(
                "Temperature_Value:Q",
                format=".1f",
                title="Temperature (°F)"
            )
        ]
    ).properties(height=300).interactive()

    st.altair_chart(chart, width="stretch")


    temperature_chart = day_hourly.set_index("time")[
        [
            "temperature_2m",
            "apparent_temperature",
            "wind_chill"
        ]
    ].rename(columns={
        "temperature_2m": "Temperature",
        "apparent_temperature": "Feels Like",
        "wind_chill": "Wind Chill"
    })

    st.subheader("Hourly Wind Conditions")

    wind_chart = day_hourly.set_index("time")[
        [
            "wind_speed_10m",
            "wind_gusts_10m"
        ]
    ].rename(columns={
        "wind_speed_10m": "Wind Speed",
        "wind_gusts_10m": "Wind Gusts"
    })

    st.line_chart(wind_chart)

    st.subheader("Hourly Precipitation Probability")

    st.bar_chart(
        day_hourly.set_index("time")[
            "precipitation_probability"
        ]
    )

    st.subheader("Estimated Snow Depth (inches)")

    st.area_chart(
        day_hourly.set_index("time")[
            "snow_depth_inches"
        ]
    )


c1, c2, c3, c4 = st.columns(4)

with c1:
    temperature_gauge(
        "Lowest Feels Like",
        day_weather["apparent_temperature_min"]
    )

c2.metric(
    "💨 Maximum Wind Gusts",
    f"{day_weather['wind_gusts_10m_max']} mph"
)

snowfall_unit = weather["daily_units"]["snowfall_sum"]

c3.metric(
    "🌨️ Expected Snowfall",
    f"{day_weather['snowfall_sum']} {snowfall_unit}"
)

snow_depth = day_hourly["snow_depth_inches"].max()

c4.metric(
    "❄️ Estimated Max Snow Depth",
    f"{snow_depth:.1f} in"
    if pd.notna(snow_depth)
    else "Unavailable"
)


# Generate recommendations
results = recommend_activities(
    activities=activities,
    weather=day_weather,
    selected_activities=selected_activities,
    difficulty=difficulty,
    available_hours=available_hours,
    family_only=family_only,
    snow_confirmed=snow_confirmed,
    hourly=day_hourly,
    local_now=local_now
)

st.divider()
st.header("📅 Your 7-Day Adventure Outlook")

outlook = build_adventure_outlook(
    activities=activities,
    forecast=forecast,
    hourly_forecast=hourly_forecast,
    selected_activities=selected_activities,
    difficulty=difficulty,
    available_hours=available_hours,
    family_only=family_only,
    snow_confirmed=snow_confirmed,
    local_now=local_now
)

eligible_days = [
    day for day in outlook
    if day["score"] is not None
]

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
                    display_adventure_window(activity)
                    display_daylight_timeline(activity, day_weather)

                    display_packing_list(
                        activity,
                        context="recommendation"
                    )

                    st.caption(activity["reasons"])

                    st.link_button(
                        "Visit official website",
                        activity["website"]
                    )

                    with right:
                        if pd.notna(activity["score"]):
                            st.metric(
                                "Weather Suitability",
                                f"{int(activity['score'])}/100"
                            )
                            st.progress(int(activity["score"]))
                        else:
                            st.metric(
                                "Weather Suitability",
                                "N/A"
                            )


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

                        if pd.notna(activity["score"]):
                            col3.metric(
                                "Weather Suitability",
                                f"{int(activity['score'])}/100"
                            )
                            st.progress(int(activity["score"]))
                        else:
                            col3.metric(
                                "Weather Suitability",
                                "N/A"
                            )
                        st.write(activity["description"])
                        display_adventure_window(activity)
                        display_daylight_timeline(activity, day_weather)
                        display_packing_list(
                            activity,
                            context="map"
                        )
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
