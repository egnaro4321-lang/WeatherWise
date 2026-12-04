# WeatherWise 🌦️

A polished, beginner-friendly weather dashboard built with Python, Streamlit and the OpenWeatherMap API. Search for a city to view live weather conditions and a five-day outlook.

## Features

- Search for cities worldwide.
- Current temperature and feels-like temperature.
- Celsius / Fahrenheit display.
- Wind speed in km/h or m/s.
- Humidity, pressure, cloud cover and visibility.
- Local observation time, sunrise and sunset.
- Five-day forecast with daily high/low temperatures and precipitation probability.
- Temperature trend chart and simple weather guidance.
- Recent city searches during the current session.
- Friendly validation, API and network error messages.
- API keys read from environment variables or Streamlit secrets.

## Project structure

```text
WeatherWise/
├── .github/workflows/tests.yml
├── .streamlit/config.toml
├── app.py
├── weather_service.py
├── requirements.txt
├── README.md
├── TESTING.md
├── .env.example
├── .gitignore
└── tests/
    ├── __init__.py
    └── test_weather_service.py
```

## Run locally

Requires Python 3.10+ and an internet connection.

1. Clone the repository and open a terminal in its folder.
2. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create an OpenWeatherMap account and generate an API key: https://openweathermap.org/.
5. Copy `.env.example` to `.env` and replace the placeholder:

   ```env
   OPENWEATHER_API_KEY=your_real_api_key_here
   ```

6. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open https://share.streamlit.io/ and choose **Create app**.
3. Select this repository, the branch you want to deploy (usually `main` after merging), and `app.py` as the entrypoint.
4. In **Advanced settings → Secrets**, add:

   ```toml
   OPENWEATHER_API_KEY = "your_real_api_key_here"
   ```

5. Deploy the app. Streamlit will provide a shareable `.streamlit.app` URL.

Never commit your real API key, `.env`, or `.streamlit/secrets.toml`. Streamlit Community Cloud supports secrets configured through the app settings.

## Tests

Run:

```bash
pytest -v
```

The tests mock network calls and do not need a real API key. GitHub Actions runs the test suite when changes are pushed or a pull request is opened.

## Data and units

WeatherWise uses OpenWeatherMap's Current Weather and 5 Day / 3 Hour Forecast endpoints. The API is requested in metric units. The UI converts temperature and wind speed for display when requested.

- Current weather: https://openweathermap.org/current
- Five-day forecast: https://openweathermap.org/forecast5

## Notes and limitations

- Forecast entries are supplied every three hours and summarized into local calendar dates; this is not an hourly forecast.
- The first and last forecast days may be partial days.
- City names can be ambiguous; add a region or country to narrow the search.
- API key activation, quotas and endpoint availability depend on the OpenWeatherMap account.
- Weather forecasts are estimates, not guarantees. Follow official local warnings for safety-critical decisions.

## Security

If an API key is accidentally published, revoke it in your OpenWeatherMap account and create a replacement. Do not paste keys into issues, source code, screenshots or public messages.
