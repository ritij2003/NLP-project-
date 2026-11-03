
import sys
import pyodbc
from importlib.metadata import version

print("=" * 50)
print("PRODUCTION & QUALITY NLP ASSISTANT")
print("Environment Verification")
print("=" * 50)

print("\nPython Version:", sys.version.split()[0])

packages = [
    "pandas",
    "sqlalchemy",
    "pyodbc",
    "python-dotenv",
    "streamlit",
    "plotly",
    "pytest"
]

print("\nInstalled Libraries:")

for package in packages:
    try:
        print(f"✅ {package}: {version(package)}")
    except Exception as error:
        print(f"❌ {package}: {error}")

print("\nSQL Server ODBC Drivers:")

drivers = pyodbc.drivers()

for driver in drivers:
    print("-", driver)

if "ODBC Driver 18 for SQL Server" not in drivers:
    print("\nWARNING: ODBC Driver 18 was not detected.")

print("\nEnvironment verification completed.")
