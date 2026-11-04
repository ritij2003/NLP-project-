
import os
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine

# Locate and load the project's .env file
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))


@lru_cache(maxsize=1)
def get_engine() -> Engine:

    # Read database configuration
    server = os.getenv("DB_SERVER")
    database = os.getenv("DB_NAME")
    username = os.getenv("DB_USERNAME")
    password = os.getenv("DB_PASSWORD")

    driver = os.getenv(
        "DB_DRIVER",
        "ODBC Driver 18 for SQL Server"
    )

    port_value = os.getenv("DB_PORT", "").strip()
    port = int(port_value) if port_value else None

    # Validate configuration
    required = {
        "DB_SERVER": server,
        "DB_NAME": database,
        "DB_USERNAME": username,
        "DB_PASSWORD": password
    }

    missing = [
        key for key, value in required.items()
        if not value
    ]

    if missing:
        raise ValueError(
            f"Missing configuration: {', '.join(missing)}"
        )

    # Create SQL Server connection URL
    connection_url = URL.create(
        "mssql+pyodbc",
        username=username,
        password=password,
        host=server,
        port=port,
        database=database,
        query={
            "driver": driver,
            "Encrypt": os.getenv("DB_ENCRYPT", "yes"),
            "TrustServerCertificate": os.getenv(
                "DB_TRUST_SERVER_CERTIFICATE", "no"
            )
        }
    )

    # Create reusable database engine
    engine = create_engine(
        connection_url,
        pool_pre_ping=True,
        connect_args={"timeout": 10}
    )

    return engine
