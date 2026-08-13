import os
# Disable Feast telemetry to prevent hangs during interactive execution
os.environ["FEAST_USAGE"] = "False"

from datetime import datetime, timezone
from feast import FeatureStore

def materialize():
    print("Initializing Feature Store for materialization...")
    store = FeatureStore(repo_path=".")
    
    # Materialize features from a past date to the current date/time
    # This copies feature data from the Parquet files to the SQLite online database
    start_date = datetime(2020, 1, 1)
    end_date = datetime.now()
    
    print(f"Materializing feature data from {start_date.isoformat()} to {end_date.isoformat()}...")
    store.materialize(start_date, end_date)
    print("Materialization completed successfully! Features are now in the online store.")

if __name__ == "__main__":
    materialize()
