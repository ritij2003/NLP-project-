
from math import isfinite
from typing import Optional


def validate_number(value, field_name: str) -> Optional[float]:
    """
    Validate numeric KPI input.
    Returns None for missing values.
    Rejects negative and non-finite values.
    """

    if value is None:
        return None

    if isinstance(value, bool):
        raise TypeError(f"{field_name} must be numeric.")

    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise TypeError(
            f"{field_name} must be numeric."
        ) from error

    if not isfinite(number):
        raise ValueError(
            f"{field_name} must be a finite number."
        )

    if number < 0:
        raise ValueError(
            f"{field_name} cannot be negative."
        )

    return number


def safe_percentage(numerator, denominator):
    """
    Calculate a percentage safely.
    Returns None when the denominator is zero or missing.
    """

    numerator = validate_number(numerator, "Numerator")
    denominator = validate_number(denominator, "Denominator")

    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    return (numerator / denominator) * 100


def calculate_availability(
    runtime_minutes: float,
    total_available_minutes: float
) -> Optional[float]:
    """
    Availability = Runtime / Total Available Time * 100
    """

    return safe_percentage(
        runtime_minutes,
        total_available_minutes
    )


def calculate_quality(
    good_production: int,
    scrap: int
) -> Optional[float]:
    """
    Quality = Good Production / (Good Production + Scrap) * 100
    """

    total_rated_quantity = good_production + scrap

    return safe_percentage(
        good_production,
        total_rated_quantity
    )


def calculate_performance(
    ideal_cycle_time_minutes: float,
    total_quantity: int,
    runtime_minutes: float
) -> Optional[float]:
    """
    Performance =
    Ideal Cycle Time * Total Quantity / Runtime * 100

    All time values must be in minutes.
    """

    ideal_cycle_time_minutes = validate_number(
        ideal_cycle_time_minutes,
        "Ideal cycle time"
    )

    total_quantity = validate_number(
        total_quantity,
        "Total quantity"
    )

    runtime_minutes = validate_number(
        runtime_minutes,
        "Runtime"
    )

    if any(
        value is None
        for value in (
            ideal_cycle_time_minutes,
            total_quantity,
            runtime_minutes
        )
    ):
        return None

    if runtime_minutes == 0:
        return None

    return (
        ideal_cycle_time_minutes
        * total_quantity
        / runtime_minutes
    ) * 100


def calculate_oee(
    availability: Optional[float],
    performance: Optional[float],
    quality: Optional[float]
) -> Optional[float]:
    """
    OEE = Availability * Performance * Quality

    Inputs are percentages.
    """

    values = (availability, performance, quality)

    if any(value is None for value in values):
        return None

    availability = validate_number(
        availability, "Availability"
    )
    performance = validate_number(
        performance, "Performance"
    )
    quality = validate_number(
        quality, "Quality"
    )

    return (
        availability
        * performance
        * quality
    ) / 10000


def calculate_all_kpis(data: dict) -> dict:
    """
    Calculate all four manufacturing KPIs
    from one aggregated input dictionary.
    """

    availability = calculate_availability(
        data["runtime_minutes"],
        data["total_available_minutes"]
    )

    quality = calculate_quality(
        data["good_production"],
        data["scrap"]
    )

    performance = calculate_performance(
        data["ideal_cycle_time_minutes"],
        data["total_quantity"],
        data["runtime_minutes"]
    )

    oee = calculate_oee(
        availability,
        performance,
        quality
    )

    return {
        "availability_pct": availability,
        "performance_pct": performance,
        "quality_pct": quality,
        "oee_pct": oee
    }
