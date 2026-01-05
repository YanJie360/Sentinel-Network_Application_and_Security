from scapy.all import *

packets = rdpcap(r"E:\Sentinel\Network Application and Security\8. Scapy Capture Analysis\2. Scapy Parse\capture.pcap")
urls = []

for packet in packets:
    if TCP in packet and Raw in packet:
        payload = packet[Raw].load.decode("ascii", errors="ignore")

        if payload.startswith("GET"):
            lines = payload.split("\r\n")
            path = None
            host = None

            first_line = lines[0]
            if "GET" in first_line:
                path = first_line.split(" ")
                if len(path) > 1:
                    path = path[1]
                else:
                    path = "/"

            for line in lines:
                if line.startswith('Host: '):
                    host = line.split('Host: ')[1].strip()
                    if ':' in host:
                        host = host.split(':')[0]
                    break

            if path and host:
                if path.startswith("/"):
                    full_url = f"{host}{path}"
                else:
                    full_url = f"{host}/{path}"
                    
                if full_url not in urls:    
                    urls.append(full_url)

print("* Identified URLs:")
for url in urls:
    print(f"- {url}")