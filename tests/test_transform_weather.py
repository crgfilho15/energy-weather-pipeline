import io
import json

import pandas as pd
import pytest

from src import transform_weather
from src.extract_weather import s3_key

LOCATION = {
    "location_id": "philadelphia",
    "name": "Philadelphia PA",
    "latitude": "39.9526",
    "longitude": "-75.1652",
}


class FakeS3:
    def __init__(self, objects):
        self.objects = objects

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(self.objects[Key])}


def api_payload(**overrides):
    response = {
        "timezone": "GMT",
        "utc_offset_seconds": 0,
        "latitude": 39.96,
        "longitude": -75.14,
        "hourly": {
            "time": ["2002-01-01T00:00", "2002-01-01T01:00"],
            "temperature_2m": [-3.1, -3.5],
            "relative_humidity_2m": [80, 82],
            "wind_speed_10m": [5.0, 6.1],
            "precipitation": [0.0, 0.2],
        },
    }
    response.update(overrides)
    return json.dumps({"_meta": {}, "response": response}).encode()


# ---- distance ----


def test_distance_is_zero_for_the_same_point():
    assert transform_weather.distance_km(39.95, -75.16, 39.95, -75.16) == 0


def test_one_degree_of_latitude_is_about_111_km():
    assert transform_weather.distance_km(0, 0, 1, 0) == pytest.approx(111.2, rel=0.01)


# ---- reading one raw file ----


def test_read_location_year_normalises_columns_and_types():
    key = s3_key("philadelphia", 2002)
    df = transform_weather.read_location_year(FakeS3({key: api_payload()}), LOCATION, 2002)

    assert list(df["ts_utc"]) == [
        pd.Timestamp("2002-01-01 00:00", tz="UTC"),
        pd.Timestamp("2002-01-01 01:00", tz="UTC"),
    ]
    assert df["temperature_c"].tolist() == [-3.1, -3.5]
    assert df["humidity_pct"].dtype == "float64"  # integers in the API are cast to float
    assert set(df["location_id"]) == {"philadelphia"}
    assert df["grid_lat"].iloc[0] == 39.96 and df["grid_lon"].iloc[0] == -75.14
    assert df["raw_key"].iloc[0] == key


def test_read_location_year_rejects_non_gmt_timestamps():
    key = s3_key("philadelphia", 2002)
    payload = api_payload(timezone="America/New_York", utc_offset_seconds=-18000)
    with pytest.raises(ValueError, match="expected GMT"):
        transform_weather.read_location_year(FakeS3({key: payload}), LOCATION, 2002)


# ---- hard checks over the full 2002-2018 hourly range ----


@pytest.fixture(scope="module")
def full_frame():
    ts = pd.date_range("2002-01-01", "2018-12-31 23:00", freq="h", tz="UTC")
    return pd.DataFrame(
        {
            "location_id": "philadelphia",
            "ts_utc": ts,
            "temperature_c": 10.0,
            "humidity_pct": 50.0,
            "wind_kmh": 10.0,
            "precip_mm": 0.0,
        }
    )


def test_run_checks_accepts_a_complete_clean_frame(full_frame):
    expected = transform_weather.run_checks(full_frame, [LOCATION])
    assert len(expected) == 6209 * 24


def test_run_checks_rejects_a_missing_hour(full_frame):
    with pytest.raises(ValueError, match="1 missing hours"):
        transform_weather.run_checks(full_frame.drop(index=100), [LOCATION])


def test_run_checks_rejects_a_missing_location(full_frame):
    other = {**LOCATION, "location_id": "newark"}
    with pytest.raises(ValueError, match="row count does not reconcile"):
        transform_weather.run_checks(full_frame, [LOCATION, other])


def test_run_checks_rejects_duplicated_hours(full_frame):
    dup = pd.concat([full_frame, full_frame.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="duplicated"):
        transform_weather.run_checks(dup, [LOCATION])


@pytest.mark.parametrize(
    "column, value",
    [
        ("temperature_c", 99.0),
        ("temperature_c", -99.0),
        ("humidity_pct", 101.0),
        ("wind_kmh", -1.0),
        ("precip_mm", 600.0),
    ],
)
def test_run_checks_rejects_physically_implausible_values(full_frame, column, value):
    bad = full_frame.copy()
    bad.loc[5, column] = value
    with pytest.raises(ValueError, match=f"{column} outside"):
        transform_weather.run_checks(bad, [LOCATION])


def test_run_checks_rejects_null_temperature(full_frame):
    bad = full_frame.copy()
    bad.loc[5, "temperature_c"] = None
    with pytest.raises(ValueError, match="null temperatures"):
        transform_weather.run_checks(bad, [LOCATION])


def test_run_checks_allows_missing_optional_variables(full_frame):
    ok = full_frame.copy()
    ok.loc[5, "humidity_pct"] = None  # only temperature is mandatory
    transform_weather.run_checks(ok, [LOCATION])
