"""Automated tests for WeatherWise service functions."""
import pytest
import requests
from unittest.mock import Mock

import weather_service as service


def test_valid_city_is_trimmed():
    assert service.validate_city_name("  Mangaluru  ") == "Mangaluru"


@pytest.mark.parametrize("value", ["", "   ", "12345", "London<script>"])
def test_invalid_city_is_rejected(value):
    with pytest.raises(ValueError):
        service.validate_city_name(value)


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    with pytest.raises(service.WeatherAPIError, match="API key not found"):
        service._api_key()


def test_city_not_found(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-key")
    response = Mock(status_code=404)
    monkeypatch.setattr(service.requests, "get", Mock(return_value=response))
    with pytest.raises(service.WeatherAPIError, match="City not found"):
        service._request("weather", {"q": "NotARealCity"})


def test_connection_failure(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-key")
    monkeypatch.setattr(
        service.requests, "get",
        Mock(side_effect=requests.ConnectionError("offline"))
    )
    with pytest.raises(service.WeatherAPIError, match="Could not connect"):
        service._request("weather", {"q": "Paris"})


def test_timeout(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-key")
    monkeypatch.setattr(
        service.requests, "get", Mock(side_effect=requests.Timeout("slow"))
    )
    with pytest.raises(service.WeatherAPIError, match="timed out"):
        service._request("weather", {"q": "Paris"})


def test_weather_icon_mapping():
    assert service.weather_icon(200) == "⛈️"
    assert service.weather_icon(800) == "☀️"
    assert service.weather_icon(803) == "☁️"


def test_api_unavailable(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-key")
    response = Mock(status_code=500)
    response.raise_for_status.side_effect = requests.HTTPError("server error")
    monkeypatch.setattr(service.requests, "get", Mock(return_value=response))
    with pytest.raises(service.WeatherAPIError, match="unexpected error"):
        service._request("weather", {"q": "Paris"})
