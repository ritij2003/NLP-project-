
import pandas as pd
import pytest

from kpi_engine.aggregation import aggregate_kpis


def create_sample_data():

    return pd.DataFrame([
        {
            "machine_key": "M001",
            "shift_key": "A",
            "runtime_minutes": 90,
            "total_available_minutes": 100,
            "good_production": 90,
            "scrap": 10,
            "ideal_cycle_time_minutes": 0.9,
            "total_quantity": 100
        },
        {
            "machine_key": "M001",
            "shift_key": "B",
            "runtime_minutes": 90,
            "total_available_minutes": 100,
            "good_production": 90,
            "scrap": 10,
            "ideal_cycle_time_minutes": 0.9,
            "total_quantity": 100
        },
        {
            "machine_key": "M002",
            "shift_key": "A",
            "runtime_minutes": 100,
            "total_available_minutes": 100,
            "good_production": 50,
            "scrap": 0,
            "ideal_cycle_time_minutes": 0.5,
            "total_quantity": 100
        }
    ])


def test_machine_aggregation():

    data = create_sample_data()

    result = aggregate_kpis(
        data,
        group_by=["machine_key"]
    )

    m001 = result[
        result["machine_key"] == "M001"
    ].iloc[0]

    assert m001["runtime_minutes"] == 180
    assert m001["availability_pct"] == pytest.approx(90)
    assert m001["quality_pct"] == pytest.approx(90)
    assert m001["performance_pct"] == pytest.approx(100)
    assert m001["oee_pct"] == pytest.approx(81)


def test_shift_aggregation():

    data = create_sample_data()

    result = aggregate_kpis(
        data,
        group_by=["shift_key"]
    )

    assert len(result) == 2


def test_overall_aggregation():

    data = create_sample_data()

    result = aggregate_kpis(
        data,
        group_by=[]
    )

    assert len(result) == 1

    overall = result.iloc[0]

    assert overall["runtime_minutes"] == 280
    assert overall["good_production"] == 230
    assert overall["scrap"] == 20


def test_empty_dataframe_rejected():

    data = create_sample_data().iloc[0:0]

    with pytest.raises(ValueError):
        aggregate_kpis(data, ["machine_key"])


def test_missing_column_rejected():

    data = create_sample_data().drop(
        columns=["runtime_minutes"]
    )

    with pytest.raises(ValueError):
        aggregate_kpis(data, ["machine_key"])
