import os
# Disable Feast telemetry to prevent hangs during interactive execution
os.environ["FEAST_USAGE"] = "False"

import pandas as pd
import joblib
from feast import FeatureStore

def retrieve_online_features():
    print("Initializing Feature Store for online retrieval...")
    store = FeatureStore(repo_path=".")
    
    # We will retrieve features for 3 specific student IDs (e.g., student 100, 500, and 1000)
    entity_rows = [
        {"student_id": 100},
        {"student_id": 500},
        {"student_id": 1000}
    ]
    
    # Discover and fetch all features, excluding entity and timestamps
    fv = store.get_feature_view("student_features")
    features_to_fetch = [
        f"student_features:{field.name}" 
        for field in fv.schema 
        if field.name not in ["student_id", "event_timestamp", "created_timestamp"]
    ]
    
    print(f"\nRetrieving {len(features_to_fetch)} features from SQLite online store...")
    response = store.get_online_features(
        features=features_to_fetch,
        entity_rows=entity_rows
    )
    
    # Convert response to dictionary and then to pandas DataFrame
    response_dict = response.to_dict()
    df_online = pd.DataFrame(response_dict)
    
    print("\nOnline features retrieved from SQLite (Sample columns):")
    print(df_online[["student_id", "admission_grade", "tuition_fees_up_to_date", "curricular_units_1st_sem_grade", "gdp"]])
    
    # Load model and make predictions
    model_path = "data/model.joblib"
    if not os.path.exists(model_path):
        print(f"Model file not found at {model_path}. Cannot make predictions.")
        return
        
    print("\nLoading trained model...")
    model = joblib.load(model_path)
    
    # Determine features for prediction: drop id/timestamps and sort alphabetically
    cols_to_drop = ["student_id", "event_timestamp", "created_timestamp"]
    feature_cols = [c for c in df_online.columns if c not in cols_to_drop and not c.endswith("_timestamp")]
    
    # Enforce alphabetical sorting to match the training feature order
    feature_cols.sort()
    
    X = df_online[feature_cols]
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]
    
    df_online["predicted_dropout"] = predictions
    df_online["predicted_dropout_probability"] = probabilities
    
    print("\nFinal Prediction Results:")
    for idx, row in df_online.iterrows():
        status = "Dropout" if row["predicted_dropout"] == 1 else "Non-Dropout"
        print(f"Student ID: {int(row['student_id'])} -> Predicted Status: {status} (Probability of Dropout: {row['predicted_dropout_probability']:.4f})")
    
    # Save the online feature retrieval output
    df_online.to_csv("data/online_features_output.csv", index=False)
    print("\nSaved online features and predictions to data/online_features_output.csv")

if __name__ == "__main__":
    retrieve_online_features()
