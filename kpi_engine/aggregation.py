
import math
from typing import Sequence

import pandas as pd

from kpi_engine.calculations import (
    calculate_availability,
    calculate_quality,
    calculate_oee,
    safe_percentage
)


REQUIRED_COLUMNS = [
    "runtime_minutes",
    "total_available_minutes",
    "good_production",
    "scrap",
    "ideal_cycle_time_minutes",
    "total_quantity"
]


def validate_dataframe(data: pd.DataFrame, group_by: Sequence[str]):
    """Validate the normalized input before aggregation."""

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if data.empty:
        raise ValueError("Cannot aggregate an empty DataFrame.")

    if isinstance(group_by, str):
        raise TypeError("group_by must be a list of column names.")

    if len(set(group_by)) != len(group_by):
        raise ValueError("Duplicate grouping columns are not allowed.")

    missing = set(REQUIRED_COLUMNS + list(group_by)) - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    for column in REQUIRED_COLUMNS:
        try:
            data[column] = pd.to_numeric(
                data[column],
                errors="raise"
            )
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"Column {column} must contain numeric values."
            ) from error

        if data[column].isna().any():
            raise ValueError(
                f"Column {column} contains missing values."
            )

        if not data[column].map(math.isfinite).all():
            raise ValueError(
                f"Column {column} contains non-finite values."
            )

        if (data[column] < 0).any():
            raise ValueError(
                f"Column {column} cannot contain negative values."
            )


def aggregate_kpis(
    data: pd.DataFrame,
    group_by: Sequence[str]
) -> pd.DataFrame:
    """
    Aggregate manufacturing KPI inputs and calculate
    availability, performance, quality and OEE.

    The input must already be normalized to one consistent
    production/quality aggregation grain.

    Runtime and cycle time must both use minutes.
    """

    work = data.copy()

    validate_dataframe(work, group_by)

    # Calculate ideal production time for each input row.
    # This supports different ideal cycle times by article.
    work["ideal_output_minutes"] = (
        work["ideal_cycle_time_minutes"]
        * work["total_quantity"]
    )

    # Overall aggregation or grouped aggregation.
    if group_by:
        grouping_columns = list(group_by)
    else:
        work["_overall_group"] = "Overall"
        grouping_columns = ["_overall_group"]

    summary = (
        work.groupby(
            grouping_columns,
            dropna=False,
            as_index=False
        )
        .agg(
            runtime_minutes=("runtime_minutes", "sum"),
            total_available_minutes=(
                "total_available_minutes", "sum"
            ),
            good_production=("good_production", "sum"),
            scrap=("scrap", "sum"),
            total_quantity=("total_quantity", "sum"),
            ideal_output_minutes=(
                "ideal_output_minutes", "sum"
            )
        )
    )

    if not group_by:
        summary = summary.drop(columns="_overall_group")

    # Calculate KPIs using aggregated components.
    summary["total_rated_quantity"] = (
        summary["good_production"] + summary["scrap"]
    )

    summary["availability_pct"] = summary.apply(
        lambda row: calculate_availability(
            row["runtime_minutes"],
            row["total_available_minutes"]
        ),
        axis=1
    )

    summary["quality_pct"] = summary.apply(
        lambda row: calculate_quality(
            row["good_production"],
            row["scrap"]
        ),
        axis=1
    )

    summary["performance_pct"] = summary.apply(
        lambda row: safe_percentage(
            row["ideal_output_minutes"],
            row["runtime_minutes"]
        ),
        axis=1
    )

    summary["oee_pct"] = summary.apply(
        lambda row: calculate_oee(
            row["availability_pct"],
            row["performance_pct"],
            row["quality_pct"]
        ),
        axis=1
    )

    return summary
