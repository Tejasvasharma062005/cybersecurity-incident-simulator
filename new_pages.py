# ══════════════════════════════════════════════════════════════════════════════
# PAGE: DOCUMENTATION
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/docs')
def docs_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html("""
    <style>
    .doc-sidebar {
        width: 220px; flex-shrink: 0;
        background: rgba(5,18,12,0.8);
        border: 1px solid rgba(0,255,102,0.09);
        border-radius: 16px; padding: 24px 20px;
        position: sticky; top: 80px;
        backdrop-filter: blur(10px);
    }
    .doc-sidebar-title { font-family:"Orbitron",sans-serif; font-size:9px; font-weight:800; color:#00ff66; letter-spacing:0.16em; text-transform:uppercase; margin-bottom:14px; }
    .doc-nav-link { display:block; padding:7px 12px; border-radius:8px; color:#64748b; text-decoration:none; font-size:13px; font-weight:500; transition:all 0.2s; margin-bottom:2px; }
    .doc-nav-link:hover { color:#e2e8f0; background:rgba(0,255,102,0.06); }
    .doc-body { flex:1; min-width:0; }
    .doc-section { background: rgba(5,18,12,0.75); border: 1px solid rgba(0,255,102,0.09); border-radius: 16px; padding: 32px 36px; margin-bottom: 24px; backdrop-filter: blur(10px); }
    .doc-h1 { font-family:"Orbitron",sans-serif; font-size:20px; font-weight:900; color:#ffffff; letter-spacing:0.04em; margin-bottom:12px; }
    .doc-h2 { font-family:"Orbitron",sans-serif; font-size:11px; font-weight:800; color:#00ff66; letter-spacing:0.10em; text-transform:uppercase; margin:20px 0 10px 0; }
    .doc-p { font-size:13px; color:#94a3b8; line-height:1.8; margin-bottom:10px; }
    .doc-code { background:rgba(0,0,0,0.5); border:1px solid rgba(0,255,102,0.12); border-radius:8px; padding:14px 18px; font-family:"JetBrains Mono",monospace; font-size:12px; color:#a3e6c1; margin:10px 0; overflow-x:auto; white-space:pre; }
    .doc-step { display:flex; gap:14px; align-items:flex-start; padding:12px 0; border-bottom:1px solid rgba(255,255,255,0.04); }
    .doc-step:last-child { border-bottom:none; }
    .doc-step-num { width:28px; height:28px; border-radius:50%; background:rgba(0,255,102,0.1); border:1px solid rgba(0,255,102,0.25); display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:800; color:#00ff66; flex-shrink:0; }
    .doc-badge { display:inline-flex; align-items:center; gap:5px; padding:3px 10px; border-radius:12px; font-size:11px; font-weight:700; margin-right:6px; }
    </style>
    """)
    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    with ui.column().classes('page-container').style('gap:24px; padding-bottom:0;'):
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('Documentation').style('color:#00ff66; font-size:13px; font-weight:600;')

        with ui.row().style('align-items:flex-start; gap:24px; flex-wrap:wrap;'):
            # Sidebar
            with ui.element('div').classes('doc-sidebar'):
                ui.html('<div class="doc-sidebar-title">Contents</div>')
                for label, anchor in [
                    ('Overview', '#overview'), ('Getting Started', '#start'),
                    ('Authentication', '#auth'), ('Attack Categories', '#categories'),
                    ('Running a Simulation', '#simulate'), ('Activity Log', '#activity'),
                    ('Tech Stack', '#tech'), ('API Reference', '#api'),
                ]:
                    ui.html(f'<a href="{anchor}" class="doc-nav-link">{label}</a>')

            # Main content
            with ui.element('div').classes('doc-body'):
                # Overview
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="overview" class="doc-h1">&#128218; Documentation</div>')
                    ui.html('<div class="doc-p">Welcome to the official documentation for the <strong style="color:#e2e8f0;">Cybersecurity Incident Response Simulator</strong> — a full-stack interactive training platform built with Python, FastAPI, and NiceGUI. This guide covers everything you need to understand, use, and extend the platform.</div>')
                    for label, color in [('v2.1.0-PROD', '#00ff66'), ('Python 3.12', '#38bdf8'), ('FastAPI', '#f59e0b'), ('NiceGUI', '#a78bfa')]:
                        ui.html(f'<span class="doc-badge" style="color:{color}; background:{color}15; border:1px solid {color}40;">{label}</span>')

                # Getting Started
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="start" class="doc-h1">&#128640; Getting Started</div>')
                    ui.html('<div class="doc-h2">Prerequisites</div>')
                    ui.html('<div class="doc-code">Python 3.10+\nMySQL 8.0+\npip (Python package manager)\nGit</div>')
                    ui.html('<div class="doc-h2">Installation Steps</div>')
                    for i, (title, cmd) in enumerate([
                        ('Clone the repository', 'git clone https://github.com/Tejasvasharma062005/cybersecurity-incident-simulator'),
                        ('Navigate to backend directory', 'cd cybersecurity-incident-simulator/backend'),
                        ('Create and activate virtual environment', 'python -m venv venv\nvenv\\Scripts\\activate    # Windows\nsource venv/bin/activate  # Linux/Mac'),
                        ('Install dependencies', 'pip install -r requirements.txt'),
                        ('Configure your database in database.py', 'DATABASE_URL = "mysql+pymysql://user:password@localhost/cyberdb"'),
                        ('Run the application', 'uvicorn main:app --port 8080 --host 127.0.0.1'),
                    ], 1):
                        with ui.element('div').classes('doc-step'):
                            ui.html(f'<div class="doc-step-num">{i}</div>')
                            with ui.column().style('gap:4px;'):
                                ui.label(title).style('font-size:13px; font-weight:600; color:#e2e8f0;')
                                ui.html(f'<div class="doc-code" style="margin:4px 0 0 0;">{cmd}</div>')

                # Auth
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="auth" class="doc-h1">&#128274; Authentication</div>')
                    ui.html('<div class="doc-p">The platform uses server-side session authentication powered by NiceGUI\'s storage system and bcrypt password hashing. All pages except /login and /register are protected by an auth guard that redirects unauthenticated users.</div>')
                    for step, desc in [
                        ('Register', 'Navigate to /register. Fill in all fields and click CREATE ACCOUNT. Passwords must be at least 8 characters.'),
                        ('Login', 'Navigate to /login. Enter your email and password. Successful login redirects to the home dashboard.'),
                        ('Logout', 'Click the Logout button in the navbar. Your session is cleared and you are redirected to /login.'),
                    ]:
                        with ui.element('div').classes('doc-step'):
                            ui.icon('chevron_right', size='16px').style('color:#00ff66; margin-top:3px; flex-shrink:0;')
                            with ui.column().style('gap:2px;'):
                                ui.label(step).style('font-size:13px; font-weight:700; color:#e2e8f0;')
                                ui.label(desc).style('font-size:12px; color:#64748b;')

                # Categories
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="categories" class="doc-h1">&#128194; Attack Categories</div>')
                    ui.html('<div class="doc-p">Scenarios are organised into categories accessible at <code style="color:#00ff66; background:rgba(0,255,102,0.08); padding:2px 6px; border-radius:4px;">/category/{slug}</code>. Each category has a difficulty rating and a set of scenarios.</div>')
                    for cat, slug, diff, desc in [
                        ('Phishing Attacks', 'phishing', 'Beginner', 'Social engineering attacks via deceptive emails, websites, or messages.'),
                        ('Ransomware', 'ransomware', 'Intermediate', 'Malware that encrypts victim data and demands payment.'),
                        ('Network Intrusion', 'network-intrusion', 'Advanced', 'Unauthorised access via network vulnerabilities.'),
                        ('Insider Threat', 'insider-threat', 'Intermediate', 'Malicious or negligent actions by employees or contractors.'),
                        ('DDoS Attacks', 'ddos', 'Intermediate', 'Distributed Denial-of-Service attacks targeting availability.'),
                        ('Supply Chain', 'supply-chain', 'Advanced', 'Attacks targeting software dependencies and third-party vendors.'),
                    ]:
                        with ui.row().style('padding:10px 0; border-bottom:1px solid rgba(255,255,255,0.04); gap:12px; align-items:center;'):
                            ui.icon('chevron_right', size='16px').style('color:#00ff66; flex-shrink:0;')
                            ui.html(f'<strong style="font-size:13px;color:#e2e8f0;">{cat}</strong> <span style="font-size:10px;color:#00ff66;background:rgba(0,255,102,0.08);padding:2px 8px;border-radius:8px;margin:0 8px;">{diff}</span>')
                            ui.label(desc).style('font-size:12px; color:#64748b;')

                # Simulate
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="simulate" class="doc-h1">&#9881;&#65039; Running a Simulation</div>')
                    for i, (title, desc) in enumerate([
                        ('Select a Category', 'From the home dashboard click any attack category card.'),
                        ('Choose a Scenario', 'Browse scenarios and click one to begin.'),
                        ('Read the Briefing', 'Read the incident briefing carefully before making decisions.'),
                        ('Make Decisions', 'Choose the best incident response action at each decision point.'),
                        ('Receive Feedback', 'Immediate feedback after each choice explains correctness.'),
                        ('View Your Score', 'Your score is calculated and saved to your Activity Log.'),
                    ], 1):
                        with ui.element('div').classes('doc-step'):
                            ui.html(f'<div class="doc-step-num">{i}</div>')
                            with ui.column().style('gap:2px;'):
                                ui.label(title).style('font-size:13px; font-weight:700; color:#e2e8f0;')
                                ui.label(desc).style('font-size:12px; color:#64748b;')

                # Activity Log
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="activity" class="doc-h1">&#128200; Activity Log</div>')
                    ui.html('<div class="doc-p">The Activity Log (<code style="color:#00ff66;">/activity</code>) stores all your simulation sessions. For each session you can see the scenario name, date, score achieved, and completion status. Use it to track improvement over time.</div>')

                # Tech Stack
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="tech" class="doc-h1">&#128295; Tech Stack</div>')
                    for layer, tech in [
                        ('Web Framework', 'FastAPI — high-performance async Python web framework'),
                        ('UI Framework', 'NiceGUI — Python-based reactive UI, served over WebSocket'),
                        ('Database ORM', 'SQLAlchemy — declarative ORM for MySQL'),
                        ('Database', 'MySQL 8.0 — relational database for users and sessions'),
                        ('Auth', 'Bcrypt — secure password hashing'),
                        ('Server', 'Uvicorn — ASGI server for production use'),
                    ]:
                        with ui.row().style('padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.04); gap:12px;'):
                            ui.label(layer).style('font-size:12px; font-weight:700; color:#e2e8f0; min-width:140px;')
                            ui.label(tech).style('font-size:12px; color:#64748b;')

                # API Reference
                with ui.element('div').classes('doc-section'):
                    ui.html('<div id="api" class="doc-h1">&#128279; API Reference</div>')
                    ui.html('<div class="doc-p">When running locally, interactive API docs are available at:</div>')
                    ui.html('<div class="doc-code">http://127.0.0.1:8080/docs        # Swagger UI\nhttp://127.0.0.1:8080/redoc       # ReDoc</div>')
                    ui.html('<div class="doc-p">REST endpoints can be added as standard FastAPI routes alongside NiceGUI page declarations. All routes share the same <code style="color:#00ff66;">app</code> ASGI instance.</div>')

    _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SUPPORT
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/support')
def support_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html("""
    <style>
    .sup-card { background:rgba(5,18,12,0.75); border:1px solid rgba(0,255,102,0.09); border-radius:16px; padding:30px 34px; backdrop-filter:blur(10px); }
    .sup-sec-title { font-family:"Orbitron",sans-serif; font-size:10px; font-weight:800; color:#00ff66; letter-spacing:0.16em; text-transform:uppercase; margin-bottom:20px; display:flex; align-items:center; gap:8px; }
    .sup-step { display:flex; gap:16px; align-items:flex-start; padding:16px; border-radius:12px; background:rgba(0,255,102,0.03); border:1px solid rgba(0,255,102,0.07); transition:all 0.2s; margin-bottom:10px; }
    .sup-step:hover { background:rgba(0,255,102,0.07); border-color:rgba(0,255,102,0.16); }
    .sup-num { width:32px; height:32px; border-radius:50%; flex-shrink:0; background:rgba(0,255,102,0.1); border:1px solid rgba(0,255,102,0.25); display:flex; align-items:center; justify-content:center; font-size:13px; font-weight:800; color:#00ff66; }
    .faq-item { border-bottom:1px solid rgba(255,255,255,0.05); padding:16px 0; }
    .faq-item:last-child { border-bottom:none; }
    .faq-q { font-size:14px; font-weight:700; color:#e2e8f0; margin-bottom:8px; }
    .faq-a { font-size:13px; color:#94a3b8; line-height:1.75; padding-left:20px; }
    .tip-box { background:rgba(56,189,248,0.04); border:1px solid rgba(56,189,248,0.12); border-radius:10px; padding:14px 18px; margin-bottom:10px; }
    </style>
    """)
    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    GUIDE = [
        ('Create Your Account', 'shield', 'Navigate to /register and fill in your details. Click "CREATE ACCOUNT" to register. Your password is securely hashed — we never store it in plain text.'),
        ('Log In', 'login', 'Go to /login and enter your registered email and password. On success you will land on the home dashboard.'),
        ('Browse Attack Categories', 'category', 'The home dashboard shows all available attack categories. Click any card to explore its scenarios.'),
        ('Pick a Scenario', 'play_circle', 'Inside a category page you will see scenarios with difficulty badges. Choose one and click it to begin.'),
        ('Read the Incident Briefing', 'article', 'Every simulation starts with a detailed incident briefing. Read it carefully — it contains critical context for your decision-making.'),
        ('Make Decisions', 'psychology', 'You will be presented with multiple-choice response options. Think like a security analyst — each choice is scored. Consider containment, eradication, and recovery.'),
        ('Review Feedback', 'feedback', 'After each choice the platform explains whether your decision was optimal and why. This is the core learning mechanism.'),
        ('Check Your Activity Log', 'history', 'Visit /activity to review your past sessions, scores, and completed scenarios. Track your improvement over time.'),
    ]

    FAQS = [
        ('Is the platform free to use?', 'Yes — the Cybersecurity Incident Response Simulator is completely free. Register an account and start practising immediately at no cost.'),
        ('Do I need prior cybersecurity knowledge?', 'No. Scenarios are graded Beginner to Advanced. Start with Beginner-level Phishing scenarios and work your way up.'),
        ('How is my score calculated?', 'Each decision point carries a point value. Optimal responses earn full points; partial or incorrect responses earn reduced or zero points. Your total is shown at the end.'),
        ('Can I redo a scenario?', 'Yes. You can replay any scenario as many times as you like. Each attempt is recorded separately in your Activity Log.'),
        ('Why was I redirected to the login page?', 'All pages except Login and Register require an active session. If your session expired or you are not logged in, you are automatically redirected to /login.'),
        ('How do I reset my password?', 'Password reset via email is on our roadmap. Currently, please contact the administrator via the Contact page for a manual reset.'),
        ('Are scenarios based on real incidents?', 'Scenarios are inspired by real-world attack patterns and industry frameworks (NIST, SANS). Names and specific details are fictional for training purposes.'),
        ('What browsers are supported?', 'Chrome, Edge, and Firefox (latest versions). Desktop is recommended for the best experience; mobile is supported.'),
        ('Is my password secure?', 'Yes. Passwords are hashed with bcrypt before storage. Plaintext passwords are never stored or logged anywhere.'),
        ('How do I report a bug?', 'Use the Submit Feedback page (/feedback) to report bugs, suggest improvements, or ask questions. We review all submissions.'),
    ]

    with ui.column().classes('page-container').style('gap:28px; padding-bottom:0;'):
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('Support').style('color:#00ff66; font-size:13px; font-weight:600;')

        # Hero
        with ui.element('div').style('width:100%; background:linear-gradient(135deg,rgba(0,255,102,0.07) 0%,rgba(0,20,10,0) 60%); border:1px solid rgba(0,255,102,0.12); border-radius:20px; padding:40px 48px;'):
            ui.html('<div style="font-family:\'Orbitron\',sans-serif;font-size:28px;font-weight:900;color:#fff;margin-bottom:10px;">Support Center</div>')
            ui.html('<div style="font-size:14px;color:#94a3b8;max-width:600px;line-height:1.8;">Step-by-step usage guides, tips, and answers to frequently asked questions to help you get the most out of the platform.</div>')

        # Guide
        with ui.element('div').classes('sup-card'):
            ui.html('<div class="sup-sec-title">&#128218; &nbsp;HOW TO USE THE PLATFORM</div>')
            for i, (title, icon, desc) in enumerate(GUIDE, 1):
                with ui.element('div').classes('sup-step'):
                    ui.html(f'<div class="sup-num">{i}</div>')
                    with ui.column().style('gap:4px;'):
                        with ui.row().style('align-items:center; gap:8px;'):
                            ui.icon(icon, size='16px').style('color:#00ff66;')
                            ui.label(title).style('font-size:13px; font-weight:700; color:#e2e8f0;')
                        ui.label(desc).style('font-size:12px; color:#64748b; line-height:1.6;')

        # Tips
        with ui.element('div').classes('sup-card'):
            ui.html('<div class="sup-sec-title">&#128161; &nbsp;TIPS FOR EFFECTIVE TRAINING</div>')
            for tip in [
                '<strong style="color:#e2e8f0;">Start Beginner first</strong> — even experienced users benefit from learning the platform\'s decision-making framework.',
                '<strong style="color:#e2e8f0;">Take notes</strong> — understanding <em>why</em> a choice is wrong is as valuable as knowing the right answer.',
                '<strong style="color:#e2e8f0;">Replay scenarios</strong> — improved scores on replays show real knowledge retention.',
                '<strong style="color:#e2e8f0;">Review your Activity Log</strong> regularly to identify patterns in your mistakes.',
                '<strong style="color:#e2e8f0;">Train in focused sessions</strong> — 30 to 60 minutes is optimal for maximum knowledge retention.',
            ]:
                with ui.element('div').classes('tip-box'):
                    ui.html(f'<div style="font-size:13px; color:#94a3b8; line-height:1.7;">{tip}</div>')

        # FAQ
        with ui.element('div').classes('sup-card'):
            ui.html('<div class="sup-sec-title">&#10067; &nbsp;FREQUENTLY ASKED QUESTIONS</div>')
            for q, a in FAQS:
                with ui.element('div').classes('faq-item'):
                    ui.html(f'<div class="faq-q"><span style="color:#00ff66;">Q.</span> {q}</div>')
                    ui.html(f'<div class="faq-a"><span style="color:#00ff66; font-weight:700;">A.</span> {a}</div>')

        # CTA
        with ui.element('div').style('background:rgba(56,189,248,0.05); border:1px solid rgba(56,189,248,0.15); border-radius:16px; padding:28px 32px; display:flex; gap:20px; align-items:center; flex-wrap:wrap;'):
            ui.icon('headset_mic', size='40px').style('color:#38bdf8;')
            with ui.column().style('gap:4px; flex:1;'):
                ui.label('Still need help?').style('font-size:16px; font-weight:700; color:#e2e8f0;')
                ui.label('Reach out via the Contact page or submit a feedback report.').style('font-size:13px; color:#64748b;')
            with ui.row().style('gap:10px;'):
                ui.button('Contact Us', on_click=lambda: ui.navigate.to('/contact')).props('color=blue-13 flat').style('font-size:12px;')
                ui.button('Submit Feedback', on_click=lambda: ui.navigate.to('/feedback')).props('color=green-13 flat').style('font-size:12px;')

    _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SUBMIT FEEDBACK
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/feedback')
def feedback_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html("""
    <style>
    .fb-card { background:rgba(5,18,12,0.80); border:1px solid rgba(0,255,102,0.10); border-radius:18px; padding:36px 40px; backdrop-filter:blur(12px); }
    .fb-sec-title { font-family:"Orbitron",sans-serif; font-size:10px; font-weight:800; color:#00ff66; letter-spacing:0.16em; text-transform:uppercase; margin-bottom:20px; display:flex; align-items:center; gap:8px; }
    </style>
    """)
    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    def handle_submit():
        if not name_input.value.strip():
            ui.notify('Please enter your name.', type='warning'); return
        if not email_input.value.strip() or '@' not in email_input.value:
            ui.notify('Please enter a valid email.', type='warning'); return
        if not message_input.value.strip():
            ui.notify('Please enter your message.', type='warning'); return
        form_col.set_visibility(False)
        success_col.set_visibility(True)

    with ui.column().classes('page-container').style('gap:28px; padding-bottom:0;'):
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('Submit Feedback').style('color:#00ff66; font-size:13px; font-weight:600;')

        with ui.row().style('width:100%; gap:24px; align-items:flex-start; flex-wrap:wrap;'):
            # Form
            with ui.element('div').classes('fb-card').style('flex:2; min-width:300px;'):
                ui.html('<div class="fb-sec-title">&#128172; &nbsp;SHARE YOUR FEEDBACK</div>')
                ui.html('<div style="font-size:13px;color:#64748b;margin-bottom:24px;">Your feedback helps us improve. Bug reports, feature requests, or general comments — we read everything.</div>')

                form_col = ui.column().style('gap:16px; width:100%;')
                with form_col:
                    with ui.row().style('width:100%; gap:16px; flex-wrap:wrap;'):
                        name_input = ui.input('Your Name').props('outlined dense dark color=green-13').style('flex:1; min-width:180px;')
                        email_input = ui.input('Email Address').props('outlined dense dark color=green-13').style('flex:1; min-width:180px;')
                    subject_input = ui.input('Subject').props('outlined dense dark color=green-13').style('width:100%;')

                    ui.label('Feedback Type').style('font-size:11px; font-weight:700; color:#475569; letter-spacing:0.08em; text-transform:uppercase;')
                    category_select = ui.select(
                        options=['Bug Report', 'Feature Request', 'General Feedback', 'Scenario Issue', 'UI Feedback'],
                        value='General Feedback'
                    ).props('outlined dense dark color=green-13').style('width:100%;')

                    message_input = ui.textarea('Message (describe in detail)').props('outlined dark color=green-13 rows=6').style('width:100%;')

                    ui.label('Overall Rating').style('font-size:11px; font-weight:700; color:#475569; letter-spacing:0.08em; text-transform:uppercase;')
                    with ui.row().style('align-items:center; gap:4px;'):
                        for star in range(1, 6):
                            ui.icon('star', size='24px').style('color:#f59e0b; cursor:pointer;')

                    ui.button('Submit Feedback', on_click=handle_submit).props('color=green-13 unelevated size=lg icon=send').style('width:100%; font-size:13px; font-weight:700;')

                success_col = ui.column().style('gap:16px; align-items:center; padding:40px 0; width:100%;')
                success_col.set_visibility(False)
                with success_col:
                    ui.icon('check_circle', size='64px').style('color:#00ff66;')
                    ui.label('Feedback Received!').style('font-family:"Orbitron",sans-serif; font-size:20px; font-weight:900; color:#ffffff;')
                    ui.label('Thank you for helping us improve. We will review your submission shortly.').style('font-size:14px; color:#94a3b8; text-align:center; max-width:400px;')
                    ui.button('Go to Home', on_click=lambda: ui.navigate.to('/')).props('color=green-13 flat')

            # Info sidebar
            with ui.column().style('flex:1; min-width:260px; gap:16px;'):
                with ui.element('div').classes('fb-card'):
                    ui.html('<div class="fb-sec-title">&#128203; &nbsp;WHAT TO INCLUDE</div>')
                    for icon, tip in [
                        ('bug_report', 'For bugs: describe what you did, what you expected, and what happened.'),
                        ('lightbulb', 'For features: explain the problem and your proposed solution.'),
                        ('rate_review', 'For general: any praise, criticism, or suggestions are welcome.'),
                        ('screenshot_monitor', 'Include the page or scenario name where the issue occurred.'),
                    ]:
                        with ui.row().style('gap:10px; align-items:flex-start; margin-bottom:12px;'):
                            ui.icon(icon, size='18px').style('color:#00ff66; flex-shrink:0; margin-top:2px;')
                            ui.label(tip).style('font-size:12px; color:#64748b; line-height:1.6;')

                with ui.element('div').classes('fb-card'):
                    ui.html('<div class="fb-sec-title">&#9201; &nbsp;RESPONSE TIMES</div>')
                    for label, val in [
                        ('Bug Reports', '24 – 48 hours'),
                        ('Feature Requests', '3 – 5 business days'),
                        ('General Queries', '1 – 3 business days'),
                    ]:
                        with ui.row().style('justify-content:space-between; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.04);'):
                            ui.label(label).style('font-size:12px; color:#64748b;')
                            ui.label(val).style('font-size:12px; font-weight:700; color:#00ff66;')

    _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: CONTACT US
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/contact')
def contact_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html("""
    <style>
    .ct-card { background:rgba(5,18,12,0.78); border:1px solid rgba(0,255,102,0.09); border-radius:16px; padding:28px 32px; backdrop-filter:blur(10px); }
    .ct-sec-title { font-family:"Orbitron",sans-serif; font-size:10px; font-weight:800; color:#00ff66; letter-spacing:0.16em; text-transform:uppercase; margin-bottom:18px; display:flex; align-items:center; gap:8px; }
    .ct-info-row { display:flex; gap:14px; align-items:flex-start; padding:14px 0; border-bottom:1px solid rgba(255,255,255,0.05); }
    .ct-info-row:last-child { border-bottom:none; }
    .ct-icon-box { width:40px; height:40px; border-radius:10px; flex-shrink:0; display:flex; align-items:center; justify-content:center; background:rgba(0,255,102,0.08); border:1px solid rgba(0,255,102,0.18); }
    .ct-label { font-size:11px; color:#475569; font-weight:700; text-transform:uppercase; letter-spacing:0.07em; margin-bottom:3px; }
    .ct-value { font-size:14px; color:#e2e8f0; font-weight:600; line-height:1.5; }
    .ct-subvalue { font-size:12px; color:#64748b; margin-top:2px; }
    .ct-map { width:100%; height:200px; border-radius:12px; background:linear-gradient(135deg,rgba(0,255,102,0.04) 0%,rgba(15,23,42,0.8) 100%); border:1px solid rgba(0,255,102,0.12); display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; }
    </style>
    """)
    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    def send_message():
        if not ct_name.value.strip() or not ct_email.value.strip() or not ct_msg.value.strip():
            ui.notify('Please fill in all fields.', type='warning'); return
        ct_form.set_visibility(False)
        ct_success.set_visibility(True)

    with ui.column().classes('page-container').style('gap:28px; padding-bottom:0;'):
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('Contact Us').style('color:#00ff66; font-size:13px; font-weight:600;')

        # Hero
        with ui.element('div').style('width:100%; background:linear-gradient(135deg,rgba(0,255,102,0.07) 0%,rgba(0,20,10,0) 60%); border:1px solid rgba(0,255,102,0.12); border-radius:20px; padding:40px 48px;'):
            ui.html('<div style="font-family:\'Orbitron\',sans-serif;font-size:28px;font-weight:900;color:#fff;margin-bottom:8px;">Get In Touch</div>')
            ui.html('<div style="font-size:14px;color:#94a3b8;line-height:1.8;">Have questions, feedback, or want to collaborate? Reach out — we would love to hear from you.</div>')

        with ui.row().style('width:100%; gap:24px; align-items:flex-start; flex-wrap:wrap;'):
            # Info
            with ui.column().style('flex:1; min-width:280px; gap:16px;'):
                with ui.element('div').classes('ct-card'):
                    ui.html('<div class="ct-sec-title">&#128205; &nbsp;CONTACT INFORMATION</div>')
                    for icon, label, value, sub in [
                        ('location_on', 'Address',
                         '40, Shree Sampada Row Houses and Bungalows',
                         'Chhota Bangarda Road, Indore, Madhya Pradesh \u2013 452005'),
                        ('phone', 'Phone', '+91 98263 XXXXX', 'Available Mon\u2013Sat, 10 AM \u2013 6 PM IST'),
                        ('email', 'Email', 'tejasva.dev@outlook.com', 'We reply within 1\u20132 business days'),
                        ('link', 'GitHub',
                         'github.com/Tejasvasharma062005',
                         'Project source code and contributions'),
                        ('badge', 'LinkedIn',
                         'linkedin.com/in/tejasva-sharma52',
                         'Connect professionally'),
                    ]:
                        with ui.element('div').classes('ct-info-row'):
                            with ui.element('div').classes('ct-icon-box'):
                                ui.icon(icon, size='20px').style('color:#00ff66;')
                            with ui.column().style('gap:2px;'):
                                ui.html(f'<div class="ct-label">{label}</div>')
                                ui.html(f'<div class="ct-value">{value}</div>')
                                if sub:
                                    ui.html(f'<div class="ct-subvalue">{sub}</div>')

                # Map placeholder
                with ui.element('div').classes('ct-card'):
                    ui.html('<div class="ct-sec-title">&#128506;&#65039; &nbsp;LOCATION</div>')
                    with ui.element('div').classes('ct-map'):
                        ui.icon('map', size='48px').style('color:rgba(0,255,102,0.3);')
                        ui.html('<div style="font-size:13px;color:#475569;text-align:center;line-height:1.6;">Chhota Bangarda Road, Indore<br>Madhya Pradesh, India \u2013 452005</div>')

                    # Business hours
                    with ui.element('div').style('margin-top:16px;'):
                        ui.html('<div style="font-size:10px;font-weight:700;color:#475569;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:10px;">BUSINESS HOURS</div>')
                        for day, hours, color in [
                            ('Monday \u2013 Friday', '10:00 AM \u2013 6:00 PM IST', '#00ff66'),
                            ('Saturday', '10:00 AM \u2013 2:00 PM IST', '#f59e0b'),
                            ('Sunday', 'Closed', '#f43f5e'),
                        ]:
                            with ui.row().style('justify-content:space-between; margin-bottom:6px;'):
                                ui.label(day).style('font-size:12px; color:#64748b;')
                                ui.label(hours).style(f'font-size:12px; font-weight:700; color:{color};')

            # Message form
            with ui.element('div').classes('ct-card').style('flex:1.4; min-width:300px;'):
                ui.html('<div class="ct-sec-title">&#9993;&#65039; &nbsp;SEND A MESSAGE</div>')

                ct_form = ui.column().style('gap:14px; width:100%;')
                with ct_form:
                    with ui.row().style('gap:14px; flex-wrap:wrap; width:100%;'):
                        ct_name = ui.input('Your Name').props('outlined dense dark color=green-13').style('flex:1; min-width:160px;')
                        ct_email = ui.input('Email').props('outlined dense dark color=green-13').style('flex:1; min-width:160px;')
                    ct_subject = ui.input('Subject').props('outlined dense dark color=green-13').style('width:100%;')
                    ct_msg = ui.textarea('Your Message').props('outlined dark color=green-13 rows=6').style('width:100%;')
                    ui.button('Send Message', on_click=send_message).props('color=green-13 unelevated icon=send').style('width:100%; font-weight:700;')

                ct_success = ui.column().style('align-items:center; gap:12px; padding:30px 0; width:100%;')
                ct_success.set_visibility(False)
                with ct_success:
                    ui.icon('mark_email_read', size='56px').style('color:#00ff66;')
                    ui.label('Message Sent!').style('font-family:"Orbitron",sans-serif; font-size:18px; font-weight:800; color:#fff;')
                    ui.label('We will get back to you within 1\u20132 business days.').style('font-size:13px; color:#64748b; text-align:center;')
                    ui.button('Back to Home', on_click=lambda: ui.navigate.to('/')).props('color=green-13 flat')

    _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: AFFILIATES
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/affiliates')
def affiliates_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html("""
    <style>
    .aff-card { background:rgba(5,18,12,0.75); border:1px solid rgba(0,255,102,0.09); border-radius:16px; padding:30px 34px; backdrop-filter:blur(10px); }
    .aff-sec-title { font-family:"Orbitron",sans-serif; font-size:10px; font-weight:800; color:#00ff66; letter-spacing:0.16em; text-transform:uppercase; margin-bottom:18px; display:flex; align-items:center; gap:8px; }
    .aff-tier { border-radius:14px; padding:24px 28px; margin-bottom:14px; border:1px solid; }
    .aff-perk { display:flex; gap:10px; align-items:flex-start; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.04); }
    .aff-perk:last-child { border-bottom:none; }
    </style>
    """)
    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    TIERS = [
        ('\U0001f947 Gold Partner', '#f59e0b', 'rgba(245,158,11,0.06)', 'rgba(245,158,11,0.20)',
         ['Featured logo placement on the home dashboard', 'Co-branded scenario development', 'Monthly performance reports', 'Dedicated support channel', 'Early access to new features & beta scenarios']),
        ('\U0001f948 Silver Partner', '#94a3b8', 'rgba(148,163,184,0.05)', 'rgba(148,163,184,0.18)',
         ['Logo in footer and affiliates page', 'Scenario co-development opportunities', 'Quarterly performance reports', 'Priority support']),
        ('\U0001f949 Bronze Partner', '#cd7c2b', 'rgba(205,124,43,0.05)', 'rgba(205,124,43,0.16)',
         ['Mention in the affiliates page', 'Access to usage analytics', 'Standard support response times']),
    ]

    with ui.column().classes('page-container').style('gap:28px; padding-bottom:0;'):
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('Affiliates').style('color:#00ff66; font-size:13px; font-weight:600;')

        # Hero
        with ui.element('div').style('width:100%; background:linear-gradient(135deg,rgba(0,255,102,0.07) 0%,rgba(0,20,10,0) 60%); border:1px solid rgba(0,255,102,0.12); border-radius:20px; padding:40px 48px;'):
            ui.html('<div style="font-family:\'Orbitron\',sans-serif;font-size:28px;font-weight:900;color:#fff;margin-bottom:8px;">Affiliate Programme</div>')
            ui.html('<div style="font-size:14px;color:#94a3b8;max-width:620px;line-height:1.8;">Partner with us to promote cybersecurity education. Whether you are an academic institution, a security firm, or a content creator \u2014 we have a tier for you.</div>')

        with ui.row().style('width:100%; gap:24px; align-items:flex-start; flex-wrap:wrap;'):
            # Tiers
            with ui.element('div').classes('aff-card').style('flex:2; min-width:300px;'):
                ui.html('<div class="aff-sec-title">&#129309; &nbsp;PARTNERSHIP TIERS</div>')
                for tier_name, color, bg, border, perks in TIERS:
                    with ui.element('div').classes('aff-tier').style(f'background:{bg}; border-color:{border};'):
                        ui.html(f'<div style="font-size:16px;font-weight:800;color:{color};margin-bottom:14px;">{tier_name}</div>')
                        for perk in perks:
                            with ui.element('div').classes('aff-perk'):
                                ui.icon('check_circle', size='16px').style(f'color:{color}; flex-shrink:0; margin-top:2px;')
                                ui.label(perk).style('font-size:13px; color:#94a3b8;')

            # Apply + reach
            with ui.column().style('flex:1; min-width:260px; gap:16px;'):
                with ui.element('div').classes('aff-card'):
                    ui.html('<div class="aff-sec-title">&#9989; &nbsp;WHO CAN APPLY</div>')
                    for icon, label in [
                        ('school', 'Academic Institutions & Universities'),
                        ('business', 'Cybersecurity Firms & Consultancies'),
                        ('campaign', 'Content Creators & Educators'),
                        ('group', 'Tech Communities & Student Clubs'),
                        ('verified', 'Individual Security Professionals'),
                    ]:
                        with ui.row().style('gap:10px; align-items:center; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.04);'):
                            ui.icon(icon, size='16px').style('color:#00ff66;')
                            ui.label(label).style('font-size:13px; color:#94a3b8;')

                with ui.element('div').classes('aff-card'):
                    ui.html('<div class="aff-sec-title">&#128233; &nbsp;HOW TO APPLY</div>')
                    ui.html('<div style="font-size:13px;color:#64748b;line-height:1.7;margin-bottom:16px;">Send us a message via the Contact page, mentioning your organisation, the tier you are interested in, and how you plan to promote the platform.</div>')
                    ui.button('Contact Us to Apply', on_click=lambda: ui.navigate.to('/contact')).props('color=green-13 unelevated icon=send').style('width:100%; font-weight:700;')

                with ui.element('div').classes('aff-card'):
                    ui.html('<div class="aff-sec-title">&#128202; &nbsp;PLATFORM REACH</div>')
                    for label, val, color in [
                        ('Registered Users', '500+', '#00ff66'),
                        ('Scenarios Available', '20+', '#38bdf8'),
                        ('Attack Categories', '6+', '#f59e0b'),
                        ('Countries Reached', '10+', '#a78bfa'),
                    ]:
                        with ui.row().style('justify-content:space-between; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.04);'):
                            ui.label(label).style('font-size:12px; color:#64748b;')
                            ui.label(val).style(f'font-size:13px; font-weight:800; color:{color};')

    _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: PRIVACY POLICY
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/privacy')
def privacy_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html("""
    <style>
    .prv-card { background:rgba(5,18,12,0.75); border:1px solid rgba(0,255,102,0.09); border-radius:16px; padding:32px 36px; backdrop-filter:blur(10px); }
    .prv-h1 { font-family:"Orbitron",sans-serif; font-size:18px; font-weight:900; color:#ffffff; margin-bottom:10px; }
    .prv-h2 { font-family:"Orbitron",sans-serif; font-size:10px; font-weight:800; color:#00ff66; letter-spacing:0.14em; text-transform:uppercase; margin:28px 0 12px 0; display:flex; align-items:center; gap:8px; }
    .prv-p { font-size:13px; color:#94a3b8; line-height:1.85; margin-bottom:10px; }
    .prv-li { display:flex; gap:10px; align-items:flex-start; margin-bottom:8px; }
    .prv-dot { width:5px; height:5px; border-radius:50%; background:#00ff66; flex-shrink:0; margin-top:7px; }
    </style>
    """)
    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    SECTIONS = [
        ('&#128203; 1. INFORMATION WE COLLECT', [
            ('Account Registration Data',
             'When you register we collect: first name, last name, email address, password (stored as a bcrypt hash — never in plaintext), gender, and age. This is required to create and manage your account.'),
            ('Usage and Activity Data',
             'We collect data about your interactions with the platform — specifically which scenarios you attempt, your scores, completion status, and session timestamps. This data is stored in your personal Activity Log.'),
            ('Feedback Data',
             'If you submit feedback via the /feedback page or contact us via /contact, we receive your name, email, and message content for the purpose of responding to your enquiry.'),
            ('No Third-Party Tracking',
             'We do not use third-party analytics, advertising networks, or tracking cookies of any kind. No personal data is shared with external services.'),
        ]),
        ('&#128274; 2. HOW WE USE YOUR INFORMATION', [
            ('Authentication',
             'Your email and hashed password are used exclusively to verify your identity at login and to maintain your secure session.'),
            ('Progress Tracking',
             'Your simulation data is used to populate your Activity Log and calculate your performance metrics within the platform.'),
            ('Responding to Enquiries',
             'Contact and feedback form data is used solely to respond to your message. We do not send unsolicited marketing emails.'),
            ('Platform Improvement',
             'Aggregated, anonymised usage patterns may be reviewed to improve platform content, scenario quality, and user experience.'),
        ]),
        ('&#128737;&#65039; 3. DATA SECURITY', [
            ('Password Hashing',
             'All passwords are hashed using bcrypt with a secure cost factor before storage. Plaintext passwords are never stored, logged, or transmitted.'),
            ('Session Management',
             'Sessions are managed server-side using NiceGUI\'s secure storage layer. Session data is invalidated immediately on logout.'),
            ('Database Security',
             'User data is stored in a MySQL database accessible only to the application server process. No direct external database connections are permitted.'),
            ('Deployment Responsibility',
             'This platform is designed for local or controlled network use. If deployed publicly, the administrator is responsible for implementing HTTPS, firewall rules, and appropriate server hardening.'),
        ]),
        ('&#128194; 4. DATA RETENTION', [
            ('Account and Activity Data',
             'Your account details and simulation history are retained for as long as your account remains active on the platform.'),
            ('Deletion Requests',
             'You may request complete deletion of your account and all associated data by contacting us via the Contact page. Requests will be processed within 7 business days.'),
        ]),
        ('&#127850; 5. COOKIES', [
            ('Session Cookie',
             'The platform uses a single, strictly necessary session cookie to maintain your login state. This cookie contains no personally identifiable information and is deleted when your session ends or you log out.'),
            ('No Non-Essential Cookies',
             'We do not use advertising, analytics, social media, or any other non-essential cookies.'),
        ]),
        ('&#128100; 6. YOUR RIGHTS', [
            ('Access',
             'You have the right to access the personal data we hold about you. Your account information and activity history are visible within the platform at any time.'),
            ('Correction',
             'If any personal data we hold about you is inaccurate, please contact us to request a correction.'),
            ('Deletion',
             'You have the right to request deletion of your personal data at any time. See Section 4 for details.'),
            ('Data Portability',
             'Upon written request, we can provide a summary of your account and activity data in a human-readable format.'),
        ]),
        ('&#128279; 7. THIRD-PARTY LINKS', [
            ('External Links',
             'The platform may contain links to external websites such as GitHub and LinkedIn. We are not responsible for the privacy practices of those sites and encourage you to review their respective policies.'),
        ]),
        ('&#128221; 8. CHANGES TO THIS POLICY', [
            ('Policy Updates',
             'We may update this Privacy Policy from time to time. Material changes will be noted on this page with an updated effective date. Continued use of the platform after changes constitutes acceptance of the revised policy.'),
        ]),
    ]

    with ui.column().classes('page-container').style('gap:24px; padding-bottom:0;'):
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('Privacy Policy').style('color:#00ff66; font-size:13px; font-weight:600;')

        with ui.element('div').classes('prv-card'):
            ui.html('<div class="prv-h1">&#128272; Privacy Policy</div>')
            ui.html('<div style="font-size:13px;color:#475569;margin-bottom:4px;">Cybersecurity Incident Response Simulator</div>')
            ui.html('<div style="font-size:12px;color:#334155;margin-bottom:20px;">Effective Date: 1 July 2026 &nbsp;&middot;&nbsp; Last Updated: 13 July 2026</div>')
            ui.html('<div class="prv-p">This Privacy Policy explains how the Cybersecurity Incident Response Simulator (\u201cthe Platform\u201d, \u201cwe\u201d, \u201cus\u201d) collects, uses, stores, and protects information about you (\u201cthe User\u201d) when you use this platform. By creating an account and using the platform, you agree to the terms described in this policy.</div>')

            for section_title, items in SECTIONS:
                ui.html(f'<div class="prv-h2">{section_title}</div>')
                for item_title, item_text in items:
                    ui.html(f'<div class="prv-p"><strong style="color:#e2e8f0;">{item_title}:</strong> {item_text}</div>')

            ui.html('<div class="prv-h2">&#128236; CONTACT</div>')
            ui.html('<div class="prv-p">If you have questions or concerns about this Privacy Policy, please contact us through the <a href="/contact" style="color:#00ff66;">Contact page</a> or visit the <a href="/support" style="color:#00ff66;">Support centre</a>.</div>')

    _footer()
