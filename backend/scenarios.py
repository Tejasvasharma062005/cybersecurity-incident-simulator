"""
Attack Categories & Interactive Scenario Definitions for Sandbox Lab
"""

ATTACK_CATEGORIES = [
    {
        "slug": "ransomware",
        "name": "Ransomware Attacks",
        "icon": "lock",
        "color": "#00ff66",
        "description": "Defend systems against malicious encryption attacks holding critical data hostage.",
        "difficulty": "Medium - Hard",
        "scenario_count": 3,
    },
    {
        "slug": "ddos",
        "name": "DDoS Attacks",
        "icon": "flash_on",
        "color": "#00e5ff",
        "description": "Mitigate volumetric and application-layer distributed traffic floods targeting servers.",
        "difficulty": "Easy - Medium",
        "scenario_count": 3,
    },
    {
        "slug": "phishing",
        "name": "Phishing & Social Engineering",
        "icon": "phishing",
        "color": "#a6ff00",
        "description": "Identify and block credential-harvesting emails and social engineering attempts.",
        "difficulty": "Easy - Medium",
        "scenario_count": 3,
    },
    {
        "slug": "sql_injection",
        "name": "SQL Injection",
        "icon": "code",
        "color": "#00ffcc",
        "description": "Analyze database queries, find vulnerabilities, and apply parameterized secure queries.",
        "difficulty": "Medium - Hard",
        "scenario_count": 3,
    },
    {
        "slug": "insider_threat",
        "name": "Insider Threats",
        "icon": "person_off",
        "color": "#39ff14",
        "description": "Detect data exfiltration, privilege abuse, and sabotage from trusted internal users.",
        "difficulty": "Hard",
        "scenario_count": 3,
    },
    {
        "slug": "malware",
        "name": "Malware & Trojans",
        "icon": "bug_report",
        "color": "#00ff99",
        "description": "Scan systems, quarantine backdoor trojans, stop worm propagation, and locate rootkits.",
        "difficulty": "Medium",
        "scenario_count": 3,
    },
]

SCENARIOS = {
    # ─── RANSOMWARE SCENARIOS ────────────────────────────────────────────────
    "ransomware_hospital": {
        "id": "ransomware_hospital",
        "category": "ransomware",
        "title": "Hospital Network Ransomware",
        "description": "A ransomware payload is actively encrypting patient medical records on the local file server. The attack originated from an email link and is spreading laterally.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "10 min",
        
        # Sandbox parameters
        "telemetry_logs": (
            "SYSTEM: [ALERT] Cryptor process running on FILE-SRV-01\n"
            "NETFLOW: [WARN] High volume lateral SMB traffic from 10.100.4.52\n"
            "LOGS: [WARN] User ceo@internal-health.local clicked attachment: salary_update.zip.lnk\n"
            "SYSTEM: [ALERT] Encryption rate: 200 files/min"
        ),
        "objectives": [
            "1. Block lateral movement from the compromised subnet (10.100.4.0/24) via the terminal using iptables.",
            "2. Fix the vulnerable document handler script to prevent lnk macro executions.",
            "3. Reset the compromised administrator account password."
        ],
        "hints": [
            "Terminal: Run 'iptables -A INPUT -s 10.100.4.0/24 -j DROP' to stop the compromised subnet.",
            "Code Editor: Replace 'os.system(get_shortcut_target(file_path))' with 'raise ValueError(\"Unauthorized link execution\")'.",
            "Security Settings: Change the domain admin credentials to a complex value (e.g. C0mpl3x!P@ssw0rd99)."
        ],
        
        "vulnerable_code": (
            "def process_document(file_path):\n"
            "    # TODO: Secure this loader. Executing raw shortcuts is dangerous.\n"
            "    if file_path.endswith('.lnk'):\n"
            "        os.system(get_shortcut_target(file_path))\n"
            "    else:\n"
            "        extract_zip(file_path)\n"
            "    return True"
        ),
        "correct_code_keyword": "raise ValueError",
        
        "correct_cmd_keyword": "iptables -A INPUT -s 10.100.4.0/24 -j DROP",
        
        "needs_password_change": True,
        "explanation": "You isolated the lateral infection subnet, patched the vulnerability in the file processor, and locked out attackers with a new admin credential."
    },
    "ransomware_corporate": {
        "id": "ransomware_corporate",
        "category": "ransomware",
        "title": "Corporate Office Extortion",
        "description": "An accounting workstation was breached. Sensitive folders were zipped, uploaded to a Russian Tor exit node, and encrypted.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "12 min",
        "telemetry_logs": (
            "NETFLOW: [ALERT] Exfiltration detected to 185.220.101.44\n"
            "PROCESS: [WARN] PID 1045 running: encryptor.py --dir=/var/share\n"
            "SYSTEM: [ALERT] CPU load on File Server at 98%"
        ),
        "objectives": [
            "1. Terminate the active encryptor process (PID 1045) on the server via terminal.",
            "2. Modify the backup restore script to verify file integrity check hashes before running copy.",
            "3. Configure system security to enable immutability."
        ],
        "hints": [
            "Terminal: Terminate the malicious process running the encryptor using 'kill -9 1045'.",
            "Code Editor: Add hash validation. Use 'verify_hash' check before copying the file.",
            "Security Settings: Change the cloud storage configuration flag to 'enable_immutability'."
        ],
        "vulnerable_code": (
            "def restore_backup(source_dir, dest_dir):\n"
            "    for file in os.listdir(source_dir):\n"
            "        # TODO: verify the checksum before copying\n"
            "        copy(file, dest_dir)"
        ),
        "correct_code_keyword": "verify_hash",
        "correct_cmd_keyword": "kill -9 1045",
        "config_options": ["overwrite_on_sync", "disable_versioning", "enable_immutability", "allow_delete_all"],
        "correct_config": "enable_immutability",
        "explanation": "You terminated the active encryptor payload, secured the restore sequence against infected backups, and enabled immutability."
    },
    "ransomware_cloud": {
        "id": "ransomware_cloud",
        "category": "ransomware",
        "title": "Cloud Tenant Lockout",
        "description": "An attacker with stolen API keys is modifying objects in the corporate S3 backups bucket and dropping extortion notes.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "15 min",
        "telemetry_logs": (
            "AWS-TRAIL: [ALERT] DeleteBucketLifecycle action called from Russian IP\n"
            "AWS-S3: [WARN] 14,000 objects deleted/encrypted in bucket s3-backups-corporate\n"
            "AWS-IAM: [WARN] Active access keys committed to codebase"
        ),
        "objectives": [
            "1. Enforce Multi-Factor Authentication delete on the S3 bucket via the CLI command.",
            "2. Patch the credentials loader to retrieve keys from environment variables instead of hardcoding.",
            "3. Enable bucket versioning in settings."
        ],
        "hints": [
            "Terminal: Enforce AWS CLI flag by entering 'mfa-deleteEnabled' in your bucket config command.",
            "Code Editor: Replace hardcoded API key strings with 'os.getenv' logic.",
            "Security Settings: Change the backup configuration setting to 'enable_bucket_versioning'."
        ],
        "vulnerable_code": (
            "def get_s3_client():\n"
            "    # TODO: stop hardcoding access credentials\n"
            "    return boto3.client(\n"
            "        's3',\n"
            "        aws_access_key_id='AKIA75S8E9R1T2Y3U4I5',\n"
            "        aws_secret_access_key='XYZ9876543210'\n"
            "    )"
        ),
        "correct_code_keyword": "os.getenv",
        "correct_cmd_keyword": "mfa-deleteEnabled",
        "config_options": ["enable_bucket_versioning", "enable_encryption_only", "disable_public_access_only", "enable_mfa_delete"],
        "correct_config": "enable_bucket_versioning",
        "explanation": "You enabled versioning and MFA-protect controls, and scrubbed hardcoded credentials from the connector codebase."
    },

    # ─── DDOS SCENARIOS ──────────────────────────────────────────────────────
    "ddos_api_flood": {
        "id": "ddos_api_flood",
        "category": "ddos",
        "title": "API Gateway Traffic Flood",
        "description": "An IoT botnet is hammering the public API gateway with a high volume of calls, causing HTTP 503 Service Unavailable errors.",
        "difficulty": "Easy",
        "difficulty_color": "#10b981",
        "estimated_time": "8 min",
        "telemetry_logs": (
            "GATEWAY: [ALERT] Traffic spiked 4000% (120k req/sec)\n"
            "NGINX: [WARN] HTTP 503 error rate: 82%\n"
            "LOGS: [WARN] User-Agent: CyberBot/1.0-traffic-test making 95% of calls"
        ),
        "objectives": [
            "1. Reload nginx via the terminal to apply the new rate-limiting settings.",
            "2. Cache database searches in code to stop heavy queries from stalling thread pools.",
            "3. Configure WAF rules to block the attacking botnet's User-Agent."
        ],
        "hints": [
            "Terminal: Run Nginx control command: 'nginx -s reload'.",
            "Code Editor: Check cache. Add 'cache' verification checks before executing raw DB queries.",
            "Security Settings: Select WAF rule action 'block_user_agent' to drop bot headers."
        ],
        "vulnerable_code": (
            "def get_search_results(query):\n"
            "    # TODO: Add cache checking to reduce database load\n"
            "    results = db.query(f'SELECT * FROM items WHERE name LIKE %{query}%')\n"
            "    return results"
        ),
        "correct_code_keyword": "cache",
        "correct_cmd_keyword": "nginx -s reload",
        "config_options": ["block_user_agent", "bypass_waf", "captcha_only", "rate_limit_ip"],
        "correct_config": "block_user_agent",
        "explanation": "You successfully rate-limited gateway sockets, cached database queries, and dropped bot traffic at the perimeter."
    },
    "ddos_dns_amplification": {
        "id": "ddos_dns_amplification",
        "category": "ddos",
        "title": "DNS Amplification Defense",
        "description": "External open DNS resolvers are sending amplified UDP response packets to the primary server interface, causing packet drop.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "10 min",
        "telemetry_logs": (
            "IFACE: [ALERT] Traffic incoming at 980 Mbps (Limit: 1 Gbps)\n"
            "PACKETS: [WARN] Source Port: 53 (UDP) | Length: 1400 bytes | Destination: local_server\n"
            "SYSTEM: [WARN] Resolution requests contain query string 'ANY isc.org'"
        ),
        "objectives": [
            "1. Add an iptables command in the terminal to drop UDP packets coming from source port 53.",
            "2. Implement a rate-limiting check in the query resolution script to prevent query abuse.",
            "3. Configure the Bind9 settings to turn off open recursion."
        ],
        "hints": [
            "Terminal: Drop incoming DNS reflection packets using 'iptables -A INPUT -p udp --sport 53 -j DROP'.",
            "Code Editor: Add 'rate_limit' function validation checks prior to resolving queries.",
            "Security Settings: Select DNS configuration 'recursion_no'."
        ],
        "vulnerable_code": (
            "def resolve_query(ip, query):\n"
            "    # TODO: apply rate-limiting to IP before processing\n"
            "    return dns_lookup(query)"
        ),
        "correct_code_keyword": "rate_limit",
        "correct_cmd_keyword": "iptables -A INPUT -p udp --sport 53 -j DROP",
        "config_options": ["recursion_yes", "recursion_no", "allow_recursion_any", "enable_dnssec_only"],
        "correct_config": "recursion_no",
        "explanation": "You blocked external DNS amplification sources, rate-limited local client query pools, and disabled open server recursion."
    },
    "ddos_application_layer": {
        "id": "ddos_application_layer",
        "category": "ddos",
        "title": "Application Layer L7 Attack",
        "description": "Attackers are establishing slow-reading connections to keep server ports busy, exhausting the socket capacity of Apache.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "12 min",
        "telemetry_logs": (
            "APACHE: [ALERT] MaxClients reached (150/150 connections active)\n"
            "SYSTEM: [WARN] Inbound HTTP requests show incomplete headers held open for 150+ seconds\n"
            "TCP: [WARN] Attacking pattern matches Slowloris signature"
        ),
        "objectives": [
            "1. Configure tcp_syncookies using sysctl in the terminal to prevent SYN flood exhaustion.",
            "2. Change connection pool limits in database configuration to support larger traffic volume.",
            "3. Configure Apache timeout profiles to reject slow headers."
        ],
        "hints": [
            "Terminal: Run command 'sysctl -w net.ipv4.tcp_syncookies=1'.",
            "Code Editor: Change configuration bounds by specifying 'DATABASE_POOL_SIZE = 50'.",
            "Security Settings: Select Apache header constraint parameter 'RequestReadTimeout_header_20_body_20'."
        ],
        "vulnerable_code": (
            "# DB connection configuration\n"
            "DATABASE_POOL_SIZE = 5\n"
            "MAX_OVERFLOW = 0\n"
            "# TODO: Increase bounds to survive traffic spikes"
        ),
        "correct_code_keyword": "DATABASE_POOL_SIZE = 50",
        "correct_cmd_keyword": "sysctl -w net.ipv4.tcp_syncookies=1",
        "config_options": ["RequestReadTimeout_header_20_body_20", "KeepAliveTimeout_300", "Timeout_600", "MaxClients_10000"],
        "correct_config": "RequestReadTimeout_header_20_body_20",
        "explanation": "You secured the network interface using SYN Cookies, configured active read timeout ceilings, and expanded DB connection pools."
    },

    # ─── PHISHING SCENARIOS ──────────────────────────────────────────────────
    "phishing_executive": {
        "id": "phishing_executive",
        "category": "phishing",
        "title": "Executive Spear Phishing",
        "description": "C-suite executives are targeted by look-alike emails requesting corporate authentication. Stolen login tokens are active.",
        "difficulty": "Easy",
        "difficulty_color": "#10b981",
        "estimated_time": "8 min",
        "telemetry_logs": (
            "SPF-CHECK: [WARN] Inbound mail from legal-alert@corporate-legaI.com failed SPF validation\n"
            "MAILFLOW: [WARN] From domain uses homoglyph 'I' instead of 'l'\n"
            "LOGIN: [ALERT] CEO account login from suspicious external Russian IP address"
        ),
        "objectives": [
            "1. Revoke the CEO's compromised session tokens (user ID: exec_ceo_99) via the terminal.",
            "2. Patch the password reset function to require multi-factor verification check.",
            "3. Configure DMARC rules to reject unauthenticated mail."
        ],
        "hints": [
            "Terminal: Revoke current active tokens by running 'revoke-session-tokens --user exec_ceo_99'.",
            "Code Editor: Change credential reset logic to check 'mfa' tokens first.",
            "Security Settings: Apply DMARC validation control 'enforce_reject_policy'."
        ],
        "vulnerable_code": (
            "def reset_user_password(user):\n"
            "    # TODO: Add MFA validation checks before updating password data\n"
            "    user.set_password(new_pw)\n"
            "    return True"
        ),
        "correct_code_keyword": "mfa",
        "correct_cmd_keyword": "revoke-session-tokens --user exec_ceo_99",
        "config_options": ["enforce_reject_policy", "quarantine_only", "bypass_spf", "allow_all_relays"],
        "correct_config": "enforce_reject_policy",
        "explanation": "You invalidated unauthorized authentication tokens, configured incoming mail spoof blocks, and protected credentials with MFA."
    },
    "phishing_invoice": {
        "id": "phishing_invoice",
        "category": "phishing",
        "title": "Fake Invoice Wire Fraud",
        "description": "A financial analyst approved a transaction based on a spoofed email containing modified banking routing details in a PDF.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "10 min",
        "telemetry_logs": (
            "MAIL: [ALERT] SPF check neutral (?all) for domain vendor-corp.com\n"
            "FINANCE: [WARN] Wire transfer of $50,000 sent to unrecognized foreign account\n"
            "LOGS: [WARN] Invoice PDF source matches non-standard mail relays"
        ),
        "objectives": [
            "1. Lookup domain MX entries via terminal command (nslookup) to verify the real mail servers.",
            "2. Modify the wire approval script to require manager authorization (manager_approval) above a threshold.",
            "3. Configure email quarantine policies to catch look-alike domains."
        ],
        "hints": [
            "Terminal: Run command 'nslookup -type=mx secure-payments-office.com' to audit records.",
            "Code Editor: Check transaction sizes. Implement 'manager_approval' validation if wire amount exceeds threshold.",
            "Security Settings: Apply inbound profile configuration 'quarantine_external_lookalikes'."
        ],
        "vulnerable_code": (
            "def approve_transaction(amount):\n"
            "    # TODO: Require manager authorization check for wire amounts > 10000\n"
            "    db.execute('UPDATE wires SET status=APPROVED')\n"
            "    return True"
        ),
        "correct_code_keyword": "manager_approval",
        "correct_cmd_keyword": "nslookup -type=mx secure-payments-office.com",
        "config_options": ["quarantine_external_lookalikes", "deliver_with_warning", "bypass_filters", "reject_all_emails"],
        "correct_config": "quarantine_external_lookalikes",
        "explanation": "You audited suspicious domains, restricted automatic high-value wires, and quarantined incoming look-alike mail."
    },
    "phishing_watering_hole": {
        "id": "phishing_watering_hole",
        "category": "phishing",
        "title": "Watering Hole Attack Defense",
        "description": "An industry blog visited by employees was compromised to serve browser exploit scripts from a Russian site.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "12 min",
        "telemetry_logs": (
            "PROXY: [ALERT] Outbound traffic to exploit-payloads-delivery.ru detected\n"
            "SYSTEM: [WARN] Local browser processes spawned unauthorized shell utilities\n"
            "HTML: [WARN] compromised portal contains iframe loading external russia exploit"
        ),
        "objectives": [
            "1. Edit the DNS mapping configuration in terminal to redirect the exploit domain (exploit-payloads-delivery.ru) to localhost.",
            "2. Update the internal proxy script to validate target domains against a secure whitelist.",
            "3. Configure client security parameters to isolate browser execution."
        ],
        "hints": [
            "Terminal: Add redirection line '127.0.0.1 exploit-payloads-delivery.ru' to DNS file configuration.",
            "Code Editor: Validate incoming paths by checking domain strings against a trusted 'whitelist' collection.",
            "Security Settings: Enable browser execution policy 'enable_remote_browser_isolation'."
        ],
        "vulnerable_code": (
            "def fetch_portal_feed(url):\n"
            "    # TODO: Verify that target url belongs to a trusted whitelist before requesting\n"
            "    return requests.get(url).text"
        ),
        "correct_code_keyword": "whitelist",
        "correct_cmd_keyword": "127.0.0.1 exploit-payloads-delivery.ru",
        "config_options": ["enable_remote_browser_isolation", "allow_unrestricted_javascript", "disable_cookie_encryption", "bypass_reputation_checks"],
        "correct_config": "enable_remote_browser_isolation",
        "explanation": "You blocked outbound malicious domains, restricted proxy targets, and enabled isolated browser execution policies."
    },

    # ─── SQL INJECTION SCENARIOS ─────────────────────────────────────────────
    "sql_login_bypass": {
        "id": "sql_login_bypass",
        "category": "sql_injection",
        "title": "Login Bypass Patch",
        "description": "An attacker bypassed the login portal password validation checks by injecting malicious logical check strings.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "10 min",
        "telemetry_logs": (
            "WAF: [ALERT] SQL Injection signature match detected in login POST request\n"
            "DB-QUERY: [WARN] Query: SELECT * FROM users WHERE user='admin' OR '1'='1' --'\n"
            "AUTH: [WARN] Successful authentication bypass for user 'admin' using blank password"
        ),
        "objectives": [
            "1. Print mysql database version status via terminal commands.",
            "2. Modify database credential lookup to use secure parameterized queries.",
            "3. Enable sql injection signatures in WAF options."
        ],
        "hints": [
            "Terminal: Query server status using command 'mysqladmin status'.",
            "Code Editor: Avoid string formatting. Execute parameters via 'execute(query, (username, password))' syntax.",
            "Security Settings: Select web application firewall profile 'enable_sql_injection_signatures'."
        ],
        "vulnerable_code": (
            "def check_credentials(username, password):\n"
            "    # TODO: Refactor string formatting to use secure query parameters\n"
            "    query = f\"SELECT * FROM users WHERE user='{username}' AND pass='{password}'\"\n"
            "    return db.execute(query).fetchone()"
        ),
        "correct_code_keyword": "execute(query, (username, password))",
        "correct_cmd_keyword": "mysqladmin status",
        "config_options": ["enable_sql_injection_signatures", "allow_sql_in_comments", "disable_xss_protection", "bypass_post_validation"],
        "correct_config": "enable_sql_injection_signatures",
        "explanation": "You verified DB server status, implemented parameterized queries, and configured WAF SQL filters."
    },
    "sql_data_exfiltration": {
        "id": "sql_data_exfiltration",
        "category": "sql_injection",
        "title": "Union-Based Data Exfiltration",
        "description": "Attackers extracted credit card databases by injecting UNION SELECT commands in search query fields.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "12 min",
        "telemetry_logs": (
            "GATEWAY: [ALERT] High response data volume from search portal\n"
            "DB: [WARN] UNION command merging columns from 'users' table into 'items' search results\n"
            "LOGS: [ALERT] 12,000 customer record columns exfiltrated"
        ),
        "objectives": [
            "1. Run count check query via terminal to audit database volume stats.",
            "2. Sanitize input single quotes using the string replace function.",
            "3. Restrict connection permission configurations to read-only database rights."
        ],
        "hints": [
            "Terminal: Run SQL select query: 'SELECT COUNT(*) FROM users'.",
            "Code Editor: Replace potential SQL injection characters using 'replace' method calls.",
            "Security Settings: Set server profile permissions to 'read_only_access'."
        ],
        "vulnerable_code": (
            "def sanitize_input(search_term):\n"
            "    # TODO: Replace single quotes to prevent injection escapes\n"
            "    return search_term"
        ),
        "correct_code_keyword": "replace",
        "correct_cmd_keyword": "SELECT COUNT(*) FROM users",
        "config_options": ["read_only_access", "db_owner_privileges", "sysadmin_role", "allow_schema_changes"],
        "correct_config": "read_only_access",
        "explanation": "You audited data records, sanitized search inputs against sql injection, and enabled low-privilege database connections."
    },
    "sql_stored_xss": {
        "id": "sql_stored_xss",
        "category": "sql_injection",
        "title": "Stored Cross-Site Scripting",
        "description": "Attackers bypassed validators to write script payloads into persistent comments, stealing cookie data.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "15 min",
        "telemetry_logs": (
            "DB: [ALERT] Comments database contains HTML script tags\n"
            "BROWSER: [WARN] Script resource loaded from external attacker domain\n"
            "COOKIES: [ALERT] Admin cookie theft reported from user terminal"
        ),
        "objectives": [
            "1. Remove comments containing script patterns via sql deletion in the terminal.",
            "2. Encode comment text outputs in code using escape wrapper functions.",
            "3. Configure CSP headers to block external source execution."
        ],
        "hints": [
            "Terminal: Clear entries using SQL command: 'DELETE FROM comments WHERE content LIKE '%script%'.' ",
            "Code Editor: Encode characters using python wrapper 'html.escape(comment_text)'.",
            "Security Settings: Select Content Security Policy (CSP) option 'default-src_self_trusted.com'."
        ],
        "vulnerable_code": (
            "def render_comment(comment_text):\n"
            "    # TODO: Escape user comments before returning HTML tags\n"
            "    return f'<div>{comment_text}</div>'"
        ),
        "correct_code_keyword": "html.escape",
        "correct_cmd_keyword": "DELETE FROM comments WHERE content LIKE '%script%'",
        "config_options": ["default-src_self_trusted.com", "unsafe-inline_allow", "bypass_csp_headers", "allow_external_all"],
        "correct_config": "default-src_self_trusted.com",
        "explanation": "You cleared stored javascript payloads from comments, HTML-escaped database outputs, and implemented CSP policies."
    },

    # ─── INSIDER THREAT SCENARIOS ────────────────────────────────────────────
    "insider_code_theft": {
        "id": "insider_code_theft",
        "category": "insider_threat",
        "title": "Intellectual Property Theft",
        "description": "A developer in notice period cloned all code archives and loaded files onto an external device.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "12 min",
        "telemetry_logs": (
            "GITLAB: [ALERT] bulk download action: 8.4 GB cloned by user dev_bob\n"
            "PROCESS: [WARN] System logs show private code repository export activity\n"
            "DLP: [WARN] USB storage attachment detected on engineer terminal"
        ),
        "objectives": [
            "1. Terminate/suspend the developer's GitLab profile access via terminal manager utility.",
            "2. Patch download functions to log event metadata on large volume requests.",
            "3. Configure system security to block USB drive mounts."
        ],
        "hints": [
            "Terminal: Suspend user account using utility 'accessmanager suspend dev_bob'.",
            "Code Editor: Check file size values and write output events with a 'log_event' method.",
            "Security Settings: Apply policy restriction 'block_usb_storage'."
        ],
        "vulnerable_code": (
            "def download_repository(user, size):\n"
            "    # TODO: Log download event metadata when archive size > 1GB\n"
            "    return send_archive()"
        ),
        "correct_code_keyword": "log_event",
        "correct_cmd_keyword": "accessmanager suspend dev_bob",
        "config_options": ["block_usb_storage", "log_transfers_only", "allow_all_devices", "read_only_usb"],
        "correct_config": "block_usb_storage",
        "explanation": "You disabled compromised account credentials, logged download metadata activities, and blocked USB write paths."
    },
    "insider_privilege_escalation": {
        "id": "insider_privilege_escalation",
        "category": "insider_threat",
        "title": "Privilege Escalation Abuse",
        "description": "A security analyst manually bypasses privilege definitions to assign global admin credentials to their profile.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "15 min",
        "telemetry_logs": (
            "ACCESS: [ALERT] analyst_b has been added to admin group without approval\n"
            "SYSTEM: [WARN] Local privilege definitions modified manually\n"
            "LOGS: [WARN] Account has executed database deletion script commands"
        ),
        "objectives": [
            "1. Remove the target analyst from the admin group using gpasswd in the terminal.",
            "2. Modify privilege request logic in code to enforce permission checks.",
            "3. Enforce default deny configurations in settings."
        ],
        "hints": [
            "Terminal: Remove group credentials using 'gpasswd -d analyst_b admin'.",
            "Code Editor: Validate escalation request configurations by calling 'check_permission' methods.",
            "Security Settings: Select access profile 'default_deny_all'."
        ],
        "vulnerable_code": (
            "def escalate_user_privilege(user):\n"
            "    # TODO: Enforce strict auth permissions before allowing role upgrades\n"
            "    user.role = 'admin'\n"
            "    return True"
        ),
        "correct_code_keyword": "check_permission",
        "correct_cmd_keyword": "gpasswd -d analyst_b admin",
        "config_options": ["default_deny_all", "default_allow_read", "implicit_admin_trust", "allow_on_auth"],
        "correct_config": "default_deny_all",
        "explanation": "You revoked unauthorized admin groups, enforced code-level permissions checks, and restricted access templates."
    },
    "insider_data_sabotage": {
        "id": "insider_data_sabotage",
        "category": "insider_threat",
        "title": "System Sabotage Attempt",
        "description": "A database administrator created a destructive crontab task to clear directories.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "15 min",
        "telemetry_logs": (
            "CRON: [ALERT] Scheduled script contains: rm -rf /var/lib/mysql\n"
            "PROCESS: [WARN] Sabotage job configured to execute database wipe every Friday\n"
            "SYSTEM: [WARN] Vulnerable shell=True wrapper allows piped parameters"
        ),
        "objectives": [
            "1. Delete all destructive crontab entries in the terminal.",
            "2. Update subprocess commands in code to avoid shell interpreter pipelines.",
            "3. Configure sudo execution properties to require multi-factor checking."
        ],
        "hints": [
            "Terminal: Clear all scheduled user tasks by running 'crontab -r'.",
            "Code Editor: Refactor arguments by setting 'shell=False' in the subprocess function.",
            "Security Settings: Select sudo validation profile 'require_mfa_for_sudo'."
        ],
        "vulnerable_code": (
            "def execute_admin_tool(command):\n"
            "    # TODO: Disable shell access wrapper to stop execution chain injects\n"
            "    return subprocess.check_output(command, shell=True)"
        ),
        "correct_code_keyword": "shell=False",
        "correct_cmd_keyword": "crontab -r",
        "config_options": ["require_mfa_for_sudo", "allow_root_nopasswd", "disable_sudo_logging", "permit_all_users"],
        "correct_config": "require_mfa_for_sudo",
        "explanation": "You purged destructive cron tasks, secured process calls against command injection, and enabled sudo MFA check bounds."
    },

    # ─── MALWARE SCENARIOS ───────────────────────────────────────────────────
    "malware_trojan": {
        "id": "malware_trojan",
        "category": "malware",
        "title": "Trojan Horse Detection",
        "description": "An employee ran an unapproved file that opened connection listeners, allowing external shells to access the system.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "10 min",
        "telemetry_logs": (
            "TCP: [ALERT] Process helper.exe listening on port 4444\n"
            "SOCKET: [WARN] Connection active from external IP to shell port\n"
            "PROCESS: [WARN] helper.exe spawned cmd.exe command processes"
        ),
        "objectives": [
            "1. Close connection sockets on port 4444 via terminal control utilities.",
            "2. Modify code loops to verify launcher binaries against checksum hashes.",
            "3. Configure application run profiles to require whitelisting."
        ],
        "hints": [
            "Terminal: Terminate TCP port processes using utility 'fuser -k 4444/tcp'.",
            "Code Editor: Add file signature validation using 'sha256' check hashes.",
            "Security Settings: Enable execution policy 'enforce_app_whitelist'."
        ],
        "vulnerable_code": (
            "def execute_binary(file_path):\n"
            "    # TODO: Calculate and verify SHA256 signature before launching executable file\n"
            "    os.system(file_path)\n"
            "    return True"
        ),
        "correct_code_keyword": "sha256",
        "correct_cmd_keyword": "fuser -k 4444/tcp",
        "config_options": ["enforce_app_whitelist", "audit_only", "allow_signed_binaries_only", "disable_app_validation"],
        "correct_config": "enforce_app_whitelist",
        "explanation": "You closed backdoor connections, integrated binary SHA256 checksum validations, and enforced application whitelisting."
    },
    "malware_worm": {
        "id": "malware_worm",
        "category": "malware",
        "title": "SMB Worm Propagation",
        "description": "A worm propagates laterally across network shares using legacy Server Message Block versions.",
        "difficulty": "Medium",
        "difficulty_color": "#f59e0b",
        "estimated_time": "12 min",
        "telemetry_logs": (
            "NETFLOW: [ALERT] Scanning activity detected on port 445\n"
            "SYSTEM: [WARN] Lateral propagation spreading worm files automatically\n"
            "SMB: [WARN] Client connections are using unencrypted legacy protocol protocols"
        ),
        "objectives": [
            "1. Drop inbound SMB port 445 network requests in the terminal using firewalls.",
            "2. Modify the connector functions to enforce encrypted SMB paths.",
            "3. Configure register parameters to disable legacy SMBv1 versions."
        ],
        "hints": [
            "Terminal: Block incoming SMB packets using command 'iptables -A INPUT -p tcp --dport 445 -j DROP'.",
            "Code Editor: Enforce security parameters by setting 'encrypt=True' in connections.",
            "Security Settings: Select profile option 'disable_smbv1'."
        ],
        "vulnerable_code": (
            "def get_smb_connection(target_ip):\n"
            "    # TODO: require encryption on network communication channels\n"
            "    return smb.connect(target_ip, encrypt=False)"
        ),
        "correct_code_keyword": "encrypt=True",
        "correct_cmd_keyword": "iptables -A INPUT -p tcp --dport 445 -j DROP",
        "config_options": ["disable_smbv1", "enable_guest_access", "disable_smb_signing", "allow_anonymous_shares"],
        "correct_config": "disable_smbv1",
        "explanation": "You blocked lateral propagation vectors, forced shared drive encryptions, and disabled insecure SMBv1 versions."
    },
    "malware_rootkit": {
        "id": "malware_rootkit",
        "category": "malware",
        "title": "Kernel Rootkit Detection",
        "description": "A module was installed into kernel spaces that intercepts system calls and hides process listings.",
        "difficulty": "Hard",
        "difficulty_color": "#f43f5e",
        "estimated_time": "15 min",
        "telemetry_logs": (
            "KERNEL: [ALERT] Loaded unsigned kernel driver: rk_backdoor\n"
            "PS: [WARN] Process list shows anomalies compared to raw system threads\n"
            "SYSTEM: [WARN] integrity logs modified to hide driver files"
        ),
        "objectives": [
            "1. Remove the malicious driver from kernel spaces using rmmod via terminal.",
            "2. Modify verification functions to prevent reading hashes from editable file structures.",
            "3. Configure system boot parameters to require Secure Boot module signing."
        ],
        "hints": [
            "Terminal: Unload driver module using command 'rmmod rk_backdoor'.",
            "Code Editor: Force immutable checks. Implement 'read_only' hash registries.",
            "Security Settings: Enable validation policy 'enable_secure_boot'."
        ],
        "vulnerable_code": (
            "def verify_system_files():\n"
            "    # TODO: Read validation hashes from a read-only registry directory path\n"
            "    stored_hashes = read_local_config()\n"
            "    return check_hashes(stored_hashes)"
        ),
        "correct_code_keyword": "read_only",
        "correct_cmd_keyword": "rmmod rk_backdoor",
        "config_options": ["enable_secure_boot", "disable_secure_boot", "allow_all_modules", "permit_unsigned_drivers"],
        "correct_config": "enable_secure_boot",
        "explanation": "You unloaded kernel rootkit modules, enforced secure boot signatures, and secured code validation paths."
    },
}
