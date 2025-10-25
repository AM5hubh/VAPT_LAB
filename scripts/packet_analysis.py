from scapy.all import *
import collections
import re

# Path to PCAP file
pcap_file = '../data/capture.pcap'

# Load packets
packets = rdpcap(pcap_file)

# Dictionaries for analysis
protocol_count = collections.Counter()
ip_count = collections.Counter()
port_count = collections.Counter()
traffic_patterns = {}

# For reassembly
streams = {}

# Function to detect sensitive info
def detect_sensitive(payload):
    patterns = [
        r'password\s*=\s*[\w]+',
        r'passwd\s*=\s*[\w]+',
        r'login\s*=\s*[\w]+',
        r'user\s*=\s*[\w]+'
    ]
    for pattern in patterns:
        matches = re.findall(pattern, str(payload), re.IGNORECASE)
        if matches:
            return matches
    return []

# Analyze packets
for pkt in packets:
    # Protocol count
    if IP in pkt:
        protocol_count[pkt[IP].proto] += 1
        src_ip = pkt[IP].src
        dst_ip = pkt[IP].dst
        ip_count[src_ip] += 1
        ip_count[dst_ip] += 1
        
        # Ports
        if TCP in pkt:
            port_count[pkt[TCP].sport] += 1
            port_count[pkt[TCP].dport] += 1
        elif UDP in pkt:
            port_count[pkt[UDP].sport] += 1
            port_count[pkt[UDP].dport] += 1
        
        # Traffic patterns
        key = f"{src_ip} -> {dst_ip}"
        if key not in traffic_patterns:
            traffic_patterns[key] = 0
        traffic_patterns[key] += 1
        
        # Reassembly attempt (simple TCP stream)
        if TCP in pkt and pkt[TCP].payload:
            stream_key = (src_ip, pkt[TCP].sport, dst_ip, pkt[TCP].dport)
            if stream_key not in streams:
                streams[stream_key] = b''
            streams[stream_key] += bytes(pkt[TCP].payload)
            
            # Check for sensitive info
            sensitive = detect_sensitive(pkt[TCP].payload)
            if sensitive:
                print(f"Sensitive info found in packet from {src_ip}:{pkt[TCP].sport} to {dst_ip}:{pkt[TCP].dport}: {sensitive}")

# Display summaries
print("Protocol Statistics:")
for proto, count in protocol_count.most_common():
    proto_name = {6: 'TCP', 17: 'UDP', 1: 'ICMP'}.get(proto, f'Proto {proto}')
    print(f"{proto_name}: {count}")

print("\nTop IPs by traffic:")
for ip, count in ip_count.most_common(5):
    print(f"{ip}: {count} packets")

print("\nTop Ports:")
for port, count in port_count.most_common(5):
    print(f"Port {port}: {count}")

print("\nTraffic Patterns (Top 5):")
for pattern, count in sorted(traffic_patterns.items(), key=lambda x: x[1], reverse=True)[:5]:
    print(f"{pattern}: {count} packets")

print("\nReassembled Streams (first 5):")
for i, (key, data) in enumerate(list(streams.items())[:5]):
    print(f"Stream {i+1}: {key} - Data length: {len(data)} bytes")
    if len(data) < 200:
        print(f"Data: {data.decode('utf-8', errors='ignore')}")

print("\nAnalysis complete.")