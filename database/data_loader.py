
import pandas as pd

from datetime import date, datetime
from sqlalchemy import text

from database.connection import get_engine


# Whitelisted table names
# These are the tables used by our existing KPI procedure.

PRODUCTION_TABLES = (
    "Fact_IM_Production",
    "Fact_IM_Production_Archive"
)

QUALITY_TABLES = (
    "Fact_IM_QualityData",
    "Fact_IM_QualityData_Archive"
)


PRODUCTION_COLUMNS = [
    "Business_Unit_Sur_Key",
    "Article_sur_key",
    "Machine_Sur_Key",
    "Category",
    "Duration_In_Minutes",
    "Cycle_cnt",
    "Avg_cycle_time",
    "Target_cycle_time",
    "Shift_Sur_key",
    "Tool_Sur_Key",
    "Date_Dim_Key",
    "Runtime_Duration_In_Minutes",
    "Downtime_Reason_Sur_Key",
    "Mes_Order_No"
]


QUALITY_COLUMNS = [
    "Business_Unit_Sur_Key",
    "Division_Code",
    "Article_sur_key",
    "Machine_Sur_Key",
    "Quality",
    "Shift_sur_Key",
    "Date_Dim_Key",
    "Tool_Sur_Key",
    "Defect_Reason_Sur_Key",
    "Mes_Order_No"
]


def format_date_key(date_value) -> str:
    """
    Convert a Python date into SQL Server's YYYYMMDD format.
    """

    if isinstance(date_value, datetime):
        date_value = date_value.date()

    elif isinstance(date_value, str):
        try:
            date_value = datetime.strptime(
                date_value, "%Y-%m-%d"
            ).date()
        except ValueError as error:
            raise ValueError(
                "Date must be in YYYY-MM-DD format."
            ) from error

    if not isinstance(date_value, date):
        raise TypeError("Provide a valid date or date string.")

    return date_value.strftime("%Y%m%d")


def table_has_records(
    connection,
    table_name: str,
    date_key: str,
    business_unit: str
) -> bool:
    """
    Check whether a table contains records for
    the requested date and business unit.
    """

    allowed_tables = set(PRODUCTION_TABLES + QUALITY_TABLES)

    if table_name not in allowed_tables:
        raise ValueError("Table is not approved.")

    query = text(f"""
        SELECT TOP (1) 1
        FROM dbo.[{table_name}]
        WHERE CAST(Business_Unit_Sur_Key AS VARCHAR(30))
              LIKE :business_unit_pattern
          AND Date_Dim_Key = :date_key
    """)

    result = connection.execute(
        query,
        {
            "business_unit_pattern": f"%{business_unit}%",
            "date_key": date_key
        }
    )

    return result.first() is not None


def load_fact_data(
    current_table: str,
    archive_table: str,
    columns: list,
    date_value,
    business_unit: str = "449",
    machine_key=None
):
    """
    Load data from the current table if matching records
    exist; otherwise load from the archive table.

    Returns:
        DataFrame and selected source table name.
    """

    date_key = format_date_key(date_value)

    if not business_unit:
        raise ValueError("Business unit cannot be empty.")

    engine = get_engine()

    with engine.connect() as connection:

        # Check current table first
        if table_has_records(
            connection,
            current_table,
            date_key,
            business_unit
        ):
            source_table = current_table

        # Otherwise check archive
        elif table_has_records(
            connection,
            archive_table,
            date_key,
            business_unit
        ):
            source_table = archive_table

        else:
            return pd.DataFrame(columns=columns), None

        # Build parameterized filters
        filters = [
            """
            CAST(Business_Unit_Sur_Key AS VARCHAR(30))
            LIKE :business_unit_pattern
            """,
            "Date_Dim_Key = :date_key"
        ]

        params = {
            "business_unit_pattern": f"%{business_unit}%",
            "date_key": date_key
        }

        if machine_key is not None:
            filters.append(
                "CAST(Machine_Sur_Key AS VARCHAR(50)) = :machine_key"
            )
            params["machine_key"] = str(machine_key)

        selected_columns = ", ".join(
            f"[{column}]" for column in columns
        )

        query = text(f"""
            SELECT {selected_columns}
            FROM dbo.[{source_table}]
            WHERE {" AND ".join(filters)}
        """)

        dataframe = pd.read_sql_query(
            query,
            connection,
            params=params
        )

    return dataframe, source_table


def load_production_data(
    date_value,
    business_unit: str = "449",
    machine_key=None
):
    """Load production records."""

    return load_fact_data(
        current_table=PRODUCTION_TABLES[0],
        archive_table=PRODUCTION_TABLES[1],
        columns=PRODUCTION_COLUMNS,
        date_value=date_value,
        business_unit=business_unit,
        machine_key=machine_key
    )


def load_quality_data(
    date_value,
    business_unit: str = "449",
    machine_key=None
):
    """Load quality records."""

    return load_fact_data(
        current_table=QUALITY_TABLES[0],
        archive_table=QUALITY_TABLES[1],
        columns=QUALITY_COLUMNS,
        date_value=date_value,
        business_unit=business_unit,
        machine_key=machine_key
    )
