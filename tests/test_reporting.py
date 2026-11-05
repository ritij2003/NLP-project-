
import pandas as pd
import pytest

from kpi_engine.reporting import (
    format_kpi_report,
    get_top_machines,
    get_bottom_machines,
    generate_kpi_summary
)


def create_sample_report():

    return pd.DataFrame([
        {
            "machine_key": "M001",
            "availability_pct": 90,
            "performance_pct": 100,
            "quality_pct": 95,
            "oee_pct": 85.5
        },
        {
            "machine_key": "M002",
            "availability_pct": 80,
            "performance_pct": 90,
            "quality_pct": 95,
            "oee_pct": 68.4
        },
        {
            "machine_key": "M003",
            "availability_pct": 95,
            "performance_pct": 100,
            "quality_pct": 98,
            "oee_pct": 93.1
        },
        {
            "machine_key": "M004",
            "availability_pct": 70,
            "performance_pct": 80,
            "quality_pct": 90,
            "oee_pct": 50.4
        }
    ])


def test_format_kpi_report():

    data = create_sample_report()

    result = format_kpi_report(data)

    assert result["oee_pct"].iloc[0] == 85.5
    assert len(result) == 4


def test_top_machines():

    data = create_sample_report()

    result = get_top_machines(data, top_n=2)

    assert list(result["machine_key"]) == ["M003", "M001"]


def test_bottom_machines():

    data = create_sample_report()

    result = get_bottom_machines(data, bottom_n=2)

    assert list(result["machine_key"]) == ["M004", "M002"]


def test_kpi_summary():

    data = create_sample_report()

    result = generate_kpi_summary(data)

    assert result["availability_pct"] == pytest.approx(83.75)
    assert result["quality_pct"] == pytest.approx(94.5)
    assert result["oee_pct"] == pytest.approx(74.35)


def test_empty_report_rejected():

    data = pd.DataFrame()

    with pytest.raises(ValueError):
        format_kpi_report(data)


def test_missing_kpi_column_rejected():

    data = create_sample_report().drop(
        columns=["oee_pct"]
    )

    with pytest.raises(ValueError):
        format_kpi_report(data)


def test_invalid_top_n():

    data = create_sample_report()

    with pytest.raises(ValueError):
        get_top_machines(data, top_n=0)


def test_missing_machine_column():

    data = create_sample_report()

    with pytest.raises(ValueError):
        get_top_machines(
            data,
            machine_column="unknown_machine"
        )
