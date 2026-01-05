from scapy.all import IP, TCP, sr1
import sys
import argparse

def scan_port(target_ip, port, timeout=5):
    """
    Scan a single port on the target IP address.
    Returns True if the port is open, False if closed.
    """

    try:
        # Create a SYN Packet
        syn_packet = IP(dst=target_ip) / TCP(dport=port, flags='S')

        # Send the packet and wait for a response
        response = sr1(syn_packet, timeout=timeout, verbose=0)

        # Check if response is received and response is a SYN-ACK
        if response and response.haslayer(TCP):
            if response[TCP].flags == 0x12:
                return True
            
        return False
    
    except Exception as e:
        print(f"Error scanning port {port} on {target_ip}: {e}")
        return False
    
def scan_ports(target_ip, ports):
    """
    Scan multiple ports on the target IP address.
    Returns a list of open ports.
    """
    open_ports = []
    
    print(f"* Scanning {target_ip}...")

    for port in ports:
        if scan_port(target_ip, port):
            print(f"Port {port} is open.")
            open_ports.append(port)

    return sorted(open_ports)

def main():
    parser = argparse.ArgumentParser(description='Port scanner using Scapy')
    parser.add_argument('target_ip', help='Target IP address to scan')
    parser.add_argument('ports', nargs='*', type=int, help='Port(s) to scan (default: 1-1024)')
    parser.add_argument('--timeout', '-t', type=int, default=5, help='Timeout in seconds (default: 5)')
    
    args = parser.parse_args()

    try:
        # If no ports specified, scan all ports
        if not args.ports:
            ports_to_scan = list(range(1, 65536)) 
            print(f"* No ports specified, scanning all ports")
        else:
            ports_to_scan = args.ports

        open_ports = scan_ports(args.target_ip, args.ports)

        # Output results
        if open_ports:
            print("* Found open ports:")
            for port in open_ports:
                print(f"  - {port}")
        else:
            print("* No open ports.")

    except KeyboardInterrupt:
        print("\n* Scan interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()