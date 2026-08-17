import pandas as pd
import joblib

# Load model
model = joblib.load("../model/live_model.pkl")
encoder = joblib.load("../model/live_label_encoder.pkl")

# Read captured packets
df = pd.read_csv("flows.csv")

# Convert Protocol to numbers
protocol_map = {"TCP": 1, "UDP": 2}
df["Protocol"] = df["Protocol"].map(protocol_map).fillna(0)

# Select features
X = df[["Protocol", "Src_Port", "Dst_Port", "Packet_Length"]]

# Predict
pred = model.predict(X)
labels = encoder.inverse_transform(pred)

# Display results
df["Prediction"] = labels

print("\n===== LIVE PREDICTIONS =====\n")

for i, row in df.iterrows():
    if row["Prediction"] == "SAFE":
        print(f"🟢 SAFE     | {row['Src_IP']} ➜ {row['Dst_IP']}")
    else:
        print(f"🚨 THREAT   | {row['Src_IP']} ➜ {row['Dst_IP']}")