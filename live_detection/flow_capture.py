from scapy.all import sniff, IP, TCP, UDP
import csv
import os
from datetime import datetime
filename = "flows.csv"

# Always create a new file with header
with open(filename, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Time",
        "Protocol",
        "Src_IP",
        "Dst_IP",
        "Src_Port",
        "Dst_Port",
        "Packet_Length"
    ])

print("🚀 Live Flow Capture Started...")
print("Press Ctrl + C to stop.\n")


def packet_callback(packet):

    if packet.haslayer(IP):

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

        row = [
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            protocol,
            packet[IP].src,
            packet[IP].dst,
            src_port,
            dst_port,
            len(packet)
        ]

        with open(filename, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(row)

        print(row)

sniff(prn=packet_callback, store=False)