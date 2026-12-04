"""WeatherWise: a polished Streamlit weather dashboard."""
from datetime import datetime
import streamlit as st

from weather_service import (
    WeatherAPIError,
    get_current_weather,
    get_five_day_forecast,
    validate_city_name,
    weather_icon,
)

st.set_page_config(
    page_title="WeatherWise",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .stApp { background: linear-gradient(145deg, #edf5ff 0%, #f8fbff 48%, #ffffff 100%); }
  h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #142b49; }
  .hero { padding: 1.4rem 1.6rem; border-radius: 22px; color: white;
          background: linear-gradient(115deg, #102b50, #2467a5 68%, #58a7d8);
          margin-bottom: 1rem; }
  .hero h1 { color: white; margin: 0; font-size: 2.2rem; }
  .hero p { color: #e3f1ff; margin: .35rem 0 0; }
  .weather-panel { background: rgba(255,255,255,.88); border: 1px solid #dce9f7;
                   border-radius: 18px; padding: 1.1rem; }
  [data-testid="stMetric"] { background: white; padding: 1rem; border: 1px solid #e1ebf6;
                              border-radius: 15px; }
  .big-temp { font-size: 3.4rem; font-weight: 800; color: #15365c; line-height: 1.1; }
  .muted { color: #60758d; }
  div.stButton > button[kind="primary"], div.stFormSubmitButton > button {
    border-radius: 12px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

if "weather_result" not in st.session_state:
    st.session_state.weather_result = None
if "recent_cities" not in st.session_state:
    st.session_state.recent_cities = []

with st.sidebar:
    st.markdown("## 🌦️ WeatherWise")
    st.caption("Your everyday weather companion")
    unit = st.radio("Temperature unit", ["°C", "°F"], horizontal=True)
    wind_unit = st.radio("Wind speed", ["km/h", "m/s"], horizontal=True)
    st.divider()
    st.markdown("**Recent searches**")
    if st.session_state.recent_cities:
        for recent in st.session_state.recent_cities[:5]:
            if st.button(f"📍 {recent}", key=f"recent_{recent}", use_container_width=True):
                st.session_state.city_to_search = recent
    else:
        st.caption("Your recent searches will appear here.")
    st.divider()
    st.caption("Weather data by OpenWeatherMap")

st.markdown("""
<div class="hero">
  <h1>WeatherWise ☀️</h1>
  <p>Understand today. Prepare for tomorrow. Wherever life takes you.</p>
</div>
""", unsafe_allow_html=True)

with st.form("weather_search", clear_on_submit=False):
    c1, c2 = st.columns([5, 1])
    with c1:
        city_input = st.text_input(
            "Search a city",
            value=st.session_state.pop("city_to_search", ""),
            placeholder="Try Mangaluru, Bengaluru, London...",
            label_visibility="collapsed",
        )
    with c2:
        submitted = st.form_submit_button("Search weather", type="primary", use_container_width=True)

if submitted:
    try:
        city = validate_city_name(city_input)
        with st.spinner(f"Finding the latest weather for {city}..."):
            current = get_current_weather(city)
            forecast = get_five_day_forecast(
                current["coordinates"]["lat"], current["coordinates"]["lon"]
            )
        st.session_state.weather_result = {"current": current, "forecast": forecast}
        st.session_state.recent_cities = [city] + [
            item for item in st.session_state.recent_cities if item.lower() != city.lower()
        ]
    except ValueError as exc:
        st.error(str(exc))
    except WeatherAPIError as exc:
        st.error(str(exc))
    except Exception:
        st.error("Something unexpected happened. Please try again in a moment.")

result = st.session_state.weather_result
if result:
    current = result["current"]
    forecast = result["forecast"]
    temp = current["temperature"] if unit == "°C" else current["temperature"] * 9 / 5 + 32
    feels = current["feels_like"] if unit == "°C" else current["feels_like"] * 9 / 5 + 32
    suffix = unit
    wind = current["wind_speed"] * 3.6 if wind_unit == "km/h" else current["wind_speed"]

    st.markdown(f"### 📍 {current['city']}, {current['country']}")
    st.caption(f"Local observation: {current['observed_at']}")

    overview, details = st.columns([1, 2])
    with overview:
        st.markdown('<div class="weather-panel">', unsafe_allow_html=True)
        st.markdown(f"## {weather_icon(current['condition_code'])} {current['description'].capitalize()}")
        st.markdown(f'<div class="big-temp">{temp:.1f}{suffix}</div>', unsafe_allow_html=True)
        st.markdown(f'<p class="muted">Feels like {feels:.1f}{suffix}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with details:
        m1, m2, m3 = st.columns(3)
        m1.metric("💧 Humidity", f"{current['humidity']}%")
        m2.metric("💨 Wind", f"{wind:.1f} {wind_unit}")
        m3.metric("🌡️ Pressure", f"{current['pressure']} hPa")
        m4, m5, m6 = st.columns(3)
        m4.metric("☁️ Cloud cover", f"{current.get('cloudiness', '—')}%")
        visibility = current.get("visibility_km")
        m5.metric("👁️ Visibility", f"{visibility:.1f} km" if visibility is not None else "—")
        m6.metric("🌅 Sunrise", current.get("sunrise", "—"))

    st.divider()
    st.subheader("Your 5-day outlook")
    if forecast:
        chart_data = {
            "Daily low": [
                round(day["min_temp"] if unit == "°C" else day["min_temp"] * 9 / 5 + 32, 1)
                for day in forecast
            ],
            "Daily high": [
                round(day["max_temp"] if unit == "°C" else day["max_temp"] * 9 / 5 + 32, 1)
                for day in forecast
            ],
        }
        chart_labels = [day["day"] for day in forecast]
        st.line_chart(chart_data, x_label="Forecast day", y_label=f"Temperature ({unit})")
        cards = st.columns(len(forecast))
        for col, day in zip(cards, forecast):
            with col:
                low = day["min_temp"] if unit == "°C" else day["min_temp"] * 9 / 5 + 32
                high = day["max_temp"] if unit == "°C" else day["max_temp"] * 9 / 5 + 32
                st.markdown('<div class="weather-panel">', unsafe_allow_html=True)
                st.markdown(f"**{day['day']}**")
                st.markdown(f"## {weather_icon(day['condition_code'])}")
                st.caption(day["description"].capitalize())
                st.markdown(f"**{high:.0f}{unit} / {low:.0f}{unit}**")
                st.caption(f"🌧️ Rain chance: {day['rain_probability']}%")
                st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("No forecast data was returned for this location.")

    st.divider()
    st.subheader("A little weather guidance")
    code = current["condition_code"]
    if 200 <= code < 600:
        st.info("Rain or storms may be around. Consider carrying an umbrella and checking local alerts.")
    elif current["temperature"] >= 32:
        st.info("It is warm outside. Stay hydrated, seek shade during peak afternoon hours, and limit strenuous outdoor activity.")
    elif current["temperature"] <= 10:
        st.info("It is chilly. A warm layer may make your time outdoors more comfortable.")
    else:
        st.success("Conditions look fairly comfortable. Enjoy your day, and keep an eye on the forecast as it changes.")

    st.caption("Forecasts are estimates and can change. Always follow official local weather warnings.")
else:
    st.info("Search for any city to see live conditions and a five-day forecast.")
    st.markdown("**Try a city:** Mangaluru · Bengaluru · Mumbai · Delhi · London")

st.divider()
st.caption("Made with Python, Streamlit and OpenWeatherMap · WeatherWise")
