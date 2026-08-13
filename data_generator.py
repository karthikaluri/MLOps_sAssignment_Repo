import os
import zipfile
import pandas as pd
import numpy as np
from datetime import datetime, timezone

def sanitize_column_name(col):
    # Feast requires columns to be valid python identifiers
    clean = col.strip()
    clean = clean.replace(" ", "_")
    clean = clean.replace("(", "_")
    clean = clean.replace(")", "_")
    clean = clean.replace("/", "_")
    clean = clean.replace("'", "")
    clean = clean.replace(".", "")
    clean = clean.replace("-", "_")
    # Replace multiple underscores with a single one
    while "__" in clean:
        clean = clean.replace("__", "_")
    return clean.strip("_").lower()

def extract_and_prepare_data():
    zip_path = "../predict+students+dropout+and+academic+success.zip"
    
    print(f"Extracting dataset from {zip_path}...")
    if not os.path.exists(zip_path):
        # Let's check if it exists in current directory instead of parent
        if os.path.exists("predict+students+dropout+and+academic+success.zip"):
            zip_path = "predict+students+dropout+and+academic+success.zip"
        else:
            raise FileNotFoundError(f"Could not find zip file at {zip_path}")
            
    # Create extraction directory
    extract_dir = "extracted_data"
    os.makedirs(extract_dir, exist_ok=True)
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
        
    csv_file = os.path.join(extract_dir, "data.csv")
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"data.csv not found in extracted zip contents")
        
    print("Loading original semicolon-separated CSV...")
    df = pd.read_csv(csv_file, sep=";")
    
    print("Sanitizing column names...")
    df.columns = [sanitize_column_name(col) for col in df.columns]
    
    # Add unique student_id
    df["student_id"] = range(1, len(df) + 1)
    
    # Add timestamps (mandatory for Feast)
    current_time = datetime.now(timezone.utc)
    df["event_timestamp"] = current_time
    df["created_timestamp"] = current_time
    
    # Map target column: 1 if dropout, 0 otherwise (graduate or enrolled)
    # The original target column is usually 'target' after sanitization
    target_col = "target"
    if target_col not in df.columns:
        # Fallback check
        target_cols = [c for c in df.columns if "target" in c]
        if target_cols:
            target_col = target_cols[0]
        else:
            raise KeyError(f"Target column not found in columns: {df.columns.tolist()}")
            
    print(f"Target column identified as: '{target_col}'")
    # Map target value: Dropout -> 1, Graduate/Enrolled -> 0
    df["is_dropout"] = df[target_col].apply(lambda x: 1 if str(x).strip().lower() == "dropout" else 0)
    
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)
    
    # Save the original combined data as CSV for documentation
    df.to_csv("data/student_data_original.csv", index=False)
    print("Saved combined data to data/student_data_original.csv")
    
    # Save target label separately (to be used during training and join)
    df_labels = df[["student_id", "event_timestamp", "is_dropout"]].copy()
    df_labels.to_csv("data/student_labels.csv", index=False)
    print("Saved target labels to data/student_labels.csv")
    
    # Save feature dataset as Parquet (excluding the target columns to prevent leakage)
    cols_to_exclude = [target_col, "is_dropout"]
    df_features = df.drop(columns=cols_to_exclude)
    
    # Ensure all data types are clean for Feast
    # Convert bool and integer columns to int64, float to float64/float32
    for col in df_features.columns:
        if col in ["student_id", "event_timestamp", "created_timestamp"]:
            continue
        if df_features[col].dtype == object:
            # If there are any object columns, convert to string
            df_features[col] = df_features[col].astype(str)
        elif df_features[col].dtype == bool:
            df_features[col] = df_features[col].astype(np.int64)
            
    df_features.to_parquet("data/student_features.parquet", index=False)
    print("Saved features to data/student_features.parquet")
    
    print("\nDataset Summary:")
    print(f"Total students: {len(df)}")
    print(f"Total features: {len(df_features.columns) - 3}") # subtract student_id, event_timestamp, created_timestamp
    print(f"Dropouts: {df['is_dropout'].sum()} ({df['is_dropout'].mean()*100:.2f}%)")
    
    # Clean up extraction directory
    import shutil
    shutil.rmtree(extract_dir)

if __name__ == "__main__":
    extract_and_prepare_data()
