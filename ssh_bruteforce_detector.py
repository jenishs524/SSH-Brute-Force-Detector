#!/usr/bin/env python3
import re
import os
import sys
from collections import Counter

# Default log file paths to check
LOG_PATHS = ["/var/log/auth.log", "/var/log/secure"]
FAIL_THRESHOLD = 5

def parse_log(log_file):
    """Extract IPs from failed SSH login attempts."""
    if not os.path.exists(log_file):
        print(f"[!] Log file not found: {log_file}")
        return Counter()

    failed_ips = []
    patterns = [
        r'Failed password for .* from (\d+\.\d+\.\d+\.\d+)',
        r'Invalid user .* from (\d+\.\d+\.\d+\.\d+)',
        r'authentication failure.*rhost=(\d+\.\d+\.\d+\.\d+)'
    ]

    with open(log_file, 'r', errors='ignore') as f:
        for line in f:
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    ip = match.group(1)
                    failed_ips.append(ip)
                    break
    return Counter(failed_ips)

def generate_sample_log():
    """Create a sample log file with fake failed SSH attempts."""
    sample_log = "sample_auth.log"
    sample_lines = [
        "Jun 27 10:00:01 kali sshd[1234]: Failed password for invalid user admin from 192.168.1.100 port 12345",
        "Jun 27 10:00:05 kali sshd[1235]: Failed password for root from 192.168.1.100 port 12346",
        "Jun 27 10:00:10 kali sshd[1236]: Failed password for user from 10.0.0.5 port 54321",
        "Jun 27 10:00:15 kali sshd[1237]: Failed password for invalid user test from 192.168.1.100 port 12347",
        "Jun 27 10:00:20 kali sshd[1238]: Failed password for jenishkali from 203.0.113.1 port 2222",
        "Jun 27 10:00:25 kali sshd[1239]: Failed password for invalid user guest from 192.168.1.100 port 12348",
        "Jun 27 10:00:30 kali sshd[1240]: Failed password for root from 10.0.0.5 port 54322",
        "Jun 27 10:00:35 kali sshd[1241]: Failed password for jenishkali from 203.0.113.1 port 2223",
        "Jun 27 10:00:40 kali sshd[1242]: Failed password for invalid user admin from 192.168.1.100 port 12349",
        "Jun 27 10:00:45 kali sshd[1243]: Failed password for user from 10.0.0.5 port 54323",
        "Jun 27 10:00:50 kali sshd[1244]: Failed password for root from 192.168.1.100 port 12350",
    ]
    with open(sample_log, 'w') as f:
        f.write("\n".join(sample_lines))
    return sample_log

def main():
    print("=" * 60)
    print("  SSH BRUTE FORCE DETECTOR")
    print("=" * 60)

    # Determine log file
    log_file = None
    if len(sys.argv) > 1:
        log_file = sys.argv[1]
    else:
        for path in LOG_PATHS:
            if os.path.exists(path):
                log_file = path
                break
        if not log_file:
            print("[*] No existing log file found. Generating a sample log...")
            log_file = generate_sample_log()
            print(f"[*] Using sample log: {log_file}")

    print(f"[*] Analyzing log: {log_file}")
    print(f"[*] Threshold: {FAIL_THRESHOLD} failed attempts")

    ip_counts = parse_log(log_file)
    if not ip_counts:
        print("[!] No failed SSH login attempts found.")
        return

    print(f"\n[+] Total unique IPs with failures: {len(ip_counts)}")
    print("[+] Top offending IPs (sorted by count):")
    for ip, count in ip_counts.most_common(10):
        status = "⚠️  ALERT" if count >= FAIL_THRESHOLD else "    "
        print(f"  {status} {ip}: {count} failures")

    # Save report
    import datetime
    report_file = f"ssh_bruteforce_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(report_file, 'w') as f:
        f.write("SSH Brute Force Report\n")
        f.write(f"Log file: {log_file}\n")
        f.write(f"Threshold: {FAIL_THRESHOLD}\n\n")
        for ip, count in ip_counts.most_common():
            f.write(f"{ip}: {count}\n")
    print(f"\n💾 Full report saved to: {report_file}")

if __name__ == "__main__":
    main()