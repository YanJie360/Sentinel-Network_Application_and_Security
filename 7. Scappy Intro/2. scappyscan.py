from scapy.all import IP, ICMP, sr1
import sys
import os
import platform
import ipaddress
import logging
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed

# Suppress Scapy warnings
logging.getLogger("scapy.runtime").setLevel(logging.ERROR) 
logging.getLogger("scapy").setLevel(logging.ERROR)

# Suppress MAC address warnings
warnings.filterwarnings("ignore", category=UserWarning, module="scapy.layers.l2", message=".*MAC address.*")

def ping_host(ip):
    """
    Ping a single host using ICMP packet
    Returns IP if host responds, None otherwise
    """
    try:
        # Create an ICMP packet
        packet = IP(dst=str(ip))/ICMP()

        # Send the packet and wait for a response with 5 seconds timeout
        response = sr1(packet, timeout=5, verbose=0)

        # Check if there is a response
        if response and response.haslayer(ICMP):
            # Check if the response is an echo reply 
            if response[ICMP].type == 0:
                return str(ip)
    except Exception as e:
        pass

    return None

def scan_network(cidr):
    """
    Scan the network for live hosts
    """
    try:
        # Parse the CIDR notation
        network = ipaddress.ip_network(cidr, strict=False)
        hosts = list(network.hosts())

        # If it's a single host (e.g., /32), include the network itself
        if network.num_addresses == 1:
            hosts = [network.network_address]

        total_hosts = len(hosts)
        print(f"* Pinging {cidr} ({total_hosts} hosts)...")

        # List of responding hosts
        responding_hosts = []

        # Use ThreadPoolExecutor to ping hosts concurrently
        # Limit concurrent threads to avoid overwhelming the network
        max_workers = min(50, total_hosts)
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit ping tasks
            future_to_ip = {executor.submit(ping_host, ip): ip for ip in hosts}

            # Collect results as they complete
            for future in as_completed(future_to_ip):
                result = future.result()
                if result:
                    responding_hosts.append(result)
                    # print(f"  - {result} is alive")

        # Sort the responding hosts by IP address
        return sorted(responding_hosts, key=lambda x: ipaddress.ip_address(x))
    
    except ValueError as e:
        print(f"Error: Invalid CIDR notation {cidr}.")
        return None
    except Exception as e:
        print(f"Error during scan: {e}")
        return None
    
def main():
    """
    Main function to handle command line arguments and initiate the scan
    """
    if len(sys.argv) != 2:
        print("Usage: python scappyscan.py <CIDR>")
        print("Examples:")
        print("  python scappyscan.py 192.168.2.0/24")
        print("  python scappyscan.py 140.112.33.4")
        sys.exit(1)

    cidr = sys.argv[1]

    if platform.system() == "Windows":
        print("Running on Windows. Please run as Administrator for best results.") 
    else:
        try:
            # Check if the script is run with root privileges
            if os.geteuid() != 0:
                print("Warning: This script should be run with root privileges for best results.")
        except AttributeError:
            # os.geteuid() is not available on Windows
            pass

    # Scan the network
    hosts = scan_network(cidr)

    if hosts is None:
        print("No hosts found or an error occurred during the scan.")
        sys.exit(1)

    # Display the results
    if hosts:
        print("* Found targets:")
        for host in hosts:
            print(f"  - {host}")
    else:
        print("* No targets found.")

if __name__ == "__main__":
    main()