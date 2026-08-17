import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Load dataset
df = pd.read_csv("live_training_data.csv")

# Features
X = df[["Protocol", "Src_Port", "Dst_Port", "Packet_Length"]]

# Labels
y = df["Label"]

# Encode labels
encoder = LabelEncoder()
y = encoder.fit_transform(y)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

print("Training Live Model...")
model.fit(X_train, y_train)

# Test accuracy
pred = model.predict(X_test)
acc = accuracy_score(y_test, pred)

print("Accuracy:", acc)

# Save model
joblib.dump(model, "model/live_model.pkl")
joblib.dump(encoder, "model/live_label_encoder.pkl")

print("✅ Live model saved successfully!")