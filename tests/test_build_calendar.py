from datetime import date

import pandas as pd
import pytest

from src import build_calendar


@pytest.fixture(scope="module")
def dim():
    return build_calendar.build_dim_datetime()


def at(dim, ts):
    return dim.loc[dim["ts_utc"] == pd.Timestamp(ts, tz="UTC")].iloc[0]


def test_covers_2002_to_2018_hourly_without_gaps(dim):
    # 17 years x 365 days + 4 leap days = 6209 days
    assert len(dim) == 6209 * 24
    assert dim["ts_utc"].is_unique
    assert (dim["ts_utc"].diff().dropna() == pd.Timedelta(hours=1)).all()


def test_dst_flag_follows_new_york_summer_time(dim):
    assert at(dim, "2012-07-01 12:00")["is_dst"]
    assert not at(dim, "2012-01-15 12:00")["is_dst"]


def test_local_time_is_new_york_time(dim):
    # 12:00 UTC is 08:00 in New York in July (UTC-4) and 07:00 in January (UTC-5)
    assert at(dim, "2012-07-01 12:00")["local_hour"] == 8
    assert at(dim, "2012-01-15 12:00")["local_hour"] == 7


def test_dst_transition_days_have_23_and_25_local_hours(dim):
    hours_per_day = dim.groupby("local_date").size()
    assert hours_per_day[date(2012, 3, 11)] == 23  # spring forward
    assert hours_per_day[date(2012, 11, 4)] == 25  # fall back
    assert hours_per_day[date(2012, 6, 1)] == 24


def test_weekday_numbering_starts_on_monday(dim):
    saturday = at(dim, "2012-07-07 16:00")
    monday = at(dim, "2012-07-09 16:00")
    assert saturday["local_weekday"] == 5 and saturday["is_weekend"]
    assert monday["local_weekday"] == 0 and not monday["is_weekend"]


def test_holiday_is_assigned_by_local_date_not_utc_date(dim):
    # 02:00 UTC on July 5 is still 22:00 on July 4 in New York
    late_evening = at(dim, "2012-07-05 02:00")
    assert late_evening["is_holiday"]
    assert late_evening["holiday_name"] == "Independence Day"
    # 02:00 UTC on July 4 is 22:00 on July 3 in New York
    assert not at(dim, "2012-07-04 02:00")["is_holiday"]


def test_whole_local_day_is_flagged_for_a_holiday(dim):
    day = dim[dim["local_date"] == date(2012, 12, 25)]
    assert len(day) == 24
    assert day["is_holiday"].all()


def test_observed_holidays_are_included(dim):
    # New Year's Day 2011 fell on a Saturday; the federal holiday was observed on Friday 31 Dec 2010
    observed = dim[dim["local_date"] == date(2010, 12, 31)]
    assert observed["is_holiday"].all()


def test_ordinary_day_is_not_a_holiday(dim):
    assert not at(dim, "2012-07-10 16:00")["is_holiday"]
