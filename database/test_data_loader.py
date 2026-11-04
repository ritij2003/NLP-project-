
from database.data_loader import (
    load_production_data,
    load_quality_data
)


# Change this to a date known to exist in your database.
TEST_DATE = "2026-11-03"

BUSINESS_UNIT = "449"


def main():

    print("=" * 55)
    print("PRODUCTION & QUALITY DATA LOADER TEST")
    print("=" * 55)

    # 1. Load production records
    print("\n1. Loading production data...")

    production, production_source = load_production_data(
        date_value=TEST_DATE,
        business_unit=BUSINESS_UNIT
    )

    print("Source table:", production_source)
    print("Production rows:", len(production))
    print("Production columns:", list(production.columns))

    # 2. Load quality records
    print("\n2. Loading quality data...")

    quality, quality_source = load_quality_data(
        date_value=TEST_DATE,
        business_unit=BUSINESS_UNIT
    )

    print("Source table:", quality_source)
    print("Quality rows:", len(quality))
    print("Quality columns:", list(quality.columns))

    # 3. Final summary
    print("\n3. Extraction summary")

    if not production.empty:
        print("Production extraction: SUCCESS")
    else:
        print("Production extraction: NO RECORDS FOUND")

    if not quality.empty:
        print("Quality extraction: SUCCESS")
    else:
        print("Quality extraction: NO RECORDS FOUND")

    print("\nData loading completed.")


if __name__ == "__main__":
    main()
