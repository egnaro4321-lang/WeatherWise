"""Weather service layer for the WeatherWise Streamlit application."""
from collections import defaultdict
from datetime import datetime, timezone
import os
from typing import Any

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.openweathermap.org/data/2.5"
REQUEST_TIMEOUT = 10


class WeatherAPIError(Exception):
    """Raised when the weather service cannot provide usable data."""


def validate_city_name(city: str) -> str:
    """Return a cleaned city name, or raise ValueError for invalid input."""
    if not isinstance(city, str) or not city.strip():
        raise ValueError("Please enter a city name.")
    cleaned = city.strip()
    if len(cleaned) > 100:
        raise ValueError("City name must be 100 characters or fewer.")
    if not any(character.isalpha() for character in cleaned):
        raise ValueError("Enter a valid city name containing letters.")
    if not all(character.isalpha() or character in " -'.,()" for character in cleaned):
        raise ValueError("City name contains unsupported characters.")
    return cleaned


def _api_key() -> str:
    """Read the key from environment variables or Streamlit secrets."""
    key = os.getenv("OPENWEATHER_API_KEY")
    if not key:
        try:
            key = st.secrets.get("OPENWEATHER_API_KEY")
        except Exception:
            key = None
    if not key:
        raise WeatherAPIError(
            "API key not found. Add OPENWEATHER_API_KEY to your .env file "
            "or Streamlit app secrets."
        )
    return str(key)


def _request(endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
    """Make an HTTP request and translate common failures into clear messages."""
    request_params = {**params, "appid": _api_key()}
    try:
        response = requests.get(
            f"{BASE_URL}/{endpoint}", params=request_params, timeout=REQUEST_TIMEOUT
        )
        if response.status_code == 404:
            raise WeatherAPIError("City not found. Check the spelling and try again.")
        if response.status_code == 401:
            raise WeatherAPIError("The weather API rejected the key. Check your API key.")
        if response.status_code == 429:
            raise WeatherAPIError("The weather API rate limit was reached. Try again later.")
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            raise WeatherAPIError("The weather service returned an unexpected response.")
        return payload
    except WeatherAPIError:
        raise
    except requests.Timeout as exc:
        raise WeatherAPIError("The weather service timed out. Please try again.") from exc
    except requests.ConnectionError as exc:
        raise WeatherAPIError("Could not connect to the weather service. Check your internet.") from exc
    except requests.HTTPError as exc:
        raise WeatherAPIError("The weather service returned an unexpected error.") from exc
    except requests.RequestException as exc:
        raise WeatherAPIError("A network error occurred while retrieving weather data.") from exc
    except ValueError as exc:
        raise WeatherAPIError("The weather service returned invalid data.") from exc


def _local_time(timestamp: int, offset: int) -> str:
    """Format a Unix timestamp using the location's UTC offset."""
    return datetime.fromtimestamp(timestamp + offset, tz=timezone.utc).strftime("%I:%M %p")


def get_current_weather(city: str) -> dict[str, Any]:
    """Fetch current conditions and return normalized, display-ready values."""
    city = validate_city_name(city)
    data = _request("weather", {"q": city, "units": "metric"})
    try:
        offset = int(data.get("timezone", 0))
        sys_data = data["sys"]
        weather = data["weather"][0]
        visibility = data.get("visibility")
        return {
            "city": data["name"],
            "country": sys_data["country"],
            "temperature": float(data["main"]["temp"]),
            "feels_like": float(data["main"]["feels_like"]),
            "humidity": int(data["main"]["humidity"]),
            "pressure": int(data["main"]["pressure"]),
            "wind_speed": float(data["wind"]["speed"]),
            "wind_direction": data.get("wind", {}).get("deg"),
            "description": weather["description"],
            "condition_code": int(weather["id"]),
            "coordinates": data["coord"],
            "cloudiness": data.get("clouds", {}).get("all", 0),
            "visibility_km": round(float(visibility) / 1000, 1) if visibility is not None else None,
            "sunrise": _local_time(int(sys_data["sunrise"]), offset) if sys_data.get("sunrise") else None,
            "sunset": _local_time(int(sys_data["sunset"]), offset) if sys_data.get("sunset") else None,
            "observed_at": _local_time(int(data["dt"]), offset),
        }
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise WeatherAPIError("The current-weather response was incomplete.") from exc


def get_five_day_forecast(latitude: float, longitude: float) -> list[dict[str, Any]]:
    """Summarize three-hour forecast entries into local calendar days."""
    data = _request("forecast", {"lat": latitude, "lon": longitude, "units": "metric"})
    try:
        offset = int(data["city"]["timezone"])
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in data["list"]:
            local_dt = datetime.fromtimestamp(item["dt"] + offset, tz=timezone.utc)
            grouped[local_dt.strftime("%Y-%m-%d")].append(item)

        summaries = []
        for date_key, entries in list(grouped.items())[:5]:
            representative = min(
                entries,
                key=lambda item: abs(
                    datetime.fromtimestamp(item["dt"] + offset, tz=timezone.utc).hour - 12
                ),
            )
            local_date = datetime.strptime(date_key, "%Y-%m-%d")
            summaries.append({
                "day": local_date.strftime("%a, %d %b"),
                "min_temp": min(float(item["main"]["temp_min"]) for item in entries),
                "max_temp": max(float(item["main"]["temp_max"]) for item in entries),
                "description": representative["weather"][0]["description"],
                "condition_code": int(representative["weather"][0]["id"]),
                "rain_probability": round(max(float(item.get("pop", 0)) for item in entries) * 100),
            })
        return summaries
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise WeatherAPIError("The forecast response was incomplete.") from exc


def weather_icon(condition_code: int) -> str:
    """Map OpenWeatherMap condition-code ranges to simple weather icons."""
    if 200 <= condition_code < 300:
        return "⛈️"
    if 300 <= condition_code < 600:
        return "🌧️"
    if 600 <= condition_code < 700:
        return "❄️"
    if 700 <= condition_code < 800:
        return "🌫️"
    if condition_code == 800:
        return "☀️"
    if 801 <= condition_code <= 802:
        return "🌤️"
    if 803 <= condition_code <= 804:
        return "☁️"
    return "🌡️"
