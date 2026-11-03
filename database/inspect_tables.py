
import pandas as pd
from sqlalchemy import text

from database.connection import get_engine


def inspect_database():

    engine = get_engine()

    try:
        with engine.connect() as connection:

            print("=" * 60)
            print("PRODUCTION & QUALITY DATA INSPECTION")
            print("=" * 60)

            # 1. Inspect fact table schemas
            schema_query = text("""
                SELECT
                    TABLE_NAME,
                    COLUMN_NAME,
                    DATA_TYPE,
                    CHARACTER_MAXIMUM_LENGTH,
                    NUMERIC_PRECISION,
                    NUMERIC_SCALE,
                    IS_NULLABLE
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = 'dbo'
                  AND TABLE_NAME IN (
                      'Fact_IM_Production',
                      'Fact_IM_QualityData',
                      'Fact_IM_Production_Archive',
                      'Fact_IM_QualityData_Archive'
                  )
                ORDER BY TABLE_NAME, ORDINAL_POSITION;
            """)

            schema = pd.read_sql_query(
                schema_query,
                connection
            )

            print("\n1. TABLE SCHEMAS")
            print(schema.to_string(index=False))

            # 2. Retrieve a small production sample
            production_query = text("""
                SELECT TOP (5)
                    Business_Unit_Sur_Key,
                    Article_sur_key,
                    Machine_Sur_Key,
                    Category,
                    Duration_In_Minutes,
                    Cycle_cnt,
                    Avg_cycle_time,
                    Target_cycle_time,
                    Shift_Sur_key,
                    Tool_Sur_Key,
                    Date_Dim_Key,
                    Runtime_Duration_In_Minutes,
                    Downtime_Reason_Sur_Key,
                    Mes_Order_No
                FROM dbo.Fact_IM_Production
                WHERE CAST(Business_Unit_Sur_Key AS VARCHAR(30))
                      LIKE '%449%'
                ORDER BY Date_Dim_Key DESC;
            """)

            production = pd.read_sql_query(
                production_query,
                connection
            )

            print("\n2. PRODUCTION SAMPLE")
            print("Rows retrieved:", len(production))
            print("Columns:", list(production.columns))

            # 3. Retrieve a small quality sample
            quality_query = text("""
                SELECT TOP (5)
                    Business_Unit_Sur_Key,
                    Division_Code,
                    Article_sur_key,
                    Machine_Sur_Key,
                    Quality,
                    Shift_sur_Key,
                    Date_Dim_Key,
                    Tool_Sur_Key,
                    Defect_Reason_Sur_Key,
                    Mes_Order_No
                FROM dbo.Fact_IM_QualityData
                WHERE CAST(Business_Unit_Sur_Key AS VARCHAR(30))
                      LIKE '%449%'
                ORDER BY Date_Dim_Key DESC;
            """)

            quality = pd.read_sql_query(
                quality_query,
                connection
            )

            print("\n3. QUALITY SAMPLE")
            print("Rows retrieved:", len(quality))
            print("Columns:", list(quality.columns))

            print("\nDatabase inspection completed.")

    except Exception as error:
        print("\nERROR:", error)
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    inspect_database()
