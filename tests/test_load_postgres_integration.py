"""Integration tests against a real PostgreSQL.

Run only when RUN_INTEGRATION=1 (the CI workflow sets it). Each test run creates its own
throw-away database and drops it at the end, so the real energy_weather warehouse is
never touched, even when a developer .env points POSTGRES_* at it.
"""

import os
import uuid

import pandas as pd
import psycopg
import pytest

from src import build_calendar, config, load_postgres

pytestmark = pytest.mark.integration

if os.environ.get("RUN_INTEGRATION") != "1":
    pytest.skip(
        "set RUN_INTEGRATION=1 to run PostgreSQL integration tests", allow_module_level=True
    )


def connect_to(dbname, **kwargs):
    return psycopg.connect(
        host=config.POSTGRES_HOST,
        port=config.POSTGRES_PORT,
        user=config.POSTGRES_USER,
        password=config.POSTGRES_PASSWORD,
        dbname=dbname,
        **kwargs,
    )


@pytest.fixture
def conn():
    name = f"ewp_test_{uuid.uuid4().hex[:8]}"
    with connect_to("postgres", autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{name}"')
    connection = connect_to(name)
    try:
        yield connection
    finally:
        connection.close()
        with connect_to("postgres", autocommit=True) as admin:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


@pytest.fixture(scope="module")
def frames():
    dim = build_calendar.build_dim_datetime().iloc[:48].reset_index(drop=True)
    ts = dim["ts_utc"]
    return {
        "dim_datetime": dim,
        "dim_location": pd.DataFrame(
            {
                "location_id": ["philadelphia"],
                "name": ["Philadelphia PA"],
                "requested_lat": [39.9526],
                "requested_lon": [-75.1652],
                "grid_lat": [39.96],
                "grid_lon": [-75.14],
            }
        ),
        "fact_load_hourly": pd.DataFrame(
            {
                "region": "PJME",
                "ts_utc": ts,
                "pjm_mw": [30000.0 + i for i in range(48)],
                "local_label": dim["local_ts"],
                "row_id": range(48),
                "dst_ambiguous": False,
                "baseline_mw": 30000.0,
                "ratio_to_baseline": 1.0,
                "dq_low_deviation": False,
            }
        ),
        "fact_weather_hourly": pd.DataFrame(
            {
                "location_id": "philadelphia",
                "ts_utc": ts,
                "temperature_c": [5.0 + i / 10 for i in range(48)],
                "humidity_pct": 60.0,
                "wind_kmh": 12.0,
                "precip_mm": 0.0,
                "raw_key": (
                    "raw/source=open_meteo/location=philadelphia/year=2002/"
                    "weather_philadelphia_2002.json"
                ),
            }
        ),
    }


def count(conn, table):
    return conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def test_first_load_fills_every_table_and_reconciles(conn, frames):
    assert load_postgres.load_all(conn, frames) is True
    for table, name, _ in load_postgres.TABLES:
        assert count(conn, table) == len(frames[name])
    audit = conn.execute("SELECT table_name, matched FROM dw.load_audit").fetchall()
    assert len(audit) == 4 and all(matched for _, matched in audit)


def test_loading_twice_does_not_duplicate_rows(conn, frames):
    load_postgres.load_all(conn, frames)
    assert load_postgres.load_all(conn, frames) is True
    for table, name, _ in load_postgres.TABLES:
        assert count(conn, table) == len(frames[name])
    # the audit log is append-only: one entry per table per run
    assert count(conn, "dw.load_audit") == 8


def test_reload_updates_changed_values_in_place(conn, frames):
    load_postgres.load_all(conn, frames)
    changed = {**frames, "fact_load_hourly": frames["fact_load_hourly"].copy()}
    changed["fact_load_hourly"].loc[0, "pjm_mw"] = 99999.0
    load_postgres.load_all(conn, changed)
    assert count(conn, "dw.fact_load_hourly") == 48
    first = conn.execute(
        "SELECT pjm_mw FROM dw.fact_load_hourly ORDER BY ts_utc LIMIT 1"
    ).fetchone()[0]
    assert first == 99999.0


def test_audit_detects_a_row_count_mismatch(conn, frames):
    load_postgres.load_all(conn, frames)
    assert load_postgres.audit(conn, "dw.fact_load_hourly", rows_source=999) is False
    conn.rollback()


def test_holiday_name_is_stored_as_null_when_absent(conn, frames):
    load_postgres.load_all(conn, frames)
    # 1 Jan 2002 is a holiday; the second local day (2 Jan) is not
    row = conn.execute(
        "SELECT holiday_name, is_holiday FROM dw.dim_datetime "
        "WHERE local_date = '2002-01-02' LIMIT 1"
    ).fetchone()
    assert row == (None, False)


def test_foreign_key_rejects_load_without_a_calendar_row(conn, frames):
    load_postgres.load_all(conn, frames)
    orphan = frames["fact_load_hourly"].iloc[:1].copy()
    orphan["ts_utc"] = pd.Timestamp("1999-01-01", tz="UTC")
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        load_postgres.upsert(conn, "dw.fact_load_hourly", orphan, ["region", "ts_utc"])
    conn.rollback()
