import pytest

from src import extract_weather


class FakeResponse:
    def __init__(self, hours, url="https://example.test/archive"):
        self._hours = hours
        self.url = url

    def raise_for_status(self):
        pass

    def json(self):
        return {"hourly": {"time": [f"t{i}" for i in range(self._hours)]}}


class FakeSession:
    def __init__(self, hours):
        self.hours = hours
        self.calls = []

    def get(self, url, params, timeout):
        self.calls.append((url, params, timeout))
        return FakeResponse(self.hours)


LOCATION = {"location_id": "newark", "latitude": "40.7357", "longitude": "-74.1724"}


def test_s3_key_is_partitioned_by_source_location_and_year():
    assert extract_weather.s3_key("newark", 2012) == (
        "raw/source=open_meteo/location=newark/year=2012/weather_newark_2012.json"
    )


def test_locations_file_is_well_formed():
    locations = extract_weather.load_locations()
    ids = [loc["location_id"] for loc in locations]
    assert len(ids) == len(set(ids)) >= 1
    for loc in locations:
        assert 37 < float(loc["latitude"]) < 42
        assert -79 < float(loc["longitude"]) < -74


def test_fetch_year_requests_the_full_calendar_year():
    session = FakeSession(hours=366 * 24)
    extract_weather.fetch_year(session, LOCATION, 2012)
    _, params, _ = session.calls[0]
    assert params["start_date"] == "2012-01-01" and params["end_date"] == "2012-12-31"
    assert params["latitude"] == "40.7357"


def test_fetch_year_accepts_8784_hours_in_a_leap_year():
    payload = extract_weather.fetch_year(FakeSession(366 * 24), LOCATION, 2012)
    assert payload["_meta"]["hours"] == 8784
    assert payload["_meta"]["location_id"] == "newark" and payload["_meta"]["year"] == 2012


def test_fetch_year_accepts_8760_hours_in_a_normal_year():
    assert (
        extract_weather.fetch_year(FakeSession(365 * 24), LOCATION, 2013)["_meta"]["hours"] == 8760
    )


def test_fetch_year_rejects_a_leap_year_with_normal_year_hours():
    with pytest.raises(ValueError, match="expected 8784 hours, got 8760"):
        extract_weather.fetch_year(FakeSession(365 * 24), LOCATION, 2012)


def test_fetch_year_rejects_a_truncated_response():
    with pytest.raises(ValueError, match="expected 8760 hours"):
        extract_weather.fetch_year(FakeSession(100), LOCATION, 2013)


def test_session_retries_transient_errors_with_backoff():
    retry = (
        extract_weather.build_session()
        .get_adapter("https://archive-api.open-meteo.com")
        .max_retries
    )
    assert retry.total == 5
    assert {429, 500, 502, 503, 504} <= set(retry.status_forcelist)
    assert retry.backoff_factor == 2
