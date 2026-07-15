# Cybersecurity Incident Response Simulator

An interactive, multi-page hands-on cybersecurity training laboratory environment. This application allows security engineers, students, and practitioners to simulate real-world security incident handling. Users can practice perimeter defenses, source code patching, and configuration adjustments to mitigate attacks.

---

## 🚀 Key Features

- **Authentication System**: Secure signup, login, and email-based password reset (featuring a simulated local SMTP mail client).
- **Interactive Sandbox Workspace**:
  - 🖥️ **Simulated Terminal Console**: Run defensive shell utilities (e.g. `iptables`, `kill`, `rmmod`).
  - 📝 **Code Editor Workspace**: Patch real vulnerable files using security best practices.
  - ⚙️ **Security Settings Panel**: Rotate domain admin passwords and activate WAF rules, browser isolation, or Secure Boot modules.
- **Dossier & Real-time Telemetry Monitor**: Tracks traffic anomalies, exfiltration endpoints, and compromised processes.
- **Incident Response History Logs**: A comprehensive log page to review historical scores and retry simulations.

---

## 🛠️ Technology Stack

- **Frontend Interface**: [NiceGUI](https://nicegui.io/) (Fast, Python-based UI framework leveraging Vue/Quasar)
- **Backend API Server**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database Engine**: [SQLite](https://sqlite.org/) (configured out-of-the-box for seamless local setup)
- **ORM & DB Drivers**: SQLAlchemy, PyMySQL, Cryptography
- **Password Protection**: Cryptographic salt hashing with `bcrypt`

---

## 📁 Attack Categories & Scenarios

The simulator includes 6 curated cybersecurity incident categories, each with 3 interactive scenarios:

### 1. Ransomware Attacks (`ransomware`)
*   **Hospital Network Ransomware**: Stop lateral movement using `iptables` and patch lnk document parsing bugs.
*   **Corporate Office Extortion**: Terminate the active encryptor PID and enable immutable backups.
*   **Cloud Tenant Lockout**: Enforce MFA-delete and secure hardcoded AWS access keys using environment variables.

### 2. DDoS Attacks (`ddos`)
*   **API Gateway Traffic Flood**: Reload Nginx rate limits and cache expensive database searches.
*   **DNS Amplification Defense**: Block reflection UDP source port 53 and turn off open DNS recursion.
*   **Application Layer L7 Attack**: Enable TCP SYN cookies and expand database connection pool configurations.

### 3. Phishing & Social Engineering (`phishing`)
*   **Executive Spear Phishing**: Revoke compromised admin JWT session tokens and configure strict SPF/DMARC policies.
*   **Fake Invoice Wire Fraud**: Audit MX servers and require manager approvals for transactions.
*   **Watering Hole Attack**: DNS-redirect outbound exploit delivery servers to localhost and filter targets against a trusted whitelist.

### 4. SQL Injection (`sql_injection`)
*   **Login Bypass Patch**: Parameterize authentication check queries and configure WAF signatures.
*   **Union-Based Data Exfiltration**: Sanitize quote delimiters and set database permissions to read-only.
*   **Stored Cross-Site Scripting (XSS)**: Purge HTML script comments and escape text renders.

### 5. Insider Threats (`insider_threat`)
*   **Intellectual Property Theft**: Suspend malicious developer profiles and block USB device attachments.
*   **Privilege Escalation Abuse**: Remove unauthorized administrators using group managers and require authorization validation.
*   **System Sabotage Attempt**: Delete destructive cron tasks and disable shell execution wrappers.

### 6. Malware & Trojans (`malware`)
*   **Trojan Horse Detection**: Kill suspicious listener ports (e.g. port 4444) and verify binary checksums (SHA256).
*   **SMB Worm Propagation**: Drop inbound SMB port 445 network requests and require encryption flags.
*   **Kernel Rootkit Detection**: Unload unsigned driver modules and activate Secure Boot validation options.

---

## ⚙️ Local Installation & Running Guide

Ensure Python 3.12 (or 3.10+) is installed on your local system.

### 1. Activate the Virtual Environment
Navigate to the root directory and activate the virtual environment:
```powershell
# On Windows (PowerShell)
backend\venv\Scripts\Activate.ps1
```

### 2. Configure Environment Parameters
Create or update `backend/.env` file with the following configuration:
```env
DATABASE_URL=sqlite:///./cyber_incident_simulator.db
```

### 3. Launch the Server
Start the simulation backend server:
```powershell
python backend/main.py
```
By default, NiceGUI will spin up a local development web server. Open your web browser and navigate to:
```
http://localhost:8080
```

---

## 🏆 Practical Training Path

1. **Register**: Click **Register** on the sign-in screen and create a sandbox analyst account.
2. **Explore**: Select any of the **Attack Categories** on the main dashboard page.
3. **Simulate**: Start a scenario, read the dossier, analyze the real-time logs, and patch all three defensive areas.
4. **Deploy**: Click **Verify Systems & Deploy** to run automated security compliance tests and secure your status.
