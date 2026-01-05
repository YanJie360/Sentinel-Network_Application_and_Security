from scapy.all import *
from collections import defaultdict

# Load packets
packets = rdpcap("capture.pcap")

streams = defaultdict(list)

for packet in packets:
    if TCP in packet and Raw in packet:
        direction = f"{packet[IP].src}:{packet[TCP].sport} -> {packet[IP].dst}:{packet[TCP].dport}"
        streams[direction].append((packet[TCP].seq, packet[Raw].load))

for direction, data_list in streams.items():
    print(f"* Stream {direction}")
    
    data_list.sort(key=lambda x: x[0])
    combined_data = b''.join(data[1] for data in data_list)
    
    print(combined_data.decode('utf-8', errors='replace'))