"""Patch script: replaces about_page() (lines 467-798) in main.py with new project-focused version."""

NEW_FUNC = '''\
@ui.page('/about')
def about_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html(\'\'\'
    <style>
    .ab-hero {
        width: 100%;
        background: linear-gradient(135deg,
            rgba(0,255,102,0.08) 0%, rgba(0,40,20,0) 55%, rgba(56,189,248,0.04) 100%);
        border: 1px solid rgba(0,255,102,0.14);
        border-radius: 24px;
        padding: 56px 56px 48px 56px;
        position: relative; overflow: hidden;
        backdrop-filter: blur(14px);
    }
    .ab-hero::before {
        content: ""; position: absolute; top: -60px; right: -60px;
        width: 320px; height: 320px; border-radius: 50%;
        background: radial-gradient(circle, rgba(0,255,102,0.08) 0%, transparent 70%);
        pointer-events: none;
    }
    .ab-project-badge {
        display: inline-flex; align-items: center; gap: 6px;
        padding: 5px 14px; border-radius: 20px;
        background: rgba(0,255,102,0.08); border: 1px solid rgba(0,255,102,0.22);
        font-size: 11px; font-weight: 700; color: #00ff66;
        letter-spacing: 0.10em; font-family: "Orbitron", sans-serif; margin-bottom: 20px;
    }
    .ab-project-title {
        font-family: "Orbitron", sans-serif; font-size: 36px; font-weight: 900;
        color: #ffffff; letter-spacing: 0.04em; line-height: 1.15; margin-bottom: 16px;
    }
    .ab-project-title span { color: #00ff66; }
    .ab-project-desc {
        font-size: 15px; color: #94a3b8; line-height: 1.8;
        max-width: 720px; margin-bottom: 32px;
    }
    .ab-stat-pill {
        display: flex; flex-direction: column; align-items: center; gap: 2px;
        padding: 18px 28px; border-radius: 16px;
        background: rgba(0,255,102,0.04); border: 1px solid rgba(0,255,102,0.12);
        min-width: 110px;
    }
    .ab-stat-val { font-family:"Orbitron",sans-serif; font-size:26px; font-weight:900; }
    .ab-stat-lbl { font-size:10px; color:#475569; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; }
    .ab-card {
        background: rgba(5,18,12,0.75); border: 1px solid rgba(0,255,102,0.09);
        border-radius: 18px; padding: 30px 34px; backdrop-filter: blur(10px);
    }
    .ab-sec-title {
        font-family:"Orbitron",sans-serif; font-size:10px; font-weight:800;
        color:#00ff66; letter-spacing:0.16em; text-transform:uppercase;
        margin-bottom:20px; display:flex; align-items:center; gap:8px;
    }
    .ab-feature {
        display:flex; gap:16px; align-items:flex-start; padding:16px;
        border-radius:12px; background:rgba(0,255,102,0.03);
        border:1px solid rgba(0,255,102,0.07); transition:all 0.25s;
    }
    .ab-feature:hover { background:rgba(0,255,102,0.07); border-color:rgba(0,255,102,0.18); transform:translateX(4px); }
    .ab-feature-icon { width:40px; height:40px; border-radius:10px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
    .ab-feature-title { font-size:14px; font-weight:700; color:#e2e8f0; margin-bottom:4px; }
    .ab-feature-desc { font-size:12px; color:#64748b; line-height:1.6; }
    .ab-tech-tag {
        display:inline-flex; align-items:center; gap:5px; padding:6px 14px;
        border-radius:8px; background:rgba(15,23,42,0.7);
        border:1px solid rgba(56,189,248,0.15); color:#38bdf8;
        font-size:12px; font-weight:600; transition:all 0.2s;
    }
    .ab-tech-tag:hover { border-color:rgba(56,189,248,0.4); background:rgba(56,189,248,0.07); }
    .ab-timeline-item { display:flex; gap:16px; align-items:flex-start; padding:14px 0; border-bottom:1px solid rgba(255,255,255,0.04); }
    .ab-timeline-item:last-child { border-bottom:none; }
    .ab-tl-dot { width:10px; height:10px; border-radius:50%; background:#00ff66; margin-top:4px; flex-shrink:0; box-shadow:0 0 8px rgba(0,255,102,0.6); }
    .ab-tl-phase { font-size:13px; font-weight:700; color:#e2e8f0; margin-bottom:2px; }
    .ab-tl-detail { font-size:12px; color:#64748b; }
    .ab-creator-card {
        background: linear-gradient(135deg, rgba(0,255,102,0.05) 0%, rgba(5,18,12,0.9) 100%);
        border: 1px solid rgba(0,255,102,0.15); border-radius: 20px;
        padding: 36px 40px; display: flex; gap: 32px; align-items: flex-start;
        flex-wrap: wrap; backdrop-filter: blur(12px);
    }
    .ab-avatar {
        width:88px; height:88px; border-radius:50%;
        background:linear-gradient(135deg,#00ff66,#00cc52);
        display:flex; align-items:center; justify-content:center;
        font-family:"Orbitron",sans-serif; font-size:28px; font-weight:900; color:#010403;
        flex-shrink:0; box-shadow:0 0 30px rgba(0,255,102,0.3); border:3px solid rgba(0,255,102,0.35);
    }
    .ab-social-pill {
        display:inline-flex; align-items:center; gap:6px; padding:7px 16px; border-radius:30px;
        border:1px solid rgba(0,255,102,0.22); background:rgba(0,255,102,0.04);
        color:#00ff66; text-decoration:none; font-size:12px; font-weight:700; transition:all 0.2s;
    }
    .ab-social-pill:hover { background:rgba(0,255,102,0.10); border-color:rgba(0,255,102,0.45); box-shadow:0 0 14px rgba(0,255,102,0.2); }
    .ab-skill-tag {
        display:inline-flex; align-items:center; padding:4px 12px; border-radius:16px;
        background:rgba(0,255,102,0.05); border:1px solid rgba(0,255,102,0.14);
        color:#a3e6c1; font-size:11px; font-weight:600;
    }
    </style>
    \'\'\')

    user_name = nicegui_app.storage.user.get('user_name', '')
    _navbar(user_name)

    TECH_STACK = [
        ('Python 3.12', 'language', '#00ff66'),
        ('FastAPI', 'bolt', '#00ff66'),
        ('NiceGUI', 'palette', '#38bdf8'),
        ('MySQL', 'storage', '#f59e0b'),
        ('SQLAlchemy', 'layers', '#a78bfa'),
        ('Bcrypt', 'lock', '#f43f5e'),
        ('Uvicorn', 'rocket_launch', '#00ffcc'),
        ('REST APIs', 'api', '#38bdf8'),
        ('Session Auth', 'vpn_key', '#f59e0b'),
    ]

    FEATURES = [
        ('shield', '#00ff66', 'rgba(0,255,102,0.08)',
         'Multi-Vector Attack Simulations',
         'Hands-on scenarios covering Phishing, Ransomware, Network Intrusion, '
         'Insider Threats, and more — all interactive and guided.'),
        ('manage_accounts', '#38bdf8', 'rgba(56,189,248,0.08)',
         'Secure User Authentication',
         'Full registration, login, and session management with bcrypt password '
         'hashing, form validation, and auth guards on every protected page.'),
        ('analytics', '#f59e0b', 'rgba(245,158,11,0.08)',
         'Real-Time Progress Tracking',
         'Live score computation, scenario completion status, and a dedicated '
         'Activity Log page with a full session history per user.'),
        ('category', '#a78bfa', 'rgba(167,139,250,0.08)',
         'Categorised Attack Library',
         'Scenarios are grouped by attack category with difficulty ratings, '
         'scenario counts, and rich descriptions — easily browsable.'),
        ('terminal', '#00ffcc', 'rgba(0,255,204,0.08)',
         'Interactive Sandbox Environment',
         'Each scenario runs inside a dedicated simulation page with a '
         'step-by-step decision engine, hints system, and live feedback.'),
        ('dark_mode', '#f43f5e', 'rgba(244,63,94,0.08)',
         'Premium Dark-Mode UI',
         'Glassmorphism cards, Orbitron typography, smooth micro-animations, '
         'sticky navbar, and a consistent design system across every page.'),
    ]

    TIMELINE = [
        ('Project Conception', 'Identified the gap in interactive cybersecurity training; defined scope and tech stack.'),
        ('Core Architecture', 'FastAPI + NiceGUI monolith, SQLAlchemy ORM, MySQL schema, shared CSS design system.'),
        ('Auth System', 'Registration, login, session management with bcrypt hashing and auth guards.'),
        ('Scenario Engine', 'Attack categories, scenario data model, step-by-step simulation logic and scoring.'),
        ('UI Polish', 'Glassmorphism cards, animations, multi-column footer, About page, Activity Log.'),
        ('Ongoing', 'More scenarios, leaderboards, and reporting dashboards planned.'),
    ]

    CREATOR_SKILLS = ['Python', 'FastAPI', 'NiceGUI', 'MySQL', 'LangChain', 'GenAI', 'Machine Learning', 'FAISS']

    with ui.column().classes('page-container').style('gap:36px; padding-bottom:0;'):

        # Breadcrumb
        with ui.row().style('align-items:center; gap:8px;'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.label('\u203a').style('color:#334155; font-size:13px;')
            ui.label('About Us').style('color:#00ff66; font-size:13px; font-weight:600;')

        # ── PROJECT HERO
        with ui.element('div').classes('ab-hero'):
            ui.html('<div class="ab-project-badge">\U0001f6e1\ufe0f &nbsp;OPEN-SOURCE PROJECT</div>')
            ui.html(
                '<div class="ab-project-title">'
                'Cybersecurity Incident<br>'
                '<span>Response Simulator</span>'
                '</div>'
            )
            ui.html(
                '<div class="ab-project-desc">'
                'A full-stack, interactive cybersecurity training platform that lets users '
                'experience and respond to real-world attack scenarios in a safe, guided '
                'sandbox environment. Built with Python, FastAPI, and NiceGUI &mdash; designed '
                'to make cybersecurity education engaging, practical, and accessible to everyone.'
                '</div>'
            )
            with ui.row().style('gap:14px; flex-wrap:wrap;'):
                for val, lbl, color in [
                    ('6+', 'Attack Categories', '#00ff66'),
                    ('20+', 'Scenarios', '#38bdf8'),
                    ('100%', 'Interactive', '#f59e0b'),
                    ('v2.1', 'Current Version', '#a78bfa'),
                ]:
                    with ui.element('div').classes('ab-stat-pill'):
                        ui.label(val).classes('ab-stat-val').style(f'color:{color};')
                        ui.label(lbl).classes('ab-stat-lbl')

        # ── MISSION
        with ui.element('div').classes('ab-card'):
            ui.html('<div class="ab-sec-title">\U0001f3af &nbsp;OUR MISSION</div>')
            ui.html(
                '<p style="font-size:14px; color:#94a3b8; line-height:1.85; margin:0;">'
                'Traditional cybersecurity training is often dry, theoretical, and disconnected from '
                'real-world scenarios. The <strong style="color:#e2e8f0;">Cybersecurity Incident Response Simulator</strong> '
                'was built to change that. We believe the best way to learn security is by <em>doing</em> &mdash; '
                'making real-time decisions under simulated pressure, understanding the consequences of each '
                'choice, and building muscle memory that separates a prepared responder from an unprepared one.<br><br>'
                'Whether you are a student, a developer, or a security enthusiast, this platform gives you '
                'a hands-on arena to sharpen your incident response skills across the most common attack vectors '
                'in today\'s threat landscape.'
                '</p>'
            )

        # ── KEY FEATURES
        with ui.element('div').classes('ab-card'):
            ui.html('<div class="ab-sec-title">\u26a1 &nbsp;KEY FEATURES</div>')
            with ui.element('div').style('display:flex; flex-direction:column; gap:12px;'):
                for icon, color, bg, title, desc in FEATURES:
                    with ui.element('div').classes('ab-feature'):
                        with ui.element('div').classes('ab-feature-icon').style(f'background:{bg};'):
                            ui.icon(icon, size='20px').style(f'color:{color};')
                        with ui.column().style('gap:3px;'):
                            ui.html(f'<div class="ab-feature-title">{title}</div>')
                            ui.html(f'<div class="ab-feature-desc">{desc}</div>')

        # ── TECH STACK + TIMELINE
        with ui.row().style('width:100%; gap:24px; align-items:flex-start; flex-wrap:wrap;'):

            with ui.element('div').classes('ab-card').style('flex:1; min-width:280px;'):
                ui.html('<div class="ab-sec-title">\U0001f527 &nbsp;TECH STACK</div>')
                with ui.element('div').style('display:flex; flex-wrap:wrap; gap:8px;'):
                    for name, icon, color in TECH_STACK:
                        with ui.element('span').classes('ab-tech-tag'):
                            ui.icon(icon, size='14px').style(f'color:{color};')
                            ui.label(name)

            with ui.element('div').classes('ab-card').style('flex:1; min-width:280px;'):
                ui.html('<div class="ab-sec-title">\U0001f4c5 &nbsp;BUILD TIMELINE</div>')
                with ui.column().style('gap:0;'):
                    for phase, detail in TIMELINE:
                        with ui.element('div').classes('ab-timeline-item'):
                            ui.element('div').classes('ab-tl-dot')
                            with ui.column().style('gap:2px;'):
                                ui.html(f'<div class="ab-tl-phase">{phase}</div>')
                                ui.html(f'<div class="ab-tl-detail">{detail}</div>')

        # ── MEET THE CREATOR
        with ui.element('div').classes('ab-creator-card'):
            with ui.element('div').classes('ab-avatar'):
                ui.label('TS')

            with ui.column().style('gap:12px; flex:1;'):
                ui.html('<div class="ab-sec-title" style="margin-bottom:6px;">\U0001f468\u200d\U0001f4bb &nbsp;MEET THE CREATOR</div>')
                with ui.column().style('gap:4px;'):
                    ui.html(
                        '<div style="font-family:\'Orbitron\',sans-serif; font-size:22px; '
                        'font-weight:900; color:#ffffff; letter-spacing:0.05em;">Tejasva Sharma</div>'
                    )
                    ui.html(
                        '<div style="font-size:14px; color:#00ff66; font-weight:600;">'
                        'Creator &amp; Developer &nbsp;&middot;&nbsp; Python Intern @ Yash Technologies'
                        '</div>'
                    )
                    ui.html(
                        '<div style="font-size:12px; color:#475569;">'
                        '\U0001f4cd Indore, Madhya Pradesh &nbsp;&middot;&nbsp; '
                        'B.Tech CSE Final Year &mdash; Medicaps University (CGPA: 7.86)'
                        '</div>'
                    )

                with ui.element('div').style('display:flex; flex-wrap:wrap; gap:6px;'):
                    for sk in CREATOR_SKILLS:
                        ui.html(f'<span class="ab-skill-tag">{sk}</span>')

                with ui.row().style('gap:10px; flex-wrap:wrap;'):
                    ui.html(
                        '<a href="https://www.linkedin.com/in/tejasva-sharma52/" '
                        'target="_blank" class="ab-social-pill">\U0001f517 LinkedIn</a>'
                    )
                    ui.html(
                        '<a href="https://github.com/Tejasvasharma062005" '
                        'target="_blank" class="ab-social-pill">\U0001f419 GitHub</a>'
                    )

    _footer()

'''

with open('backend/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# about_page() is lines 467-798 (1-indexed), i.e. indices 466-797
before = lines[:466]
after  = lines[798:]

combined = before + [NEW_FUNC] + after
with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.writelines(combined)

print(f'Done. Total lines: {len(combined)}')
