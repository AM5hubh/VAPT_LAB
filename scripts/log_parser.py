import re
from datetime import datetime
from collections import Counter
import matplotlib.pyplot as plt

# Log format: [Timestamp] [Event Type] [Source IP] [Destination IP] [Message]

def parse_log_line(line):
    pattern = r'\[([^\]]+)\] \[([^\]]+)\] \[([^\]]+)\] \[([^\]]+)\] (.+)'
    match = re.match(pattern, line.strip())
    if match:
        timestamp_str, event_type, src_ip, dst_ip, message = match.groups()
        try:
            timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
            return {
                'timestamp': timestamp,
                'event_type': event_type,
                'src_ip': src_ip,
                'dst_ip': dst_ip,
                'message': message
            }
        except ValueError:
            return None
    return None

def load_logs(file_path):
    logs = []
    with open(file_path, 'r') as f:
        for line in f:
            parsed = parse_log_line(line)
            if parsed:
                logs.append(parsed)
    return logs

def filter_by_date_range(logs, start_date, end_date):
    return [log for log in logs if start_date <= log['timestamp'] <= end_date]

def search_by_ip(logs, ip):
    return [log for log in logs if log['src_ip'] == ip or log['dst_ip'] == ip]

def group_by_event_type(logs):
    return Counter(log['event_type'] for log in logs)

def display_logs(logs, highlight_threats=True):
    failed_logins = Counter()
    for log in logs:
        if log['event_type'] == 'Failed Login':
            key = (log['src_ip'], log['message'].split()[-1])  # IP and username
            failed_logins[key] += 1

    for log in logs:
        threat = ""
        if highlight_threats and log['event_type'] == 'Failed Login':
            key = (log['src_ip'], log['message'].split()[-1])
            if failed_logins[key] > 2:
                threat = " *** POTENTIAL BRUTE FORCE ATTACK ***"
        print(f"{log['timestamp']} | {log['event_type']} | {log['src_ip']} -> {log['dst_ip']} | {log['message']}{threat}")

def visualize_event_types(event_counts):
    types = list(event_counts.keys())
    counts = list(event_counts.values())
    plt.bar(types, counts)
    plt.xlabel('Event Type')
    plt.ylabel('Count')
    plt.title('Logs per Event Type')
    plt.xticks(rotation=45)
    plt.show()

# Main
if __name__ == "__main__":
    log_file = '../data/logs.txt'
    logs = load_logs(log_file)
    print(f"Loaded {len(logs)} logs")

    print("All logs:")
    display_logs(logs)
    print()

    # Filter by date
    start = datetime(2023, 10, 1)
    end = datetime(2023, 10, 1, 23, 59, 59)
    filtered = filter_by_date_range(logs, start, end)
    print("Logs on 2023-10-01:")
    display_logs(filtered)
    print()

    # Search by IP
    ip_logs = search_by_ip(logs, '192.168.1.20')
    print("Logs from/to 192.168.1.20:")
    display_logs(ip_logs)
    print()

    # Group by event type
    event_counts = group_by_event_type(logs)
    print("Event type counts:")
    for event, count in event_counts.items():
        print(f"{event}: {count}")
    print()

    # Visualize
    # visualize_event_types(event_counts)  # Commented out for terminal testing