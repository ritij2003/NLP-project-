
import pandas as pd

from database.data_loader import (
    load_production_data,
    load_quality_data
)


TEST_DATE = "2026-11-03"
BUSINESS_UNIT = "449"

# Common business keys used to compare both fact tables.
COMMON_KEYS = [
    "Business_Unit_Sur_Key",
    "Article_sur_key",
    "Machine_Sur_Key",
    "Shift_Sur_key",
    "Tool_Sur_Key",
    "Date_Dim_Key",
    "Mes_Order_No"
]


def prepare_business_keys(data, shift_column):
    """Normalize the common production/quality join keys."""

    source_columns = COMMON_KEYS.copy()
    source_columns[source_columns.index("Shift_Sur_key")] = shift_column

    missing = set(source_columns) - set(data.columns)

    if missing:
        raise ValueError(f"Missing business keys: {missing}")

    keys = data[source_columns].copy()

    if shift_column != "Shift_Sur_key":
        keys = keys.rename(
            columns={shift_column: "Shift_Sur_key"}
        )

    for column in COMMON_KEYS:
        keys[column] = (
            keys[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    missing_key_rows = int(
        keys[COMMON_KEYS].isna().any(axis=1).sum()
    )

    complete_keys = keys.dropna(subset=COMMON_KEYS)

    duplicate_rows = (
        len(complete_keys)
        - len(complete_keys.drop_duplicates())
    )

    unique_keys = complete_keys.drop_duplicates()

    return unique_keys, missing_key_rows, duplicate_rows


def validate_join_grain(production, quality):

    print("\n" + "=" * 60)
    print("PRODUCTION / QUALITY JOIN VALIDATION")
    print("=" * 60)

    prod_keys, prod_nulls, prod_duplicates = prepare_business_keys(
        production,
        "Shift_Sur_key"
    )

    quality_keys, quality_nulls, quality_duplicates = prepare_business_keys(
        quality,
        "Shift_sur_Key"
    )

    comparison = prod_keys.merge(
        quality_keys,
        on=COMMON_KEYS,
        how="outer",
        indicator=True
    )

    match_counts = comparison["_merge"].value_counts()

    matched = int(match_counts.get("both", 0))
    production_only = int(match_counts.get("left_only", 0))
    quality_only = int(match_counts.get("right_only", 0))

    print("\nUnique production groups:", len(prod_keys))
    print("Unique quality groups:", len(quality_keys))

    print("\nMatching groups:", matched)
    print("Production-only groups:", production_only)
    print("Quality-only groups:", quality_only)

    print("\nIncomplete production key rows:", prod_nulls)
    print("Incomplete quality key rows:", quality_nulls)

    print("\nDuplicate production key rows:", prod_duplicates)
    print("Duplicate quality key rows:", quality_duplicates)

    return comparison


def validate_production(production):

    print("\n" + "=" * 60)
    print("PRODUCTION VALIDATION")
    print("=" * 60)

    production = production.copy()

    numeric_columns = [
        "Category",
        "Duration_In_Minutes",
        "Runtime_Duration_In_Minutes",
        "Cycle_cnt"
    ]

    for column in numeric_columns:
        production[column] = pd.to_numeric(
            production[column],
            errors="coerce"
        )

    print("\nCategory distribution:")

    summary = (
        production.groupby("Category", dropna=False)
        .agg(
            records=("Category", "size"),
            duration_sum=("Duration_In_Minutes", "sum"),
            runtime_sum=("Runtime_Duration_In_Minutes", "sum"),
            cycle_count=("Cycle_cnt", "sum")
        )
    )

    print(summary.to_string())

    # Compare runtime and duration for Category 0.
    category_zero = production[
        production["Category"] == 0
    ]

    comparable = category_zero.dropna(
        subset=[
            "Duration_In_Minutes",
            "Runtime_Duration_In_Minutes"
        ]
    )

    greater_runtime = (
        comparable["Runtime_Duration_In_Minutes"]
        > comparable["Duration_In_Minutes"]
    )

    print("\nCategory 0 duration check:")
    print("Comparable records:", len(comparable))

    print(
        "Runtime greater than duration:",
        int(greater_runtime.sum())
    )

    print(
        "Runtime equal to duration:",
        int(
            (
                comparable["Runtime_Duration_In_Minutes"]
                == comparable["Duration_In_Minutes"]
            ).sum()
        )
    )

    print(
        "Runtime less than duration:",
        int(
            (
                comparable["Runtime_Duration_In_Minutes"]
                < comparable["Duration_In_Minutes"]
            ).sum()
        )
    )


def validate_quality(quality):

    print("\n" + "=" * 60)
    print("QUALITY VALIDATION")
    print("=" * 60)

    quality_values = pd.to_numeric(
        quality["Quality"],
        errors="coerce"
    )

    counts = quality_values.value_counts(
        dropna=False
    ).sort_index()

    print("\nQuality status distribution:")
    print(counts.to_string())

    good = int((quality_values == 0).sum())
    scrap = int((quality_values == 100).sum())
    not_rated = int((quality_values == -1).sum())

    rated = good + scrap

    print("\nGood production:", good)
    print("Scrap:", scrap)
    print("Not rated:", not_rated)
    print("Total records:", len(quality))

    unexpected = quality_values[
        ~quality_values.isin([-1, 0, 100])
        & quality_values.notna()
    ]

    print("Unexpected quality statuses:", len(unexpected))
    print("Invalid or missing status values:", int(quality_values.isna().sum()))

    if rated > 0:
        print("Preliminary quality percentage:", round(
            good / rated * 100, 2
        ))

    if len(quality_values) != len(
        quality_values.dropna()
    ):
        print("WARNING: Some quality status values are missing.")


def main():

    print("=" * 60)
    print("KPI INPUT VALIDATION")
    print("Date:", TEST_DATE)
    print("Business Unit:", BUSINESS_UNIT)
    print("=" * 60)

    production, production_source = load_production_data(
        TEST_DATE,
        BUSINESS_UNIT
    )

    quality, quality_source = load_quality_data(
        TEST_DATE,
        BUSINESS_UNIT
    )

    print("\nProduction source:", production_source)
    print("Quality source:", quality_source)

    print("Production rows:", len(production))
    print("Quality rows:", len(quality))

    if production.empty or quality.empty:
        raise ValueError(
            "Both production and quality records are required."
        )

    validate_production(production)
    validate_quality(quality)

    validate_join_grain(production, quality)

    print("\nKPI input validation completed.")


if __name__ == "__main__":
    main()
