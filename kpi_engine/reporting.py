
import pandas as pd


KPI_COLUMNS = [
    "availability_pct",
    "performance_pct",
    "quality_pct",
    "oee_pct"
]


def validate_kpi_report(data: pd.DataFrame):

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if data.empty:
        raise ValueError("KPI report contains no records.")

    missing = set(KPI_COLUMNS) - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing KPI columns: {sorted(missing)}"
        )


def format_kpi_report(data: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare KPI results for dashboard display.
    """

    validate_kpi_report(data)

    report = data.copy()

    for column in KPI_COLUMNS:
        report[column] = pd.to_numeric(
            report[column],
            errors="coerce"
        ).round(2)

    return report


def get_top_machines(
    data: pd.DataFrame,
    machine_column: str = "machine_key",
    top_n: int = 5
) -> pd.DataFrame:
    """
    Return the top machines ranked by OEE.
    """

    validate_kpi_report(data)

    if machine_column not in data.columns:
        raise ValueError(
            f"Missing machine column: {machine_column}"
        )

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    return (
        data.dropna(subset=["oee_pct"])
        .sort_values("oee_pct", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )


def get_bottom_machines(
    data: pd.DataFrame,
    machine_column: str = "machine_key",
    bottom_n: int = 5
) -> pd.DataFrame:
    """
    Return the bottom machines ranked by OEE.
    """

    validate_kpi_report(data)

    if machine_column not in data.columns:
        raise ValueError(
            f"Missing machine column: {machine_column}"
        )

    if bottom_n < 1:
        raise ValueError("bottom_n must be at least 1.")

    return (
        data.dropna(subset=["oee_pct"])
        .sort_values("oee_pct", ascending=True)
        .head(bottom_n)
        .reset_index(drop=True)
    )


def generate_kpi_summary(data: pd.DataFrame) -> dict:
    """
    Generate a basic summary of KPI results.
    """

    validate_kpi_report(data)

    summary = {}

    for column in KPI_COLUMNS:
        summary[column] = round(
            data[column].mean(), 2
        ) if data[column].notna().any() else None

    return summary
