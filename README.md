# ❄️ Winter Explorer

### Your Smart Winter Adventure Planner

**Don't hibernate. Explore smarter.**

[![Launch Winter Explorer](https://img.shields.io/badge/Launch-Winter%20Explorer-0284C7?style=for-the-badge&logo=streamlit&logoColor=white)](https://winter-explorer.streamlit.app/)

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Open-Meteo](https://img.shields.io/badge/Weather-Open--Meteo-0284C7)](https://open-meteo.com/)

## 🌨️ About the Project

Winter shouldn't mean putting outdoor adventures on hold. But planning a winter outing involves more than checking the temperature: wind chill, snowfall, daylight, trail conditions and personal preferences all matter.

**Winter Explorer** turns weather forecasts into personalized, actionable outdoor adventure plans. Built for Rhode Island outdoor enthusiasts and families, it helps users discover destinations, identify favorable weather windows and prepare for their adventures with confidence.

Instead of simply telling you what the weather will be, Winter Explorer helps answer four questions:

| | Question | How Winter Explorer helps |
|---|---|---|
| 🏔️ | **What to do?** | Personalized winter activity recommendations |
| 📍 | **Where to go?** | Curated destinations and an interactive map |
| 🕒 | **When to go?** | Optimal activity windows and a seven-day adventure outlook |
| 🎒 | **What to bring?** | Weather-aware clothing and equipment checklists |

## 🚀 Live Demo

**[Explore Winter Explorer →](https://winter-explorer.streamlit.app/)**

Choose a forecast location, select your preferred activities and adventure date, and let Winter Explorer help plan your next outing.

## ✨ Key Features

### 🌤️ Intelligent Weather Insights

- Current weather and seven-day forecasts powered by Open-Meteo.
- Interactive hourly temperature, feels-like temperature, wind chill, wind and precipitation charts.
- Winter-specific insights, including expected snowfall, modeled snow depth and wind gusts.
- Sunrise, sunset and available daylight information.

### 🏔️ Personalized Adventure Recommendations

- Explore hiking, walking, snowshoeing, skiing, photography and other winter activities in the destination catalog.
- Filter by activity type, difficulty, available time and family-friendly preferences.
- Weather suitability scores with explanations based on forecast conditions.
- Snow-dependent activity and resort availability notices.
- Discover destinations even when a favorable adventure window is unavailable.

### 📅 Smart Adventure Scheduling

- Compare weather suitability across the next seven days.
- Identify the best adventure day and recommended activity time window.
- Evaluate perceived temperature, wind gusts, precipitation and available daylight.
- Visualize recommended activity windows relative to sunrise and sunset, including the daylight remaining afterward.

### 🗺️ Interactive Destination Explorer

- Discover curated Rhode Island outdoor destinations on an interactive map.
- Select a destination to explore its available activities and recommendation details.
- Access destination websites and Google Maps directions.

### 🎒 Personalized Packing Lists

- Dynamically generated clothing and equipment recommendations based on the selected activity and its recommended weather window.
- Activity-specific gear and additional suggestions for colder, windier or wetter conditions.
- Interactive checklists to help users prepare before heading outdoors.

## ⚙️ How It Works

1. **Retrieve:** Fetch current, hourly and daily weather forecasts from Open-Meteo.
2. **Transform:** Process weather data, calculate wind chill and daylight duration, and organize hourly forecast conditions.
3. **Personalize:** Match activities from the destination catalog to the user's preferences.
4. **Evaluate:** Analyze potential activity windows using rule-based weather suitability scoring and daylight constraints.
5. **Recommend:** Rank suitable activities and compare the best available windows across seven days.
6. **Prepare:** Present destination information, interactive maps, weather visualizations and personalized packing lists.

The recommendation engine is rule-based and explainable. It keeps activity discovery separate from weather suitability, allowing users to browse destinations even when no recommended time window is available.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and recommendation engine |
| Streamlit | Interactive web application |
| Pandas | Data transformation and forecast analysis |
| Requests | Weather API integration |
| Open-Meteo | Current, hourly and daily weather forecasts |
| Altair | Interactive weather visualizations |
| PyDeck | Interactive destination maps |
| CSV | Curated activity and destination catalog |
| Git & GitHub | Version control and feature-branch development |
| Streamlit Community Cloud | Application hosting |

## 📂 Project Structure

```text
winter-explorer/
├── app.py                  # Streamlit interface and visualizations
├── weather.py              # Weather API integration and transformations
├── recommendations.py      # Activity scoring and adventure scheduling
├── packing.py              # Dynamic clothing and equipment recommendations
├── data/
│   └── activities.csv      # Destination and activity catalog
├── .streamlit/
│   └── config.toml          # Custom icy-blue winter theme
├── requirements.txt        # Python dependencies
├── .gitignore
└── README.md
```

## 💻 Run Locally

After cloning or downloading the repository, open a terminal in the project directory.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

Install dependencies and start the application:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

## 🌱 Future Enhancements

- Expand the destination catalog across New England.
- Add destination-specific forecasts and travel-time estimates.
- Integrate verified trail conditions, closures and resort operating information.
- Support additional seasonal activities and customizable adventure itineraries.

## ℹ️ Planning Notes

Winter Explorer is a planning aid. Weather suitability scores are heuristic estimates based on regional forecasts, not guarantees of safe conditions. Modeled snow depth may differ from actual trail conditions. Check official destination information, local weather alerts, access restrictions and equipment requirements before heading outdoors.

## 🏆 Hackathon

Created as a solo project for the **Providence Code & Coffee Winter Hackathon — December 12, 2026**.

Inspired by a love of outdoor exploration and the idea that technology can make winter adventures more accessible, enjoyable and easier to plan.

**Developed by Rumana Chowdhury** · [GitHub @rumana8463](https://github.com/rumana8463)

---

### ❄️ Don't hibernate. Explore smarter.

**[Plan your next winter adventure with Winter Explorer →](https://winter-explorer.streamlit.app/)**
