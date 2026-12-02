import pandas as pd
import pytest

from src import transform_pjm


def raw(labels, values=None):
    df = pd.DataFrame(
        {"Datetime": pd.to_datetime(labels), "PJME_MW": values or [1000.0] * len(labels)}
    )
    df["row_id"] = range(len(df))
    return df


def utc(*stamps):
    return [pd.Timestamp(s, tz="UTC") for s in stamps]


# ---- timestamp conversion ----


def test_label_marks_end_of_hour():
    # label 01:00 EST means the hour 00:00-01:00 EST, which starts at 05:00 UTC
    out = transform_pjm.to_utc(raw(["2012-01-01 01:00"]))
    assert out["ts_utc"].tolist() == utc("2012-01-01 05:00")


def test_summer_label_uses_utc_minus_4():
    out = transform_pjm.to_utc(raw(["2012-07-01 01:00"]))
    assert out["ts_utc"].tolist() == utc("2012-07-01 04:00")


def test_fall_back_repeated_label_becomes_two_consecutive_utc_hours():
    labels = ["2012-11-04 01:00", "2012-11-04 02:00", "2012-11-04 02:00", "2012-11-04 03:00"]
    out = transform_pjm.to_utc(raw(labels))
    # the first 02:00 row is daylight time (EDT), the second is standard time (EST)
    assert out["ts_utc"].tolist() == utc(
        "2012-11-04 04:00", "2012-11-04 05:00", "2012-11-04 06:00", "2012-11-04 07:00"
    )
    assert out["ts_utc"].is_unique
    assert out["dst_ambiguous"].tolist() == [False, True, True, False]


def test_spring_forward_skips_the_missing_local_hour():
    out = transform_pjm.to_utc(raw(["2012-03-11 02:00", "2012-03-11 04:00"]))
    # no local hour is lost in UTC: the two readings are consecutive hours
    assert out["ts_utc"].tolist() == utc("2012-03-11 06:00", "2012-03-11 07:00")


def test_label_inside_the_nonexistent_hour_is_rejected():
    # label 03:00 would be the hour 02:00-03:00, which does not exist on 11 Mar 2012
    with pytest.raises(ValueError):
        transform_pjm.to_utc(raw(["2012-03-11 03:00"]))


def test_output_keeps_original_label_and_load():
    out = transform_pjm.to_utc(raw(["2012-01-01 01:00"], [31000.0]))
    assert out.loc[0, "pjm_mw"] == 31000.0
    assert out.loc[0, "local_label"] == pd.Timestamp("2012-01-01 01:00")


# ---- hard checks ----


def clean_frame():
    return pd.DataFrame(
        {
            "ts_utc": pd.date_range("2012-01-01", periods=5, freq="h", tz="UTC"),
            "pjm_mw": [100.0, 110.0, 120.0, 130.0, 140.0],
        }
    )


def test_run_checks_accepts_clean_data():
    transform_pjm.run_checks(clean_frame())


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda d: pd.concat([d, d.iloc[[0]]], ignore_index=True), "duplicated UTC instants"),
        (lambda d: d.assign(pjm_mw=[100.0, None, 120.0, 130.0, 140.0]), "null load values"),
        (lambda d: d.assign(pjm_mw=[100.0, 0.0, 120.0, 130.0, 140.0]), "non-positive load values"),
        (lambda d: d.assign(pjm_mw=[100.0, -5.0, 120.0, 130.0, 140.0]), "non-positive load values"),
        (lambda d: d.assign(ts_utc=[pd.NaT] + list(d["ts_utc"][1:])), "null timestamps"),
    ],
)
def test_run_checks_rejects_bad_data(mutate, message):
    with pytest.raises(ValueError, match=message):
        transform_pjm.run_checks(mutate(clean_frame()))


# ---- gaps ----


def test_find_gaps_reports_a_missing_hour():
    out = clean_frame().drop(index=2).reset_index(drop=True)
    full, missing = transform_pjm.find_gaps(out)
    assert len(full) == 5
    assert list(missing) == utc("2012-01-01 02:00")


def test_find_gaps_is_empty_for_a_complete_series():
    _, missing = transform_pjm.find_gaps(clean_frame())
    assert len(missing) == 0


# ---- deviation flag ----


def test_deviation_flags_only_the_abnormal_hour():
    # 10 weeks of a flat 1000 MW, with one hour at 500 MW in week 6
    ts = pd.date_range("2012-01-02", periods=24 * 7 * 10, freq="h", tz="UTC")
    out = pd.DataFrame({"ts_utc": ts, "pjm_mw": 1000.0})
    dip = 24 * 7 * 5 + 30
    out.loc[dip, "pjm_mw"] = 500.0

    scored = transform_pjm.add_deviation(out)

    flagged = scored[scored["dq_low_deviation"]]
    assert len(flagged) == 1
    assert flagged.iloc[0]["ts_utc"] == ts[dip]
    assert flagged.iloc[0]["ratio_to_baseline"] == pytest.approx(0.5)
    assert scored.loc[~scored["dq_low_deviation"], "ratio_to_baseline"].eq(1.0).all()


def test_deviation_does_not_flag_a_dip_above_the_threshold():
    ts = pd.date_range("2012-01-02", periods=24 * 7 * 10, freq="h", tz="UTC")
    out = pd.DataFrame({"ts_utc": ts, "pjm_mw": 1000.0})
    out.loc[24 * 7 * 5 + 30, "pjm_mw"] = 800.0  # ratio 0.8 > 0.75
    assert not transform_pjm.add_deviation(out)["dq_low_deviation"].any()
