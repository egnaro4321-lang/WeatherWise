# WeatherWise 🌦️

WeatherWise is a beginner-friendly Python weather dashboard. Enter a city to see live weather conditions and a five-day forecast.

## Features

- Search by city name.
- Current temperature and feels-like temperature in Celsius.
- Humidity, wind speed and atmospheric pressure.
- Weather condition descriptions and matching icons.
- Five-day forecast with daily temperature range and precipitation probability.
- Loading indicator, input validation and readable API/network errors.
- API credentials loaded from environment variables.
- Automated tests for input validation and common service failures.

## Project structure

```text
WeatherWise/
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

## Prerequisites

- Python 3.10 or newer.
- Internet connection.
- A free OpenWeatherMap account and API key.
- Git (optional, for version control).

## Installation

1. Clone this repository.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment:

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

4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## API setup

1. Create an account at [OpenWeatherMap](https://openweathermap.org/).
2. Generate an API key from your account.
3. Copy `.env.example` to a new file named `.env`.
4. Replace the placeholder with your key:

   ```env
   OPENWEATHER_API_KEY=your_real_api_key_here
   ```

5. Save `.env` in the project root.

**Security:** Never commit `.env`, paste your API key into source code, or share it in screenshots. `.gitignore` excludes the secret file. If a key is accidentally published, revoke it and generate a replacement.

New OpenWeatherMap keys may take some time to activate. Check your account/API status if requests return an authentication error.

## Run the application

From the project directory, with the virtual environment active:

```bash
streamlit run app.py
```

Streamlit prints a local URL (usually `http://localhost:8501`). Open it in your browser, enter a city, and click **Get weather**.

## Run tests

```bash
pytest -v
```

Tests mock HTTP responses, so they do not need a real API key or internet connection.

## Screenshots

Create a `screenshots/` folder and save a screenshot of the running dashboard as `screenshots/weatherwise-dashboard.png`. Then embed it here:

```markdown
![WeatherWise dashboard](screenshots/weatherwise-dashboard.png)
```

A real screenshot is intentionally not fabricated or included: capture it after running the application with a working API key.

## Important code sections

### `app.py` — user interface

- `st.set_page_config()` sets the browser title, icon and layout.
- `st.form()` groups the city field and submit button.
- `st.spinner()` displays a loading state while requests are running.
- `st.session_state` keeps the latest successful search visible across Streamlit reruns.
- `st.columns()` lays out current conditions and forecast cards.
- `try/except` displays understandable validation and API errors instead of a traceback.

### `weather_service.py` — application logic

- `validate_city_name()` trims and checks user input before making a request.
- `_api_key()` reads the secret from the environment at runtime.
- `_request()` centralizes HTTP calls, timeouts and exception translation.
- `get_current_weather()` converts the raw API response into a small, consistent dictionary.
- `get_five_day_forecast()` groups the API's three-hour forecast entries by local date and summarizes each day.
- `weather_icon()` maps OpenWeatherMap condition codes to icons.

### `tests/` — automated checks

The tests use `pytest` and mocked HTTP calls. This makes error scenarios repeatable without depending on live network conditions.

## API endpoints and data units

WeatherWise uses OpenWeatherMap's Current Weather endpoint and 5 Day / 3 Hour Forecast endpoint. Requests use `units=metric`, so temperature is Celsius and wind speed is metres per second.

- [Current Weather API](https://openweathermap.org/current)
- [5 Day / 3 Hour Forecast API](https://openweathermap.org/forecast5)

## Limitations

- Forecast data is supplied in three-hour intervals and summarized into calendar days; it is not an hourly forecast display.
- Forecast availability and API quotas depend on the OpenWeatherMap plan and account.
- City-name matching may be ambiguous for cities with the same name. Add a region/country to the search where helpful.
- The app requires internet access and a valid, activated API key.
- Weather forecasts are estimates and can change.
- The five-day display shows up to five calendar dates returned by the API; the first date may be a partial day.

## Suggested improvements

- Add unit selection (°C / °F).
- Add saved cities and geolocation.
- Add weather alerts and air-quality data.
- Add deployment instructions for Streamlit Community Cloud.
- Add integration tests against a dedicated test API environment.
