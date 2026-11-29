# WeatherWise — Testing documentation

## Test execution

Install dependencies, activate the virtual environment, then run:

```bash
pytest -v
```

The automated suite mocks network responses and does not require a live API key.

## Test cases

| ID | Scenario | Input / setup | Expected result |
|---|---|---|---|
| TC-01 | Valid city | `Mangaluru` | Input is accepted and trimmed |
| TC-02 | Invalid city | `NotARealCity`; API responds 404 | Friendly city-not-found error |
| TC-03 | Empty input | Empty or whitespace-only string | Validation message; no API request |
| TC-04 | API unavailable | API responds with HTTP 500 | Generic service error |
| TC-05 | Connection failure | Requests raises `ConnectionError` | Friendly internet/connectivity message |
| TC-06 | Request timeout | Requests raises `Timeout` | Friendly timeout message |
| TC-07 | Missing API key | `OPENWEATHER_API_KEY` is unset | Configuration error |
| TC-08 | Invalid API key | API responds with HTTP 401 | API-key error |
| TC-09 | Rate limit | API responds with HTTP 429 | Rate-limit message |
| TC-10 | Weather icon | Condition code 800 | Sunny icon is returned |

## Manual acceptance test

1. Start the application using `streamlit run app.py`.
2. Submit an empty city field. Confirm the validation message appears.
3. Search a known city, such as `London`. Confirm current metrics and forecast render.
4. Search a deliberately nonexistent city. Confirm a readable error appears.
5. Temporarily disable internet access and submit a city. Confirm a connection error appears.
6. Restore internet access and verify the application works again.

## Notes

- Automated tests cover validation, missing credentials, 404, connection failure, timeout and icon mapping.
- HTTP 500, 401 and 429 are documented manual/API response cases; the request handler maps them to user-facing errors.
- The manual test should be performed with a real, activated API key.
