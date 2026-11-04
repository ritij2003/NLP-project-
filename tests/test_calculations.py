
import pytest

from kpi_engine.calculations import (
    calculate_availability,
    calculate_quality,
    calculate_performance,
    calculate_oee,
    calculate_all_kpis
)


def test_availability():
    result = calculate_availability(450, 500)
    assert result == pytest.approx(90.0)


def test_quality():
    result = calculate_quality(900, 100)
    assert result == pytest.approx(90.0)


def test_performance():
    result = calculate_performance(
        0.45, 1000, 450
    )
    assert result == pytest.approx(100.0)


def test_oee():
    result = calculate_oee(90, 100, 90)
    assert result == pytest.approx(81.0)


def test_zero_runtime():
    result = calculate_performance(0.45, 1000, 0)
    assert result is None


def test_zero_available_time():
    result = calculate_availability(100, 0)
    assert result is None


def test_no_rated_production():
    result = calculate_quality(0, 0)
    assert result is None


def test_missing_oee_component():
    result = calculate_oee(90, None, 95)
    assert result is None


def test_all_kpis_together():

    data = {
        "runtime_minutes": 450,
        "total_available_minutes": 500,
        "good_production": 900,
        "scrap": 100,
        "ideal_cycle_time_minutes": 0.45,
        "total_quantity": 1000
    }

    result = calculate_all_kpis(data)

    assert result["availability_pct"] == pytest.approx(90)
    assert result["quality_pct"] == pytest.approx(90)
    assert result["performance_pct"] == pytest.approx(100)
    assert result["oee_pct"] == pytest.approx(81)


def test_negative_runtime_rejected():
    with pytest.raises(ValueError):
        calculate_availability(-10, 100)
