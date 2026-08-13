import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def train_model():
    print("Loading retrieved historical features dataset...")
    csv_path = "data/historical_features_output.csv"
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"{csv_path} not found. Please run historical_retrieval.py first.")
        
    df = pd.read_csv(csv_path)
    
    # Define features: drop columns that are not predictors
    cols_to_drop = ["student_id", "event_timestamp", "created_timestamp", "is_dropout"]
    feature_cols = [c for c in df.columns if c not in cols_to_drop and not c.endswith("_timestamp")]
    
    # Enforce alphabetical sorting to guarantee identical feature order during inference
    feature_cols.sort()
    
    X = df[feature_cols]
    y = df["is_dropout"]
    
    print(f"\nFeature columns used for training ({len(feature_cols)} features, sorted alphabetically):")
    print(", ".join(feature_cols[:10]) + "... and others.")
    
    print("\nFeature matrix shape:", X.shape)
    print("Target distribution (0 = Non-Dropout, 1 = Dropout):\n", y.value_counts())
    
    # Split into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Initialize Random Forest Classifier
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=8)
    
    print("\nTraining Random Forest model...")
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\nModel Evaluation:")
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save the trained model
    os.makedirs("data", exist_ok=True)
    joblib.dump(model, "data/model.joblib")
    print("Saved trained model to data/model.joblib")

if __name__ == "__main__":
    train_model()
