
from datetime import datetime

from database.data_loader import (
    load_production_data,
    load_quality_data
)

from kpi_engine.validation import (
    validate_production,
    validate_quality,
    validate_join_grain
)


def run_pipeline(
    date_value: str,
    business_unit: str = "449"
) -> dict:
    """
    Orchestrate production and quality data extraction
    and validation.

    Returns the extracted datasets and validation results.
    """

    print("=" * 65)
    print("PRODUCTION & QUALITY INTELLIGENCE PIPELINE")
    print("=" * 65)

    print(f"Date: {date_value}")
    print(f"Business Unit: {business_unit}")

    # STEP 1: Extract production data
    print("\nSTEP 1: EXTRACTING PRODUCTION DATA")

    production, production_source = load_production_data(
        date_value=date_value,
        business_unit=business_unit
    )

    print("Source:", production_source)
    print("Records:", len(production))

    # STEP 2: Extract quality data
    print("\nSTEP 2: EXTRACTING QUALITY DATA")

    quality, quality_source = load_quality_data(
        date_value=date_value,
        business_unit=business_unit
    )

    print("Source:", quality_source)
    print("Records:", len(quality))

    if production.empty and quality.empty:
        raise ValueError(
            "No production or quality records found."
        )

    # STEP 3: Validate production
    print("\nSTEP 3: VALIDATING PRODUCTION DATA")

    if not production.empty:
        validate_production(production)
    else:
        print("No production records available.")

    # STEP 4: Validate quality
    print("\nSTEP 4: VALIDATING QUALITY DATA")

    if not quality.empty:
        validate_quality(quality)
    else:
        print("No quality records available.")

    # STEP 5: Compare production and quality keys
    print("\nSTEP 5: VALIDATING DATA RELATIONSHIPS")

    matching_results = None

    if not production.empty and not quality.empty:

        matching_results = validate_join_grain(
            production,
            quality
        )

        match_counts = (
            matching_results["_merge"]
            .value_counts()
        )

        print("\nRelationship summary:")

        print(
            "Matching groups:",
            int(match_counts.get("both", 0))
        )

        print(
            "Production-only groups:",
            int(match_counts.get("left_only", 0))
        )

        print(
            "Quality-only groups:",
            int(match_counts.get("right_only", 0))
        )

    # STEP 6: Return pipeline results
    print("\nSTEP 6: PIPELINE SUMMARY")

    result = {
        "date": date_value,
        "business_unit": business_unit,
        "production_source": production_source,
        "quality_source": quality_source,
        "production_records": len(production),
        "quality_records": len(quality),
        "production_data": production,
        "quality_data": quality,
        "matching_groups": matching_results
    }

    print("Production extraction: COMPLETED")
    print("Quality extraction: COMPLETED")
    print("Data validation: COMPLETED")
    print("Pipeline execution: SUCCESS")

    print("\n" + "=" * 65)

    return result


if __name__ == "__main__":

    # Change this date when testing another production day.
    TEST_DATE = "2026-11-03"

    pipeline_result = run_pipeline(
        date_value=TEST_DATE,
        business_unit="449"
    )
