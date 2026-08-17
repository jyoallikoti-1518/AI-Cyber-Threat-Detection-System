from scapy.all import sniff, IP, TCP, UDP
import pandas as pd
import joblib
import csv
import os
from datetime import datetime

# Load trained live model
model = joblib.load("../model/live_model.pkl")
encoder = joblib.load("../model/live_label_encoder.pkl")

filename = "flows.csv"

# Create CSV with header
with open(filename, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Time",
        "Protocol",
        "Src_IP",
        "Dst_IP",
        "Src_Port",
        "Dst_Port",
        "Packet_Length",
        "Prediction"
    ])

protocol_map = {
    "TCP": 1,
    "UDP": 2
}

print("🚀 Real-Time Cyber Threat Detection Started...")
print("Capturing live network traffic...")
print("Press Ctrl + C to stop.\n")


def process_packet(packet):

    if not packet.haslayer(IP):
        return

    protocol = "OTHER"
    src_port = 0
    dst_port = 0

    if packet.haslayer(TCP):
        protocol = "TCP"
        src_port = packet[TCP].sport
        dst_port = packet[TCP].dport

    elif packet.haslayer(UDP):
        protocol = "UDP"
        src_port = packet[UDP].sport
        dst_port = packet[UDP].dport

    protocol_value = protocol_map.get(protocol, 0)

    # Features required by the model
    X = pd.DataFrame([{
        "Protocol": protocol_value,
        "Src_Port": src_port,
        "Dst_Port": dst_port,
        "Packet_Length": len(packet)
    }])

    # Prediction
    prediction = model.predict(X)

    label = encoder.inverse_transform(prediction)[0]

    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Save live result
    with open(filename, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            time,
            protocol,
            packet[IP].src,
            packet[IP].dst,
            src_port,
            dst_port,
            len(packet),
            label
        ])

    # Display in terminal
    if label == "SAFE":
        print(
            f"[{time}] 🟢 SAFE | "
            f"{packet[IP].src} ➜ {packet[IP].dst} | "
            f"{protocol} | {src_port} ➜ {dst_port}"
        )
    else:
        print(
            f"[{time}] 🚨 THREAT | "
            f"{packet[IP].src} ➜ {packet[IP].dst} | "
            f"{protocol} | {src_port} ➜ {dst_port}"
        )


sniff(prn=process_packet, store=False)