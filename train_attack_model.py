import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

# Load dataset
df = pd.read_csv("dataset/combined_dataset.csv")

# Clean column names
df.columns = df.columns.str.strip()

# Remove missing values
df = df.dropna()

# Features
X = df.drop("Label", axis=1)

# Target
y = df["Label"]
print(df["Label"].value_counts())

# Convert all features to numeric
import numpy as np

X = X.apply(pd.to_numeric, errors="coerce")

# Replace Infinity values
X.replace([np.inf, -np.inf], np.nan, inplace=True)

# Fill missing values
X.fillna(0, inplace=True)

# Encode labels
encoder = LabelEncoder()
y = encoder.fit_transform(y)

# Train/Test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42,
    stratify=y
)

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

print("Training model...")
model.fit(X_train, y_train)

print("Accuracy:", model.score(X_test, y_test))

# Save model
joblib.dump(model, "model/attack_model.pkl")
joblib.dump(encoder, "model/attack_encoder.pkl")

print("Model Saved Successfully!")