from scapy.all import sniff, IP, TCP, UDP
from datetime import datetime

print("🚀 Live Packet Capture Started...")
print("Press Ctrl + C to stop.\n")

def packet_callback(packet):
    if packet.haslayer(IP):

        protocol = "OTHER"
        src_port = "-"
        dst_port = "-"

        if packet.haslayer(TCP):
            protocol = "TCP"
            src_port = packet[TCP].sport
            dst_port = packet[TCP].dport

        elif packet.haslayer(UDP):
            protocol = "UDP"
            src_port = packet[UDP].sport
            dst_port = packet[UDP].dport

        print("=" * 70)
        print("Time       :", datetime.now().strftime("%H:%M:%S"))
        print("Source IP  :", packet[IP].src)
        print("Destination:", packet[IP].dst)
        print("Protocol   :", protocol)
        print("Src Port   :", src_port)
        print("Dst Port   :", dst_port)
        print("Length     :", len(packet))

sniff(prn=packet_callback, store=False)