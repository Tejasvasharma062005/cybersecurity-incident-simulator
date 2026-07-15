import os
import json
import warnings
import random

warnings.filterwarnings("ignore", category=FutureWarning)

import google.generativeai as genai
from google.api_core import retry as api_retry
from schemas import ScenarioNodeBase, ChoiceBase
from dotenv import load_dotenv
from typing import List, Dict, Any

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)


# ─── Rich Themed Fallback Library ─────────────────────────────────────────────
# These provide engaging gameplay even when the Gemini API is unavailable.
# Each theme has 3 tiers of scenarios with meaningful branching choices.
FALLBACK_SCENARIOS = {
    "ransomware": {
        1: ScenarioNodeBase(
            title="Ransomware Detected on Hospital Network",
            description="Your endpoint detection system flagged suspicious file encryption activity on 3 nursing station workstations. The ransomware strain appears to be LockBit 3.0. Encrypted files are spreading across the shared drive at approximately 200 files per minute. The IT help desk is flooded with calls from staff who cannot access patient records.",
            tier=1,
            choices=[
                ChoiceBase(action_text="Immediately isolate affected workstations from the network and block lateral movement.", budget_impact=-3000, reputation_impact=-5, downtime_impact=2, defense_impact=15),
                ChoiceBase(action_text="Run a full network-wide antivirus scan before taking any machines offline.", budget_impact=-1000, reputation_impact=-10, downtime_impact=4, defense_impact=5),
                ChoiceBase(action_text="Shut down the entire network segment to prevent further spread.", budget_impact=-8000, reputation_impact=-15, downtime_impact=6, defense_impact=20),
            ],
        ),
        2: ScenarioNodeBase(
            title="Ransom Demand Received via Dark Web Portal",
            description="The attackers have posted a ransom demand of 50 Bitcoin (~$2.1M) on their dark web leak site. They claim to have exfiltrated 450GB of patient medical records and threaten to publish them in 72 hours. Your backup systems show the last clean backup was taken 18 hours ago. The FBI Cyber Division has been notified.",
            tier=2,
            choices=[
                ChoiceBase(action_text="Begin restoring systems from the 18-hour-old backup and accept partial data loss.", budget_impact=-12000, reputation_impact=-5, downtime_impact=3, defense_impact=10),
                ChoiceBase(action_text="Engage a ransomware negotiation firm to buy time while forensics team investigates.", budget_impact=-25000, reputation_impact=5, downtime_impact=1, defense_impact=5),
                ChoiceBase(action_text="Refuse all communication with attackers and focus on containment and recovery.", budget_impact=-5000, reputation_impact=-20, downtime_impact=2, defense_impact=15),
            ],
        ),
        3: ScenarioNodeBase(
            title="Final Recovery: Systems Restoration Decision",
            description="Forensics confirmed the attack vector was a phishing email with a malicious macro. 78% of encrypted data has been recovered from backups. The remaining 22% includes recent lab results and medication orders. Hospital operations are running on paper-based fallback procedures. Media outlets are beginning to report on the incident.",
            tier=3,
            choices=[
                ChoiceBase(action_text="Deploy emergency IT team for 48-hour restore marathon with new endpoint protection.", budget_impact=-20000, reputation_impact=10, downtime_impact=2, defense_impact=25),
                ChoiceBase(action_text="Bring systems online gradually with enhanced monitoring, accept some data re-entry.", budget_impact=-8000, reputation_impact=5, downtime_impact=4, defense_impact=15),
                ChoiceBase(action_text="Issue public disclosure statement and hire external security firm for full rebuild.", budget_impact=-35000, reputation_impact=15, downtime_impact=1, defense_impact=30),
            ],
        ),
    },
    "ddos": {
        1: ScenarioNodeBase(
            title="Massive Traffic Spike Detected on API Gateway",
            description="Your monitoring dashboard shows incoming traffic has surged 4,000% in the last 5 minutes. The API server is responding with 503 errors and customer-facing services are timing out. The attack appears to be a volumetric UDP flood originating from a botnet of approximately 50,000 compromised IoT devices across 30 countries.",
            tier=1,
            choices=[
                ChoiceBase(action_text="Activate your cloud-based DDoS mitigation service to absorb the traffic.", budget_impact=-5000, reputation_impact=-5, downtime_impact=1, defense_impact=15),
                ChoiceBase(action_text="Rate-limit all incoming connections and blackhole the top 100 attacking IPs.", budget_impact=-1000, reputation_impact=-15, downtime_impact=3, defense_impact=5),
                ChoiceBase(action_text="Migrate critical services to a backup data center with clean IP addresses.", budget_impact=-15000, reputation_impact=-10, downtime_impact=2, defense_impact=20),
            ],
        ),
        2: ScenarioNodeBase(
            title="Attack Escalates to Application Layer",
            description="The attackers have shifted tactics from volumetric flooding to sophisticated Layer 7 HTTP attacks. They are sending seemingly legitimate API requests that bypass your rate limiting. Your database connection pool is exhausted and the payment processing system is down. Several enterprise customers are threatening to invoke SLA penalty clauses.",
            tier=2,
            choices=[
                ChoiceBase(action_text="Deploy a Web Application Firewall with custom rules to filter malicious requests.", budget_impact=-10000, reputation_impact=5, downtime_impact=2, defense_impact=15),
                ChoiceBase(action_text="Enable CAPTCHA challenges on all API endpoints to distinguish bots from real users.", budget_impact=-3000, reputation_impact=-20, downtime_impact=1, defense_impact=10),
                ChoiceBase(action_text="Temporarily take the API offline and reroute customers to a static status page.", budget_impact=-2000, reputation_impact=-25, downtime_impact=4, defense_impact=5),
            ],
        ),
        3: ScenarioNodeBase(
            title="Identifying the Attacker and Restoring Service",
            description="Your security operations team identified the attack as a DDoS-for-ransom campaign by a known threat group. They are demanding $100,000 in cryptocurrency to stop the attack. Meanwhile, your mitigation service is holding at 95% effectiveness but costing $500/hour. Three Tier-1 customers have opened escalation tickets.",
            tier=3,
            choices=[
                ChoiceBase(action_text="Coordinate with law enforcement and ISPs to trace and shut down the botnet C2 servers.", budget_impact=-8000, reputation_impact=15, downtime_impact=1, defense_impact=25),
                ChoiceBase(action_text="Scale up cloud infrastructure permanently and implement auto-scaling for future attacks.", budget_impact=-25000, reputation_impact=10, downtime_impact=0, defense_impact=30),
                ChoiceBase(action_text="Negotiate with the attackers to buy time while hardening all public-facing services.", budget_impact=-5000, reputation_impact=-10, downtime_impact=2, defense_impact=10),
            ],
        ),
    },
    "phishing": {
        1: ScenarioNodeBase(
            title="Executive Credential Phishing Campaign Detected",
            description="Your email security gateway flagged a sophisticated spear-phishing campaign targeting C-suite executives. The emails impersonate your company's legal counsel and contain a convincing fake Microsoft 365 login page. Preliminary analysis shows 3 out of 12 targeted executives clicked the link. Multi-factor authentication logs show two suspicious login attempts from Eastern European IP addresses.",
            tier=1,
            choices=[
                ChoiceBase(action_text="Force password reset for all executive accounts and revoke active sessions immediately.", budget_impact=-2000, reputation_impact=-5, downtime_impact=1, defense_impact=15),
                ChoiceBase(action_text="Send a company-wide phishing alert email and monitor for additional compromised accounts.", budget_impact=-500, reputation_impact=-10, downtime_impact=0, defense_impact=5),
                ChoiceBase(action_text="Engage your incident response retainer firm for emergency forensic investigation.", budget_impact=-15000, reputation_impact=0, downtime_impact=0, defense_impact=20),
            ],
        ),
        2: ScenarioNodeBase(
            title="Compromised Account Used for Internal Attacks",
            description="One of the compromised executive accounts was used to send internal emails requesting urgent wire transfers to a fraudulent account. The finance team processed a $50,000 transfer before the fraud was detected. Additionally, the attacker used the executive's access to download the company's strategic planning documents and employee salary database from SharePoint.",
            tier=2,
            choices=[
                ChoiceBase(action_text="Contact the bank to reverse the wire transfer and freeze all outgoing transactions.", budget_impact=-5000, reputation_impact=-15, downtime_impact=2, defense_impact=10),
                ChoiceBase(action_text="Deploy endpoint detection on all executive devices and audit every file access in the last 48 hours.", budget_impact=-12000, reputation_impact=-5, downtime_impact=1, defense_impact=20),
                ChoiceBase(action_text="Disable all executive VPN and remote access until a full security audit is completed.", budget_impact=-3000, reputation_impact=-25, downtime_impact=4, defense_impact=15),
            ],
        ),
        3: ScenarioNodeBase(
            title="Damage Assessment and Security Overhaul",
            description="The forensic investigation revealed the phishing infrastructure has been active for 3 weeks. The attackers had persistent access through a stolen OAuth token. Total data exposure includes 2,400 employee records, 15 confidential contracts, and the wire transfer loss. The board of directors has called an emergency meeting and your cyber insurance provider has been notified.",
            tier=3,
            choices=[
                ChoiceBase(action_text="Implement hardware security keys for all privileged accounts and deploy zero-trust architecture.", budget_impact=-30000, reputation_impact=15, downtime_impact=2, defense_impact=30),
                ChoiceBase(action_text="Hire a PR crisis management firm and issue proactive breach notification to affected employees.", budget_impact=-18000, reputation_impact=10, downtime_impact=0, defense_impact=15),
                ChoiceBase(action_text="Deploy mandatory security awareness training and simulated phishing tests for all staff.", budget_impact=-8000, reputation_impact=5, downtime_impact=1, defense_impact=20),
            ],
        ),
    },
    "sql_injection": {
        1: ScenarioNodeBase(
            title="Suspicious Database Queries on Customer Portal",
            description="Your web application firewall detected a series of SQL injection attempts on the customer login page. The attacker is using automated tools to probe for vulnerabilities. Initial analysis shows they successfully extracted the database schema and user table structure. The customer portal serves 45,000 active users and processes credit card transactions.",
            tier=1,
            choices=[
                ChoiceBase(action_text="Take the customer portal offline immediately and patch the SQL injection vulnerability.", budget_impact=-5000, reputation_impact=-15, downtime_impact=3, defense_impact=20),
                ChoiceBase(action_text="Deploy a virtual patch via WAF rules while developers work on a code fix.", budget_impact=-3000, reputation_impact=-5, downtime_impact=0, defense_impact=10),
                ChoiceBase(action_text="Enable enhanced logging and monitor the attacker's activity to understand the full scope.", budget_impact=-1000, reputation_impact=-10, downtime_impact=0, defense_impact=5),
            ],
        ),
        2: ScenarioNodeBase(
            title="Customer Data Exfiltration Confirmed",
            description="Database audit logs confirm the attacker successfully dumped 12,000 customer records including names, emails, hashed passwords, and the last 4 digits of credit cards. The attack exploited a second-order SQL injection in the search function that was not covered by WAF rules. Your payment processor has been alerted and PCI compliance is now at risk.",
            tier=2,
            choices=[
                ChoiceBase(action_text="Notify all 12,000 affected customers and offer free credit monitoring services.", budget_impact=-20000, reputation_impact=5, downtime_impact=1, defense_impact=10),
                ChoiceBase(action_text="Engage a PCI forensic investigator to assess compliance impact and contain the breach.", budget_impact=-15000, reputation_impact=-5, downtime_impact=2, defense_impact=15),
                ChoiceBase(action_text="Force password resets for all users and implement parameterized queries across the entire codebase.", budget_impact=-8000, reputation_impact=-15, downtime_impact=4, defense_impact=25),
            ],
        ),
        3: ScenarioNodeBase(
            title="Regulatory Response and System Hardening",
            description="The data protection authority has opened a formal investigation. Media coverage is increasing and two class-action lawsuits have been filed by affected customers. Your development team identified 7 additional SQL injection vulnerabilities across 3 other applications. The board demands a comprehensive security overhaul.",
            tier=3,
            choices=[
                ChoiceBase(action_text="Commission a full penetration test and code audit of all web applications.", budget_impact=-25000, reputation_impact=10, downtime_impact=1, defense_impact=30),
                ChoiceBase(action_text="Implement a bug bounty program and hire two dedicated application security engineers.", budget_impact=-35000, reputation_impact=15, downtime_impact=0, defense_impact=25),
                ChoiceBase(action_text="Deploy automated code scanning in CI/CD pipeline and retrain all developers on secure coding.", budget_impact=-12000, reputation_impact=5, downtime_impact=2, defense_impact=20),
            ],
        ),
    },
    "insider": {
        1: ScenarioNodeBase(
            title="Unusual Data Access Pattern from Senior Developer",
            description="Your Data Loss Prevention system flagged a senior developer who downloaded 2.3GB of proprietary source code to a personal USB drive after business hours. The employee has a 2-week notice period and recently accepted a position at a competitor. Access logs show they also cloned 15 private repositories from your GitLab instance in the last 3 days.",
            tier=1,
            choices=[
                ChoiceBase(action_text="Immediately revoke all system access and escort the employee from the building.", budget_impact=-2000, reputation_impact=-5, downtime_impact=1, defense_impact=15),
                ChoiceBase(action_text="Discretely enable enhanced monitoring on the employee's accounts and devices.", budget_impact=-1000, reputation_impact=0, downtime_impact=0, defense_impact=5),
                ChoiceBase(action_text="Involve HR and legal for a formal interview while preserving all digital evidence.", budget_impact=-5000, reputation_impact=0, downtime_impact=0, defense_impact=10),
            ],
        ),
        2: ScenarioNodeBase(
            title="Evidence of Systematic IP Exfiltration",
            description="Digital forensics revealed the developer has been systematically exfiltrating code for 6 weeks using encrypted cloud storage uploads and personal email. They also shared API keys and database credentials with an external email address. A review of their code commits shows they introduced a backdoor in the authentication module 2 weeks ago.",
            tier=2,
            choices=[
                ChoiceBase(action_text="Rotate all API keys, secrets, and database credentials across the entire infrastructure.", budget_impact=-10000, reputation_impact=-10, downtime_impact=3, defense_impact=20),
                ChoiceBase(action_text="Audit and remove the backdoor code, then conduct a full code review of all their commits.", budget_impact=-8000, reputation_impact=-5, downtime_impact=2, defense_impact=15),
                ChoiceBase(action_text="File for emergency legal injunction and report the theft to law enforcement.", budget_impact=-20000, reputation_impact=5, downtime_impact=0, defense_impact=10),
            ],
        ),
        3: ScenarioNodeBase(
            title="Preventing Future Insider Threats",
            description="The legal team confirmed the former employee shared proprietary algorithms with their new employer. A cease-and-desist letter has been sent. Meanwhile, your security audit found that 40% of employees have excessive access privileges, and there is no Data Loss Prevention policy for departing employees. The board wants immediate action.",
            tier=3,
            choices=[
                ChoiceBase(action_text="Implement least-privilege access controls and mandatory offboarding security checklists.", budget_impact=-15000, reputation_impact=10, downtime_impact=2, defense_impact=25),
                ChoiceBase(action_text="Deploy enterprise DLP with USB blocking, email scanning, and cloud upload monitoring.", budget_impact=-30000, reputation_impact=5, downtime_impact=1, defense_impact=30),
                ChoiceBase(action_text="Establish an insider threat program with behavioral analytics and regular access reviews.", budget_impact=-20000, reputation_impact=15, downtime_impact=0, defense_impact=20),
            ],
        ),
    },
}

# Generic fallback for custom themes
GENERIC_FALLBACK = {
    1: ScenarioNodeBase(
        title="Security Breach Detected on Critical Systems",
        description="Your Security Operations Center has detected anomalous activity across multiple systems. Intrusion detection sensors are firing alerts at an alarming rate. The attack appears sophisticated and coordinated, targeting your most sensitive infrastructure. Your team needs to act quickly to assess the damage and contain the threat.",
        tier=1,
        choices=[
            ChoiceBase(action_text="Activate the incident response plan and assemble the emergency response team.", budget_impact=-3000, reputation_impact=-5, downtime_impact=1, defense_impact=15),
            ChoiceBase(action_text="Isolate the affected network segment to prevent lateral movement.", budget_impact=-5000, reputation_impact=-10, downtime_impact=2, defense_impact=20),
            ChoiceBase(action_text="Begin forensic evidence collection while monitoring the attacker's activity.", budget_impact=-2000, reputation_impact=-5, downtime_impact=0, defense_impact=5),
        ],
    ),
    2: ScenarioNodeBase(
        title="Attack Escalation — Sensitive Data at Risk",
        description="The attackers have escalated their operations and are now attempting to access sensitive databases. Your containment measures slowed them down but they found an alternative path through a misconfigured service account. Customer data, financial records, and proprietary information are at risk. External stakeholders are beginning to ask questions.",
        tier=2,
        choices=[
            ChoiceBase(action_text="Shut down all external-facing services and perform emergency patching.", budget_impact=-12000, reputation_impact=-15, downtime_impact=4, defense_impact=20),
            ChoiceBase(action_text="Deploy deception technology (honeypots) to misdirect the attackers while you harden defenses.", budget_impact=-8000, reputation_impact=0, downtime_impact=1, defense_impact=15),
            ChoiceBase(action_text="Engage a third-party incident response firm for immediate expert assistance.", budget_impact=-20000, reputation_impact=5, downtime_impact=0, defense_impact=25),
        ],
    ),
    3: ScenarioNodeBase(
        title="Final Stand — Containment and Recovery",
        description="After intense investigation, your team has identified the root cause and the full scope of the breach. The attackers maintained persistence through a compromised service account and a web shell. Recovery is possible but requires significant effort. The CEO wants a full report and the board is demanding assurances this won't happen again.",
        tier=3,
        choices=[
            ChoiceBase(action_text="Execute a full system rebuild with hardened configurations and enhanced monitoring.", budget_impact=-25000, reputation_impact=15, downtime_impact=3, defense_impact=30),
            ChoiceBase(action_text="Implement zero-trust architecture and 24/7 managed detection and response service.", budget_impact=-35000, reputation_impact=10, downtime_impact=1, defense_impact=25),
            ChoiceBase(action_text="Restore from clean backups, patch vulnerabilities, and conduct company-wide security training.", budget_impact=-10000, reputation_impact=5, downtime_impact=2, defense_impact=20),
        ],
    ),
}


def _match_fallback_theme(theme: str) -> dict:
    """Match a theme string to the best fallback scenario set."""
    theme_lower = theme.lower()
    if "ransomware" in theme_lower or "encrypt" in theme_lower:
        return FALLBACK_SCENARIOS["ransomware"]
    elif "ddos" in theme_lower or "flood" in theme_lower or "traffic" in theme_lower:
        return FALLBACK_SCENARIOS["ddos"]
    elif "phish" in theme_lower or "credential" in theme_lower or "email" in theme_lower:
        return FALLBACK_SCENARIOS["phishing"]
    elif "sql" in theme_lower or "injection" in theme_lower or "database" in theme_lower:
        return FALLBACK_SCENARIOS["sql_injection"]
    elif "insider" in theme_lower or "theft" in theme_lower or "employee" in theme_lower:
        return FALLBACK_SCENARIOS["insider"]
    else:
        return GENERIC_FALLBACK


def generate_scenario_node(theme: str, tier: int = 1, history: List[Dict[str, Any]] = None) -> ScenarioNodeBase:
    """
    Generates a cybersecurity scenario node.
    Tries the Gemini API first (with a short timeout), falls back to
    the themed scenario library if the API is unavailable.
    """

    # ── Try Gemini API with short timeout ──
    try:
        model = genai.GenerativeModel(
            'gemini-2.0-flash',
            generation_config={
                "response_mime_type": "application/json",
                "temperature": 0.85,
            },
        )

        history_str = ""
        if history:
            history_str = "\nHere is the chronology of the incident response decisions so far:\n"
            for i, step in enumerate(history, 1):
                history_str += f"Tier {i} Scenario: {step.get('node_title')} - {step.get('node_description')}\n"
                history_str += f"Player Action Taken: {step.get('choice_taken')}\n\n"
            history_str += "The new scenario must be a direct consequence of the last action taken by the player."
        else:
            history_str = "This is the initial breach (Tier 1). Present the initial detection and alert telemetry."

        prompt = f"""You are a cybersecurity incident response simulator.
Generate a Tier {tier} scenario for: "{theme}".
Tier 1 = initial breach, Tier 2 = escalation, Tier 3 = final resolution.

{history_str}

Return ONLY valid JSON:
{{"title":"string","description":"string","tier":{tier},"choices":[{{"action_text":"string","budget_impact":-int,"reputation_impact":int,"downtime_impact":int,"defense_impact":int}}]}}

Rules: 3 choices with different trade-offs. budget_impact always negative. No markdown."""

        # Disable auto-retry — fail fast on quota errors
        response = model.generate_content(
            prompt,
            request_options={"timeout": 15},
        )
        text = response.text.strip()

        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        text = text.strip()

        data = json.loads(text)
        return ScenarioNodeBase(**data)

    except Exception as e:
        print(f"[AI Engine] API unavailable, using themed fallback. Reason: {type(e).__name__}")

    # ── Fallback to themed scenario library ──
    fallback_set = _match_fallback_theme(theme)
    if tier in fallback_set:
        return fallback_set[tier]
    return GENERIC_FALLBACK.get(tier, GENERIC_FALLBACK[1])