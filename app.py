"""WeatherWise: a beginner-friendly Streamlit weather dashboard."""
import streamlit as st
from weather_service import (
    WeatherAPIError, get_current_weather, get_five_day_forecast,
    weather_icon, validate_city_name,
)

st.set_page_config(page_title="WeatherWise", page_icon="🌦️", layout="wide")

st.markdown("""
<style>
    .main {background: linear-gradient(180deg, #eef6ff 0%, #ffffff 42%);}
    .weather-card {padding: 1.2rem; border-radius: 16px; background: #f4f8ff;
                   border: 1px solid #dce8f7; min-height: 130px;}
    .metric-label {color: #52647a; font-size: .9rem;}
    .metric-value {font-size: 1.65rem; font-weight: 700; color: #152b45;}
</style>
""", unsafe_allow_html=True)

st.title("🌦️ WeatherWise")
st.caption("A clear view of today's weather and the five days ahead.")

with st.form("weather_search"):
    city_input = st.text_input("Enter a city", placeholder="e.g. Mangaluru, London, Tokyo")
    submitted = st.form_submit_button("Get weather", type="primary")

if submitted:
    try:
        city = validate_city_name(city_input)
        with st.spinner(f"Getting the latest weather for {city}..."):
            current = get_current_weather(city)
            forecast = get_five_day_forecast(
                current["coordinates"]["lat"], current["coordinates"]["lon"]
            )
        st.session_state["weather_result"] = {
            "current": current, "forecast": forecast
        }
    except ValueError as exc:
        st.session_state.pop("weather_result", None)
        st.error(str(exc))
    except WeatherAPIError as exc:
        st.session_state.pop("weather_result", None)
        st.error(str(exc))

result = st.session_state.get("weather_result")
if result:
    current = result["current"]
    forecast = result["forecast"]
    st.subheader(f'{current["city"]}, {current["country"]}')
    st.caption(f'Last updated: {current["observed_at"]} (local city time)')

    left, right = st.columns([1, 2])
    with left:
        st.markdown(f"## {weather_icon(current['condition_code'])} {current['temperature']:.1f}°C")
        st.write(current["description"].capitalize())
        st.write(f"Feels like **{current['feels_like']:.1f}°C**")
    with right:
        metric_cols = st.columns(3)
        metrics = [
            ("Humidity", f'{current["humidity"]}%'),
            ("Wind speed", f'{current["wind_speed"]:.1f} m/s'),
            ("Pressure", f'{current["pressure"]} hPa'),
        ]
        for col, (label, value) in zip(metric_cols, metrics):
            with col:
                st.markdown(
                    f'<div class="weather-card"><div class="metric-label">{label}</div>'
                    f'<div class="metric-value">{value}</div></div>',
                    unsafe_allow_html=True,
                )

    st.divider()
    st.subheader("5-day forecast")
    if not forecast:
        st.info("The API did not return forecast entries for the selected period.")
    else:
        cols = st.columns(len(forecast))
        for col, day in zip(cols, forecast):
            with col:
                st.markdown(f"### {day['day']}")
                st.markdown(f"## {weather_icon(day['condition_code'])}")
                st.write(day["description"].capitalize())
                st.write(f"**{day['min_temp']:.0f}° / {day['max_temp']:.0f}°C**")
                st.caption(f"Rain chance: {day['rain_probability']}%")
elif not submitted:
    st.info("Enter a city above and select **Get weather** to view live conditions.")
else:
    st.caption("Try another city to run a new search.")

st.divider()
st.caption("Weather data provided by OpenWeatherMap. Forecasts are estimates, not guarantees.")
