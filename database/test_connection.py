
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database.connection import get_engine


def test_database_connection():

    try:
        print("Connecting to SQL Server...")

        engine = get_engine()

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        1 AS connection_test,
                        DB_NAME() AS database_name,
                        @@SERVERNAME AS server_name
                """)
            ).mappings().one()

            print("\nSUCCESS: Database connected!")
            print("Test result:", result["connection_test"])
            print("Database:", result["database_name"])
            print("Server:", result["server_name"])

    except ValueError as error:
        print("\nCONFIGURATION ERROR:", error)

    except SQLAlchemyError as error:
        print("\nDATABASE CONNECTION FAILED.")
        print("Check your server, database, credentials,")
        print("network access and ODBC configuration.")
        print("Error:", error)


if __name__ == "__main__":
    test_database_connection()
