# WeatherWise — Testing

## Run the automated suite

```bash
python -m pip install -r requirements.txt
pytest -v
```

The suite mocks HTTP responses, so a live OpenWeatherMap API key and internet connection are not required.

## Coverage

- City input trimming and validation.
- Missing API credentials.
- Friendly handling for HTTP 401, 404, 429 and unexpected server errors.
- Connection failures and timeouts.
- Weather-condition icon mapping.
- Local-time formatting with a location UTC offset.

## Manual smoke test

1. Run `streamlit run app.py` with a valid API key.
2. Submit an empty city field and confirm the validation message.
3. Search for a known city and confirm current metrics and forecast render.
4. Switch between °C and °F and between km/h and m/s.
5. Search for a deliberately invalid city and confirm a readable error.
6. Try a recent-search button in the sidebar.
7. Confirm the dashboard remains usable on a narrow browser window.

## CI

GitHub Actions runs `pytest` on pushes and pull requests targeting `main`. See `.github/workflows/tests.yml`.
