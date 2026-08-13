import os
# Disable Feast telemetry to prevent hangs during interactive execution
os.environ["FEAST_USAGE"] = "False"

import pandas as pd
from feast import FeatureStore

def retrieve_historical_features():
    print("Initializing Feature Store for historical retrieval...")
    store = FeatureStore(repo_path=".")
    
    print("Loading entity dataframe from labels CSV...")
    if not os.path.exists("data/student_labels.csv"):
        raise FileNotFoundError("Target labels file data/student_labels.csv not found.")
        
    df_labels = pd.read_csv("data/student_labels.csv")
    
    # Entity dataframe must contain entity keys (student_id) and event_timestamp
    entity_df = df_labels[["student_id", "event_timestamp", "is_dropout"]].copy()
    entity_df["event_timestamp"] = pd.to_datetime(entity_df["event_timestamp"])
    
    # Programmatically fetch all features defined in the student_features FeatureView
    print("Discovering features in student_features FeatureView...")
    fv = store.get_feature_view("student_features")
    
    # Exclude student_id from features list because it is the entity key
    features_to_fetch = [
        f"student_features:{field.name}" 
        for field in fv.schema 
        if field.name not in ["student_id", "event_timestamp", "created_timestamp"]
    ]
    
    print(f"Retrieving {len(features_to_fetch)} features from Feast offline store...")
    historical_features = store.get_historical_features(
        entity_df=entity_df,
        features=features_to_fetch
    )
    
    # Convert result to pandas DataFrame
    training_df = historical_features.to_df()
    
    print("\nSample of retrieved historical features:")
    print(training_df[["student_id", "admission_grade", "tuition_fees_up_to_date", "curricular_units_1st_sem_grade", "is_dropout"]].head())
    
    # Save the retrieved data
    training_df.to_csv("data/historical_features_output.csv", index=False)
    print("\nSaved historical features to data/historical_features_output.csv")
    print(f"Total rows retrieved: {len(training_df)}")

if __name__ == "__main__":
    retrieve_historical_features()
