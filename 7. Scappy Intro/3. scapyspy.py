from scapy.all import sniff, DNS, DNSQR
import sys
from collections import defaultdict

def monitor_dns():
    """
    Monitor DNS requests for 20 seconds and return query statistics.
    """
    dns_queries = defaultdict(int)

    def process_packet(packet):
        """
        Process each packet to extract DNS queries.
        """
        try: 
            # Check if the packet has a DNS layer and is a query
            if packet.haslayer(DNS) and packet.haslayer(DNSQR):
                dns_layer = packet[DNS]

                # Process only DNS queries
                if dns_layer.qr == 0:
                    # Extract queried domain
                    query_name = packet[DNSQR].qname.decode('utf-8')
                    # Remove trailing dot
                    if query_name.endswith('.'):
                        query_name = query_name[:-1]

                    dns_queries[query_name] += 1

        except Exception as e:
            # Ignore malformed packets
            pass

    print("* Spying on DNS requests... (20 seconds)")

    try:
        # Capture DNS packets for 20 seconds
        sniff(filter="udp port 53", prn=process_packet, timeout=20, store=False)
    except PermissionError:
        print("Error: This script requires administrator privileges to capture network packets.")
        print("Please run as administrator or with elevated permissions.")
        sys.exit(1)
    except Exception as e:
        print(f"Error during packet capture: {e}")
        sys.exit(1)

    return dns_queries

def display_results(dns_queries):
    """
    Display the DNS query statistics.
    """
    if not dns_queries:
        print("* No DNS queries captured.")
    else:
        print("* Found DNS queries:")
        for domain, count in sorted(dns_queries.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {domain}: {count} times")

def main():
    """
    Main function to run the DNS monitoring script.
    """
    
    # Monitor DNS requests
    dns_queries = monitor_dns()
    
    # Display results
    display_results(dns_queries)

if __name__ == "__main__":
    main()