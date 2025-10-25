from scapy.all import *
import json
import csv

# Path to PCAP file (replace with your file)
pcap_file = '../data/capture.pcap'  # Assume you have a PCAP file

# Load packets
packets = rdpcap(pcap_file)

# Dictionaries to store device info
devices = {}

# Function to infer OS from TTL (rough estimate)
def infer_os(ttl):
    if ttl <= 64:
        return 'Linux/Unix'
    elif ttl <= 128:
        return 'Windows'
    else:
        return 'Unknown'

# Function to infer relation based on ports
def infer_relation(ports):
    server_ports = {80, 443, 22, 21, 25, 53, 3389}  # Common server ports
    if any(port in server_ports for port in ports):
        return 'Server'
    elif 68 in ports or 5353 in ports:  # DHCP, mDNS
        return 'Client'
    else:
        return 'Unknown'

# Analyze packets
for pkt in packets:
    if IP in pkt:
        ip = pkt[IP].src
        if ip not in devices:
            devices[ip] = {
                'device_name': 'Unknown',  # Would need DHCP/DNS parsing for real names
                'ip_address': ip,
                'active_ports': set(),
                'os': 'Unknown',
                'relation': 'Unknown'
            }
        
        # Get TTL for OS inference
        if devices[ip]['os'] == 'Unknown':
            devices[ip]['os'] = infer_os(pkt[IP].ttl)
        
        # Get ports
        if TCP in pkt:
            devices[ip]['active_ports'].add(pkt[TCP].sport)
            devices[ip]['active_ports'].add(pkt[TCP].dport)
        elif UDP in pkt:
            devices[ip]['active_ports'].add(pkt[UDP].sport)
            devices[ip]['active_ports'].add(pkt[UDP].dport)
        
        # For device name, check if DHCP or DNS
        if DHCP in pkt:
            if 'hostname' in pkt[DHCP].options:
                devices[ip]['device_name'] = pkt[DHCP].options['hostname']
        elif DNS in pkt and pkt[DNS].qd:
            devices[ip]['device_name'] = pkt[DNS].qd.qname.decode().rstrip('.')

# Infer relations
for ip, info in devices.items():
    info['active_ports'] = list(info['active_ports'])
    info['relation'] = infer_relation(info['active_ports'])

# Display results
for ip, info in devices.items():
    print(f"Device: {info['device_name']}")
    print(f"IP: {info['ip_address']}")
    print(f"Active Ports: {info['active_ports']}")
    print(f"OS: {info['os']}")
    print(f"Relation: {info['relation']}")
    print('---')

# Save to JSON
with open('../data/network_devices.json', 'w') as f:
    json.dump(devices, f, indent=4)

# Save to CSV
with open('../data/network_devices.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['Device Name', 'IP Address', 'Active Ports', 'OS', 'Relation'])
    for ip, info in devices.items():
        writer.writerow([
            info['device_name'],
            info['ip_address'],
            ', '.join(map(str, info['active_ports'])),
            info['os'],
            info['relation']
        ])

print('Analysis complete. Results saved to network_devices.json and network_devices.csv')