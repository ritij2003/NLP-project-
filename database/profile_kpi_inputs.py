
import pandas as pd

from database.data_loader import (
    load_production_data,
    load_quality_data
)


TEST_DATE = "2026-11-03"
BUSINESS_UNIT = "449"


def profile_production(production):

    print("\n" + "=" * 60)
    print("PRODUCTION DATA PROFILE")
    print("=" * 60)

    if production.empty:
        print("No production records found.")
        return

    numeric_columns = [
        "Category",
        "Duration_In_Minutes",
        "Runtime_Duration_In_Minutes",
        "Cycle_cnt",
        "Avg_cycle_time",
        "Target_cycle_time"
    ]

    for column in numeric_columns:
        production[column] = pd.to_numeric(
            production[column],
            errors="coerce"
        )

    # 1. Category-wise analysis
    category_summary = (
        production.groupby("Category", dropna=False)
        .agg(
            record_count=("Category", "size"),
            duration_minutes_sum=(
                "Duration_In_Minutes", "sum"
            ),
            runtime_duration_sum=(
                "Runtime_Duration_In_Minutes", "sum"
            ),
            cycle_count_sum=("Cycle_cnt", "sum"),
            avg_cycle_time_mean=("Avg_cycle_time", "mean"),
            target_cycle_min=("Target_cycle_time", "min"),
            target_cycle_median=("Target_cycle_time", "median"),
            target_cycle_max=("Target_cycle_time", "max")
        )
        .reset_index()
    )

    print("\n1. CATEGORY-WISE SUMMARY")
    print(category_summary.to_string(index=False))

    # 2. Category 0 analysis
    category_zero = production[
        production["Category"] == 0
    ]

    print("\n2. CATEGORY 0 ANALYSIS")

    print(
        "Category 0 records:",
        len(category_zero)
    )

    print(
        "Duration_In_Minutes total:",
        category_zero["Duration_In_Minutes"].sum()
    )

    print(
        "Runtime_Duration_In_Minutes total:",
        category_zero["Runtime_Duration_In_Minutes"].sum()
    )

    print(
        "Cycle_cnt total:",
        category_zero["Cycle_cnt"].sum()
    )

    # 3. Target cycle time statistics
    print("\n3. TARGET CYCLE TIME STATISTICS")

    print(
        production["Target_cycle_time"].describe()
    )

    print("\nAVERAGE CYCLE TIME STATISTICS")

    print(
        production["Avg_cycle_time"].describe()
    )

    # 4. Production grain
    production_keys = [
        "Business_Unit_Sur_Key",
        "Article_sur_key",
        "Machine_Sur_Key",
        "Shift_Sur_key",
        "Tool_Sur_Key",
        "Date_Dim_Key",
        "Mes_Order_No"
    ]

    production_groups = production[
        production_keys
    ].drop_duplicates()

    print("\n4. PRODUCTION GRAIN")
    print("Production records:", len(production))
    print("Unique business groups:", len(production_groups))


def profile_quality(quality):

    print("\n" + "=" * 60)
    print("QUALITY DATA PROFILE")
    print("=" * 60)

    if quality.empty:
        print("No quality records found.")
        return

    quality["Quality"] = pd.to_numeric(
        quality["Quality"],
        errors="coerce"
    )

    # 1. Quality status analysis
    status_summary = (
        quality.groupby("Quality", dropna=False)
        .size()
        .reset_index(name="record_count")
    )

    print("\n1. QUALITY STATUS SUMMARY")
    print(status_summary.to_string(index=False))

    # 2. Good, scrap and not-rated quantities
    good = int((quality["Quality"] == 0).sum())
    scrap = int((quality["Quality"] == 100).sum())
    not_rated = int((quality["Quality"] == -1).sum())

    print("\n2. QUALITY QUANTITY SUMMARY")
    print("Good production:", good)
    print("Scrap:", scrap)
    print("Not rated:", not_rated)
    print("Good + Scrap:", good + scrap)
    print("Total quality records:", len(quality))

    # 3. Quality grain
    quality_keys = [
        "Business_Unit_Sur_Key",
        "Article_sur_key",
        "Machine_Sur_Key",
        "Shift_sur_Key",
        "Tool_Sur_Key",
        "Date_Dim_Key",
        "Mes_Order_No"
    ]

    quality_groups = quality[
        quality_keys
    ].drop_duplicates()

    print("\n3. QUALITY GRAIN")
    print("Quality records:", len(quality))
    print("Unique business groups:", len(quality_groups))


def main():

    print("=" * 60)
    print("KPI INPUT DATA PROFILING")
    print("Date:", TEST_DATE)
    print("Business Unit:", BUSINESS_UNIT)
    print("=" * 60)

    production, production_source = load_production_data(
        date_value=TEST_DATE,
        business_unit=BUSINESS_UNIT
    )

    quality, quality_source = load_quality_data(
        date_value=TEST_DATE,
        business_unit=BUSINESS_UNIT
    )

    print("\nProduction source:", production_source)
    print("Quality source:", quality_source)

    profile_production(production)
    profile_quality(quality)

    print("\n" + "=" * 60)
    print("PROFILING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
