import re
from datetime import datetime, timedelta
from collections import Counter, defaultdict

# Whitelist IPs
whitelist = set(['192.168.1.1'])  # Example whitelist

def parse_firewall_log_line(line):
    pattern = r'\[([^\]]+)\] \[([^\]]+)\] \[([^\]]+)\] \[([^\]]+)\] \[([^\]]+)\] \[([^\]]+)\]'
    match = re.match(pattern, line.strip())
    if match:
        timestamp_str, src_ip, dst_ip, port, action, reason = match.groups()
        try:
            timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
            return {
                'timestamp': timestamp,
                'src_ip': src_ip,
                'dst_ip': dst_ip,
                'port': int(port),
                'action': action,
                'reason': reason
            }
        except ValueError:
            return None
    return None

def load_firewall_logs(file_path):
    logs = []
    with open(file_path, 'r') as f:
        for line in f:
            parsed = parse_firewall_log_line(line)
            if parsed and parsed['src_ip'] not in whitelist:
                logs.append(parsed)
    return logs

def flag_suspicious_ips(logs, time_window_minutes=10, deny_threshold=3):
    suspicious = []
    deny_logs = [log for log in logs if log['action'] == 'Deny']
    deny_logs.sort(key=lambda x: x['timestamp'])
    
    for i, log in enumerate(deny_logs):
        start_time = log['timestamp']
        end_time = start_time + timedelta(minutes=time_window_minutes)
        count = 1
        for j in range(i+1, len(deny_logs)):
            if deny_logs[j]['timestamp'] > end_time:
                break
            if deny_logs[j]['src_ip'] == log['src_ip']:
                count += 1
        if count >= deny_threshold:
            suspicious.append((log['src_ip'], count, start_time))
    return list(set(suspicious))  # Unique

def identify_high_traffic_ports(logs, threshold=3):
    port_counts = Counter(log['port'] for log in logs)
    return {port: count for port, count in port_counts.items() if count >= threshold}

def correlate_with_server_logs(firewall_logs, server_log_file):
    # Simple correlation: check if denied IPs have failed logins in server logs
    denied_ips = set(log['src_ip'] for log in firewall_logs if log['action'] == 'Deny')
    
    server_logs = []
    with open(server_log_file, 'r') as f:
        for line in f:
            if 'Failed Login' in line:
                # Extract IP from server log (assuming format has IP)
                ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                if ip_match:
                    server_logs.append(ip_match.group(1))
    
    correlated = denied_ips.intersection(set(server_logs))
    return correlated

def generate_summary_report(logs, suspicious_ips, high_ports, correlated_ips):
    print("Firewall Log Analysis Summary Report")
    print("=" * 50)
    
    print(f"Total logs analyzed: {len(logs)}")
    
    print("\nSuspicious IPs (high denies in short time):")
    for ip, count, time in suspicious_ips:
        print(f"  {ip}: {count} denies around {time}")
    
    print("\nHigh Traffic Ports:")
    for port, count in high_ports.items():
        print(f"  Port {port}: {count} accesses")
    
    print("\nPotential Security Concerns:")
    if suspicious_ips:
        print("  - Possible port scanning or brute force attempts from flagged IPs.")
    if high_ports:
        print("  - High traffic on certain ports may indicate targeted attacks.")
    if correlated_ips:
        print(f"  - Correlated IPs with server failed logins: {list(correlated_ips)}")
        print("    These IPs are attempting both firewall breaches and login attacks.")
    
    if not suspicious_ips and not high_ports:
        print("  - No major concerns detected.")

# Main
if __name__ == "__main__":
    firewall_log_file = '../data/firewall_logs.txt'
    server_log_file = '../data/logs.txt'
    
    logs = load_firewall_logs(firewall_log_file)
    print(f"Loaded {len(logs)} firewall logs (excluding whitelisted IPs)")
    
    suspicious_ips = flag_suspicious_ips(logs)
    high_ports = identify_high_traffic_ports(logs)
    correlated_ips = correlate_with_server_logs(logs, server_log_file)
    
    generate_summary_report(logs, suspicious_ips, high_ports, correlated_ips)