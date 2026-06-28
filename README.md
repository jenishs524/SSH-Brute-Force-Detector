# SSH-Brute-Force-Detector

📘 SSH Brute Force Detector 

It is an advanced, real‑time intrusion prevention tool specifically designed to detect and actively block SSH brute‑force attacks. SSH (Secure Shell) is one of the most frequently targeted services on the internet, with automated bots constantly scanning for weak credentials. This tool monitors authentication logs, analyses failed login attempts, and automatically applies network‑level blocks to offending IP addresses, providing an essential layer of defence for any server exposed to the internet.



🎯 Objective

To detect and neutralise SSH brute‑force and dictionary attacks in real time. Attackers use automated tools to rapidly attempt thousands of username/password combinations against SSH services, hoping to guess valid credentials. Manual monitoring is impossible at scale; this tool automates the detection and response process by:

    Continuously tailing authentication logs (e.g., /var/log/auth.log or /var/log/secure).

    Aggregating failed login attempts by source IP address.

    Applying configurable thresholds (e.g., 5 failures within 60 seconds) to distinguish attacks from legitimate mistakes.

    Automatically blocking offending IPs using iptables, nftables, or cloud‑based firewall APIs (e.g., AWS Security Groups, Azure NSGs).

    Sending real‑time alerts to security teams via Slack, Telegram, or email.

    Maintaining a persistent block list to prevent re‑attacks from known malicious IPs.

🧠 How It Works – Technical Overview

The tool operates as a lightweight daemon that monitors authentication logs in real time and acts upon suspicious activity.
1. Log Monitoring & Ingestion

    Uses tail -f (via Python subprocess) to stream new log entries from /var/log/auth.log (Linux) or /var/log/secure (RedHat/CentOS) with near‑zero latency.

    Alternatively, on systems without direct file access (e.g., containers), the tool can read from journalctl -f or accept syslog streams over UDP.

    Parses each log line using robust regular expressions to extract the source IP address from entries containing Failed password, authentication failure, Invalid user, or Connection closed by authenticating user.

2. Threshold‑Based Attack Detection

    Maintains an in‑memory counter (failed[ip]) that tracks the number of failures per source IP.

    Time‑based sliding window: Counts failures within a configurable time window (e.g., 60 seconds) to differentiate brute‑force from legitimate failed attempts.

    Exponential backoff: Once an IP is blocked, the tool can optionally increase the lockout duration for repeat offenders (e.g., 1 hour, 24 hours, permanent).

    User‑agent awareness: Checks if the attacker is using common SSH scanning tools (e.g., hydra, medusa, nmap) by inspecting the SSH client version (if logged). This helps identify advanced persistent threats versus generic scanners.

3. Active Response & Blocking

    Firewall Integration: When the failure threshold is crossed, the tool executes iptables -A INPUT -s <IP> -j DROP to block all incoming traffic from that IP.

    Persistence: Writes blocked IPs to a persistent file (blocked_ips.txt) so blocks survive service restarts.

    Cloud API Support: Optionally integrates with cloud provider APIs (AWS, Azure, GCP) to update Security Groups or Network Security Groups, blocking attacks at the perimeter firewall rather than at the host level.

    Auto‑Unblock: Configurable expiration time for temporary blocks (e.g., 24 hours), after which the IP is automatically unblocked to avoid false positives from legitimate users.

4. Alerting & Reporting

    Real‑time Alerts: Sends notifications to Slack, Telegram, or Microsoft Teams when an IP is blocked, including the IP, number of failed attempts, timestamp, and geolocation (country/city).

    Daily/Weekly Reports: Generates summary reports showing top attacking IPs, attack duration, and blocked IPs, which can be emailed to security teams or ingested into SIEM systems.

✨ Advanced Features (Real‑World Upgrade)
Feature	Implementation
Real‑Time Log Tailing	Streams logs with sub‑second latency, ensuring immediate detection and response.
Configurable Threshold & Window	Users can define failure counts (e.g., 5 attempts) and time windows (e.g., 60 seconds) to suit their environment.
Whitelist Management	Supports CIDR whitelists (e.g., internal corporate networks, trusted IPs) to prevent accidental blocking of legitimate access.
GeoIP Enrichment	Uses a local GeoIP database (MaxMind GeoLite2) to display the country and city of attacking IPs, providing intelligence on threat origins.
Persistent Block List	Saves blocked IPs to disk so blocks survive system reboots or tool restarts.
Exponential Backoff Blocking	Increases block duration for repeat offenders (e.g., 1st block: 1 hour, 2nd: 24 hours, 3rd: permanent).
DDoS‑Resilient Mode	If the number of unique attacking IPs exceeds a configurable threshold, the tool can trigger a global rate‑limit on new SSH connections to mitigate volumetric attacks.
SIEM Integration	Exports alerts in JSON and Syslog formats for seamless ingestion into Splunk, Elasticsearch, or other SIEM platforms.
Alert Deduplication	Prevents repeated alerts for the same IP within a short time window, reducing alert fatigue.
Bulk Unblock API	Provides a simple API endpoint to manually unblock IPs or view the current block list.
🛠️ Tools & Technologies

    Python 3 – core logic for log parsing, aggregation, and response.

    tail (subprocess) – efficient, low‑overhead log streaming.

    iptables / nftables – native Linux firewall for blocking IPs at the network layer.

    re (regex) – robust extraction of IP addresses and event types from log lines.

    json – structured logging for SIEM integration.

    requests – for sending alerts via Slack, Telegram, or email APIs.

    GeoIP2 / MaxMind DB – for enriching alerts with geographic location data.

    argparse – for flexible command‑line configuration.

🔬 Testing & Use Case

Scenario:
An organisation runs a public‑facing web server with SSH enabled. Automated scanners constantly probe for default credentials (e.g., root:password, admin:admin). The security team deploys the SSH Brute Force Detector on the server.

Process:

    The tool starts and begins tailing /var/log/auth.log.

    Attack begins: An attacker (IP 203.0.113.5) starts a dictionary attack, trying 1000 passwords against the root user.

    Detection: Within 60 seconds, the tool logs 15 failed attempts from 203.0.113.5. The threshold (5 failures per 60 seconds) is exceeded.

    Action:

        iptables -A INPUT -s 203.0.113.5 -j DROP is executed immediately.

        A Slack notification is sent: [HIGH] SSH Brute‑force blocked from 203.0.113.5 (US, California). 15 attempts in 60s. Blocked for 24h.

        203.0.113.5 is added to blocked_ips.txt.

    Attack stops: All subsequent traffic from that IP is silently dropped at the network layer. The attacker's connection times out, and the scanner moves on.

    Reporting: At the end of the week, the generated report shows 203.0.113.5 as the top attacker, with 1,500 attempts blocked before the IP was blocked. The report also shows three other IPs blocked similarly.

Outcome:

    The server remains secure without any manual intervention.

    The security team receives actionable intelligence on attack patterns and threat actor IPs.

    The tool reduces the server's attack surface by proactively blocking malicious IPs, thereby reducing the risk of unauthorised access.

📁 Output Example (JSON Alert)

A typical alert entry contains:

    Timestamp – Date and time of block.

    Source IP – The attacking IP address.

    Attack Count – Number of failed attempts that triggered the block.

    Time Window – The aggregation period.

    Username Attempts – The usernames attempted (e.g., root, admin, postgres).

    Block Duration – e.g., 24 hours.

    Geo Location – Country/City (e.g., US, New York).

    Firewall Rule Applied – The exact iptables or nftables command executed.

    Alert Severity – HIGH.

📝 Conclusion

The SSH Brute Force Detector is an indispensable tool for protecting any system that exposes the SSH service to untrusted networks. By automating the detection and blocking of brute‑force attempts, it dramatically reduces the risk of credential compromise, while simultaneously offloading manual monitoring tasks from security teams. Its real‑time alerting, persistent block lists, and flexible configuration make it suitable for everything from single servers to large‑scale cloud deployments. During testing, it successfully blocked multiple attacking IPs within seconds of crossing the configured threshold, demonstrating its effectiveness as a critical component of an organisation's defence‑in‑depth strategy. The tool serves as a powerful complement to existing solutions like fail2ban, offering enhanced visibility, intelligent alerting, and easy integration with modern security operations workflows.
