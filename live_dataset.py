from scapy.all import sniff, IP, TCP, UDP
import csv
import os
import joblib
import pandas as pd

# Load trained live model
model = joblib.load("model/live_model.pkl")
encoder = joblib.load("model/live_label_encoder.pkl")

filename = "live_packets.csv"

# Create CSV if it doesn't exist
if not os.path.exists(filename):
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Protocol",
            "Src_Port",
            "Dst_Port",
            "Packet_Length",
            "Prediction"
        ])

print("🚀 AI Live Packet Detection Started...")
print("Press Ctrl + C to stop.\n")


def packet_callback(packet):

    if packet.haslayer(IP):

        protocol = 0
        src_port = 0
        dst_port = 0

        if packet.haslayer(TCP):
            protocol = 1
            src_port = packet[TCP].sport
            dst_port = packet[TCP].dport

        elif packet.haslayer(UDP):
            protocol = 2
            src_port = packet[UDP].sport
            dst_port = packet[UDP].dport

        length = len(packet)

        # Create input for model
        sample = pd.DataFrame([{
            "Protocol": protocol,
            "Src_Port": src_port,
            "Dst_Port": dst_port,
            "Packet_Length": length
        }])

        # Predict
        prediction = model.predict(sample)
        result = encoder.inverse_transform(prediction)[0]

        # Save prediction
        with open(filename, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                protocol,
                src_port,
                dst_port,
                length,
                result
            ])

        print(
            f"Protocol={protocol}, Src={src_port}, Dst={dst_port}, "
            f"Length={length} --> {result}"
        )


sniff(prn=packet_callback, store=False)