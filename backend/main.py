"""
Cybersecurity Incident Response Simulator — Main Application
Multi-page NiceGUI + FastAPI platform with authentication, attack categories, and interactive simulations.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from nicegui import ui, app as nicegui_app
import crud, models
from database import SessionLocal, engine
import re
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from fastapi.staticfiles import StaticFiles

# ─── Initialize Database ──────────────────────────────────────────────────────
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cybersecurity Incident Response Simulator")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

current_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(current_dir, "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ─── Shared CSS ───────────────────────────────────────────────────────────────
SHARED_CSS = """
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>
    :root {
        --bg-base:    #010403;
        --bg-card:    rgba(5, 20, 14, 0.88);
        --bg-input:   #061710;
        --border:     rgba(0, 255, 102, 0.16);
        --cyan:       #00ff66;
        --green:      #00ff66;
        --red:        #f43f5e;
        --amber:      #a6ff00;
        --purple:     #00ffcc;
    }
    * { box-sizing: border-box; }
    html, body {
        margin: 0; padding: 0;
        background: rgba(1, 4, 3, 0.85) url('/static/background.jpg') no-repeat center center fixed !important;
        background-size: cover !important;
        background-blend-mode: overlay !important;
        font-family: 'Inter', sans-serif;
        color: #e2e8f0;
        min-height: 100vh;
    }
    .nicegui-content { padding: 0 !important; }
    .page-container {
        max-width: 1280px;
        margin: 0 auto;
        padding: 24px 32px;
        min-height: calc(100vh - 64px);
    }

    /* Navbar */
    .navbar {
        width: 100%;
        background: rgba(1,4,3,0.95);
        backdrop-filter: blur(20px);
        border-bottom: 1px solid rgba(0, 255, 102, 0.12);
        padding: 0 32px;
        height: 64px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        position: sticky;
        top: 0;
        z-index: 100;
    }

    /* Cards */
    .glass-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 16px;
        backdrop-filter: blur(16px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        overflow: hidden;
    }
    .glass-card:hover {
        border-color: rgba(0, 255, 102, 0.45);
        box-shadow: 0 0 30px rgba(0, 255, 102, 0.15);
        transform: translateY(-2px);
    }

    .auth-page-wrapper {
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        overflow-y: auto;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(1, 4, 3, 0.8) url('/static/background.jpg') no-repeat center center fixed;
        background-size: cover;
        background-blend-mode: overlay;
        z-index: 1000;
        padding: 40px 20px;
    }
    .register-page-wrapper {
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        overflow-y: auto;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(1, 4, 3, 0.8) url('/static/background.jpg') no-repeat center center fixed;
        background-size: cover;
        background-blend-mode: overlay;
        z-index: 1000;
        padding: 40px 20px;
    }

    .auth-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 20px;
        backdrop-filter: blur(20px);
        padding: 40px;
        width: 100%;
        max-width: 480px;
        box-shadow: 0 25px 50px -12px rgba(0,0,0,0.5);
    }

    /* Category cards */
    .cat-card {
        background: rgba(0, 255, 102, 0.04);
        border: 1px solid rgba(0, 255, 102, 0.15);
        border-radius: 16px;
        padding: 28px;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(12px);
    }
    .cat-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: #00ff66;
        opacity: 0;
        transition: opacity 0.3s;
    }
    .cat-card:hover {
        border-color: rgba(0, 255, 102, 0.6);
        background: rgba(0, 255, 102, 0.08);
        transform: translateY(-4px);
        box-shadow: 0 20px 40px -8px rgba(0, 255, 102, 0.3);
    }
    .cat-card:hover::before { opacity: 1; }

    /* Scenario cards */
    .scenario-card {
        background: rgba(15,23,42,0.6);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 22px;
        cursor: pointer;
        transition: all 0.25s;
    }
    .scenario-card:hover {
        border-color: rgba(56,189,248,0.35);
        background: rgba(56,189,248,0.04);
        transform: translateY(-2px);
    }
    .bright-scenario-card {
        background: linear-gradient(135deg, rgba(2, 6, 23, 0.45) 0%, rgba(2, 6, 23, 0.7) 100%), linear-gradient(135deg, var(--sc-bright-color) 0%, var(--sc-bright-color) 100%);
        background-blend-mode: multiply;
        border: 1px solid rgba(255, 255, 255, 0.25);
        border-radius: 16px;
        padding: 22px;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 8px 20px -4px var(--sc-bright-shadow);
        display: flex;
        flex-direction: column;
        gap: 10px;
    }
    .bright-scenario-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 30px -4px var(--sc-bright-shadow-hover);
        border-color: rgba(255, 255, 255, 0.45);
    }

    /* Terminal */
    .terminal-box {
        background: #010204;
        border: 1px solid rgba(16,185,129,0.15);
        border-radius: 12px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 13px;
        line-height: 1.8;
        position: relative;
        overflow: hidden;
    }
    .terminal-box::after {
        content: '';
        position: absolute;
        inset: 0;
        background: repeating-linear-gradient(to bottom, transparent, transparent 1px, rgba(0,0,0,0.04) 1px, rgba(0,0,0,0.04) 2px);
        pointer-events: none;
    }

    /* Simulation step */
    .step-card {
        background: rgba(15,23,42,0.5);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 28px;
    }

    /* Buttons */
    .q-field__control { border-radius: 10px !important; }

    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(12px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    .fade-in { animation: fadeIn 0.4s ease-out both; }
    .fade-d1 { animation: fadeIn 0.4s ease-out 0.1s both; }
    .fade-d2 { animation: fadeIn 0.4s ease-out 0.2s both; }
    .fade-d3 { animation: fadeIn 0.4s ease-out 0.3s both; }

    @keyframes glow {
        0%, 100% { box-shadow: 0 0 8px rgba(56,189,248,0.15); }
        50%      { box-shadow: 0 0 20px rgba(56,189,248,0.3); }
    }

    /* Responsive */
    @media (max-width: 768px) {
        .page-container { padding: 16px; }
        .auth-card { padding: 24px; max-width: 95vw; }
        .navbar { padding: 0 16px; }
    }
</style>
"""


def _navbar(user_name: str = ""):
    """Render the top navigation bar."""
    with ui.element('div').classes('navbar'):
        with ui.row().style('align-items:center; gap:10px;'):
            ui.icon('shield', size='24px').style('color:#00ff66;')
            ui.label('CYBER SIMULATOR').style(
                'font-family:"Orbitron",sans-serif; font-size:14px; font-weight:900; '
                'color:#00ff66; letter-spacing:0.1em;'
            )
        with ui.row().style('align-items:center; gap:16px;'):
            if user_name:
                ui.link('Home', '/').style(
                    'color:#94a3b8; text-decoration:none; font-size:13px; font-weight:500;'
                ).classes('hover:text-white')
                ui.link('Activity Log', '/activity').style(
                    'color:#94a3b8; text-decoration:none; font-size:13px; font-weight:500;'
                ).classes('hover:text-white')
                ui.button('Logout', on_click=lambda: _logout()).props(
                    'flat color=green-13 size=sm'
                ).style('font-size:12px;')


async def _logout():
    nicegui_app.storage.user.clear()
    ui.navigate.to('/login')


def _footer():
    """Render the shared multi-column footer."""
    ui.add_head_html('''
    <style>
    .footer-root {
        width: 100%;
        margin-top: 60px;
        background: rgba(1, 6, 4, 0.97);
        border-top: 1px solid rgba(0, 255, 102, 0.10);
        padding: 52px 0 0 0;
    }
    .footer-inner {
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 40px;
        display: flex;
        gap: 48px;
        align-items: flex-start;
        flex-wrap: wrap;
    }
    .footer-brand { min-width: 180px; flex: 1.5; }
    .footer-brand-logo {
        font-family: "Orbitron", sans-serif;
        font-size: 22px;
        font-weight: 900;
        color: #ffffff;
        letter-spacing: 0.10em;
        margin-bottom: 6px;
    }
    .footer-brand-tagline {
        font-size: 11px;
        color: #4a5568;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    .footer-col { flex: 1; min-width: 120px; }
    .footer-col-title {
        font-size: 11px;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 18px;
        font-family: "Inter", sans-serif;
    }
    .footer-col a {
        display: block;
        font-size: 12px;
        color: #6b7280;
        text-decoration: none;
        margin-bottom: 11px;
        font-weight: 500;
        letter-spacing: 0.03em;
        transition: color 0.2s;
    }
    .footer-col a:hover { color: #00ff66; }
    .footer-divider {
        max-width: 1200px;
        margin: 40px auto 0 auto;
        padding: 0 40px;
        border-top: 1px solid rgba(255,255,255,0.07);
    }
    .footer-bottom {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 24px 40px 28px 40px;
        gap: 14px;
    }
    .footer-socials {
        display: flex;
        gap: 14px;
        align-items: center;
    }
    .footer-social-btn {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        border: 1px solid rgba(255,255,255,0.18);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #9ca3af;
        font-size: 14px;
        cursor: pointer;
        transition: all 0.2s;
        background: transparent;
        text-decoration: none;
    }
    .footer-social-btn:hover {
        border-color: #00ff66;
        color: #00ff66;
        box-shadow: 0 0 10px rgba(0,255,102,0.25);
    }
    .footer-copyright {
        font-size: 12px;
        color: #4a5568;
        font-weight: 500;
        letter-spacing: 0.04em;
        text-align: center;
    }
    </style>
    ''')

    with ui.element('div').classes('footer-root'):
        # Top columns section
        with ui.element('div').classes('footer-inner'):

            # Brand column
            with ui.element('div').classes('footer-brand'):
                ui.element('div').classes('footer-brand-logo').style('display:flex; align-items:center; gap:8px;') \
                    .add_slot('default')
                with ui.row().style('align-items:center; gap:8px; margin-bottom:6px;'):
                    ui.icon('shield', size='22px').style('color:#00ff66;')
                    ui.label('CYBER SIM').style(
                        'font-family:"Orbitron",sans-serif; font-size:20px; font-weight:900; '
                        'color:#ffffff; letter-spacing:0.10em;'
                    )
                ui.label('A SECURITY TRAINING COMPANY').style(
                    'font-size:10px; color:#4a5568; font-weight:600; '
                    'letter-spacing:0.10em; text-transform:uppercase;'
                )

            # Column 1 – Platform
            with ui.element('div').classes('footer-col'):
                ui.label('PLATFORM').classes('footer-col-title')
                ui.html('<a href="/" class="">Home</a>'
                        '<a href="/activity">Activity Log</a>'
                        '<a href="/register">Get Started</a>'
                        '<a href="/login">Sign In</a>')

            # Column 2 – Categories
            with ui.element('div').classes('footer-col'):
                ui.label('CATEGORIES').classes('footer-col-title')
                ui.html('<a href="/category/phishing">Phishing</a>'
                        '<a href="/category/ransomware">Ransomware</a>'
                        '<a href="/category/network-intrusion">Network Intrusion</a>'
                        '<a href="/category/insider-threat">Insider Threat</a>')

            # Column 3 – Resources
            with ui.element('div').classes('footer-col'):
                ui.label('RESOURCES').classes('footer-col-title')
                ui.html('<a href="/docs">Documentation</a>'
                        '<a href="/support">Support</a>'
                        '<a href="/feedback">Submit Feedback</a>')

            # Column 4 – About
            with ui.element('div').classes('footer-col'):
                ui.label('COMPANY').classes('footer-col-title')
                ui.html('<a href="/about">About Us</a>'
                        '<a href="/contact">Contact Us</a>'
                        '<a href="/affiliates">Affiliates</a>'
                        '<a href="/privacy">Privacy Policy</a>')

        # Divider
        with ui.element('div').classes('footer-divider'):
            pass

        # Bottom bar – socials + copyright
        with ui.element('div').classes('footer-bottom'):
            # Social icons — real platform links
            with ui.element('div').classes('footer-socials'):
                SOCIALS = [
                    # (tooltip, href, svg_path)
                    (
                        'LinkedIn',
                        'https://www.linkedin.com/in/tejasva-sharma52/',
                        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>',
                    ),
                    (
                        'GitHub',
                        'https://github.com/Tejasvasharma062005',
                        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>',
                    ),
                    (
                        'Twitter / X',
                        'https://x.com',
                        '<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="currentColor"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.746l7.73-8.835L1.254 2.25H8.08l4.253 5.622zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>',
                    ),
                    (
                        'Instagram',
                        'https://www.instagram.com',
                        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z"/></svg>',
                    ),
                    (
                        'YouTube',
                        'https://www.youtube.com',
                        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="currentColor"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg>',
                    ),
                ]
                for title, href, svg in SOCIALS:
                    ui.html(
                        f'<a href="{href}" target="_blank" rel="noopener noreferrer" '
                        f'title="{title}" class="footer-social-btn">{svg}</a>'
                    )

            ui.label('© Copyright 2026, Cyber Simulator. All rights reserved.').classes('footer-copyright')


def _auth_guard():
    """Check if user is logged in. Returns user_id or redirects to login."""
    user_id = nicegui_app.storage.user.get('user_id')
    if not user_id:
        ui.navigate.to('/login')
        return None
    return user_id


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ABOUT US
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/about')
def about_page():
    ui.add_head_html(SHARED_CSS)
    ui.add_head_html('''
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
    ''')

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
            ui.label('›').style('color:#334155; font-size:13px;')
            ui.label('About Us').style('color:#00ff66; font-size:13px; font-weight:600;')

        # ── PROJECT HERO
        with ui.element('div').classes('ab-hero'):
            ui.html('<div class="ab-project-badge">🛡️ &nbsp;OPEN-SOURCE PROJECT</div>')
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
            ui.html('<div class="ab-sec-title">🎯 &nbsp;OUR MISSION</div>')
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
            ui.html('<div class="ab-sec-title">⚡ &nbsp;KEY FEATURES</div>')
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
                ui.html('<div class="ab-sec-title">🔧 &nbsp;TECH STACK</div>')
                with ui.element('div').style('display:flex; flex-wrap:wrap; gap:8px;'):
                    for name, icon, color in TECH_STACK:
                        with ui.element('span').classes('ab-tech-tag'):
                            ui.icon(icon, size='14px').style(f'color:{color};')
                            ui.label(name)

            with ui.element('div').classes('ab-card').style('flex:1; min-width:280px;'):
                ui.html('<div class="ab-sec-title">📅 &nbsp;BUILD TIMELINE</div>')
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
                ui.html('<div class="ab-sec-title" style="margin-bottom:6px;">👨‍💻 &nbsp;MEET THE CREATOR</div>')
                with ui.column().style('gap:4px;'):
                    ui.html(
                        '<div style="font-family:\"Orbitron\",sans-serif; font-size:22px; '
                        'font-weight:900; color:#ffffff; letter-spacing:0.05em;">Tejasva Sharma</div>'
                    )
                    ui.html(
                        '<div style="font-size:14px; color:#00ff66; font-weight:600;">'
                        'Creator &amp; Developer &nbsp;&middot;&nbsp; Python Intern @ Yash Technologies'
                        '</div>'
                    )
                    ui.html(
                        '<div style="font-size:12px; color:#475569;">'
                        '📍 Indore, Madhya Pradesh &nbsp;&middot;&nbsp; '
                        'B.Tech CSE Final Year &mdash; Medicaps University (CGPA: 7.86)'
                        '</div>'
                    )

                with ui.element('div').style('display:flex; flex-wrap:wrap; gap:6px;'):
                    for sk in CREATOR_SKILLS:
                        ui.html(f'<span class="ab-skill-tag">{sk}</span>')

                with ui.row().style('gap:10px; flex-wrap:wrap;'):
                    ui.html(
                        '<a href="https://www.linkedin.com/in/tejasva-sharma52/" '
                        'target="_blank" class="ab-social-pill">🔗 LinkedIn</a>'
                    )
                    ui.html(
                        '<a href="https://github.com/Tejasvasharma062005" '
                        'target="_blank" class="ab-social-pill">🐙 GitHub</a>'
                    )

    _footer()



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


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1: REGISTER
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/register')
def register_page():
    ui.add_head_html(SHARED_CSS)

    # Full screen background and scroll wrapper
    with ui.element('div').classes('register-page-wrapper'):
        with ui.element('div').classes('auth-card fade-in').style('display:flex; flex-direction:column; gap:20px; margin:auto;'):
            # Header
            with ui.column().style('align-items:center; gap:8px; margin-bottom:8px;'):
                ui.icon('shield', size='36px').style('color:#00ff66;')
                ui.label('Create Your Account').style(
                    'font-family:"Orbitron",sans-serif; font-size:18px; font-weight:800; '
                    'color:#00ff66; letter-spacing:0.06em;'
                )
                ui.label('Join the cybersecurity training platform').style(
                    'font-size:13px; color:#64748b;'
                )

            # Form fields
            with ui.row().style('width:100%; gap:12px;'):
                first_name = ui.input('First Name') \
                    .props('outlined dense dark color=green-13') \
                    .style('flex:1;')
                last_name = ui.input('Last Name') \
                    .props('outlined dense dark color=green-13') \
                    .style('flex:1;')

            with ui.row().style('width:100%; gap:12px;'):
                gender = ui.select(
                    ['Male', 'Female', 'Other'],
                    label='Gender'
                ).props('outlined dense dark color=green-13').style('flex:1;')
                age = ui.number('Age', min=10, max=120, value=20) \
                    .props('outlined dense dark color=green-13') \
                    .style('flex:1;')

            email = ui.input('Email Address') \
                .props('outlined dense dark color=green-13 type=email') \
                .style('width:100%;')

            password = ui.input('Password', password=True, password_toggle_button=True) \
                .props('outlined dense dark color=green-13') \
                .style('width:100%;')

            confirm_pw = ui.input('Confirm Password', password=True, password_toggle_button=True) \
                .props('outlined dense dark color=green-13') \
                .style('width:100%;')

            error_label = ui.label('').style(
                'color:#f43f5e; font-size:12px; min-height:18px;'
            )

            async def do_register():
                error_label.set_text('')
                # Validate
                if not first_name.value or not last_name.value:
                    error_label.set_text('Please enter your full name.')
                    return
                if not gender.value:
                    error_label.set_text('Please select your gender.')
                    return
                if not email.value or '@' not in email.value:
                    error_label.set_text('Please enter a valid email address.')
                    return
                if len(password.value) < 6:
                    error_label.set_text('Password must be at least 6 characters.')
                    return
                if password.value != confirm_pw.value:
                    error_label.set_text('Passwords do not match.')
                    return

                db = SessionLocal()
                try:
                    crud.create_user(
                        db,
                        first_name=first_name.value,
                        last_name=last_name.value,
                        gender=gender.value,
                        email=email.value,
                        password=password.value,
                        age=int(age.value),
                    )
                    ui.notify('Account created! Please log in.', type='positive')
                    ui.navigate.to('/login')
                except ValueError as e:
                    error_label.set_text(str(e))
                except Exception as e:
                    error_label.set_text(f'Registration failed: {e}')
                finally:
                    db.close()

            ui.button('CREATE ACCOUNT', on_click=do_register).props(
                'color=green-6 unelevated'
            ).style(
                'width:100%; font-family:"Orbitron",sans-serif; font-size:12px; '
                'font-weight:700; letter-spacing:0.08em; padding:12px;'
            )

            with ui.row().style('justify-content:center; gap:6px;'):
                ui.label('Already have an account?').style('font-size:12px; color:#64748b;')
                ui.link('Log in', '/login').style(
                    'font-size:12px; color:#00ff66; text-decoration:none; font-weight:600;'
                )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: LOGIN
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/login')
def login_page():
    ui.add_head_html(SHARED_CSS)

    # Full screen background and scroll wrapper
    with ui.element('div').classes('auth-page-wrapper'):
        with ui.element('div').classes('auth-card fade-in').style('display:flex; flex-direction:column; gap:20px; margin:auto;'):
            with ui.column().style('align-items:center; gap:8px; margin-bottom:8px;'):
                ui.icon('shield', size='36px').style('color:#00ff66;')
                ui.label('Welcome Back').style(
                    'font-family:"Orbitron",sans-serif; font-size:18px; font-weight:800; '
                    'color:#00ff66; letter-spacing:0.06em;'
                )
                ui.label('Sign in to continue your training').style(
                    'font-size:13px; color:#64748b;'
                )

            email = ui.input('Email Address') \
                .props('outlined dense dark color=green-13 type=email') \
                .style('width:100%;')

            password = ui.input('Password', password=True, password_toggle_button=True) \
                .props('outlined dense dark color=green-13') \
                .style('width:100%;')

            with ui.row().style('width:100%; justify-content:space-between; align-items:center; margin-top:-8px;'):
                ui.label('') # spacer
                ui.link('Forgot Password?', '/forgot-password').style(
                    'font-size:11px; color:#00ff66; text-decoration:none; font-weight:600;'
                )

            error_label = ui.label('').style(
                'color:#f43f5e; font-size:12px; min-height:18px;'
            )

            async def do_login():
                error_label.set_text('')
                if not email.value or not password.value:
                    error_label.set_text('Please enter your email and password.')
                    return

                db = SessionLocal()
                try:
                    user = crud.authenticate_user(db, email.value, password.value)
                    if user:
                        nicegui_app.storage.user['user_id'] = user.id
                        nicegui_app.storage.user['user_name'] = user.first_name
                        nicegui_app.storage.user['user_email'] = user.email
                        ui.navigate.to('/')
                    else:
                        error_label.set_text('Invalid email or password.')
                except Exception as e:
                    error_label.set_text(f'Login failed: {e}')
                finally:
                    db.close()

            ui.button('SIGN IN', on_click=do_login).props(
                'color=green-6 unelevated'
            ).style(
                'width:100%; font-family:"Orbitron",sans-serif; font-size:12px; '
                'font-weight:700; letter-spacing:0.08em; padding:12px;'
            )

            with ui.row().style('justify-content:center; gap:6px;'):
                ui.label("Don't have an account?").style('font-size:12px; color:#64748b;')
                ui.link('Register', '/register').style(
                    'font-size:12px; color:#00ff66; text-decoration:none; font-weight:600;'
                )





def send_smtp_email(to_email: str, reset_link: str) -> bool:
    """Send a real SMTP email using credentials loaded from env."""
    sender_email = os.getenv("SMTP_SENDER_EMAIL")
    sender_password = os.getenv("SMTP_SENDER_PASSWORD")
    if not sender_email or not sender_password:
        return False

    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    message = MIMEMultipart("alternative")
    message["Subject"] = "Cyber Incident Simulator - Reset Your Password"
    message["From"] = f"Cyber Incident Simulator <{sender_email}>"
    message["To"] = to_email

    # Plain text version
    text = f"""\
Hello,

You requested a password reset for your Cybersecurity Incident Response Simulator account.
Please click the link below to set a new password:

{reset_link}

If you did not request this, please ignore this email.
"""

    # HTML version
    html = f"""\
<html>
<body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #020617; color: #e2e8f0; padding: 20px; margin: 0;">
    <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #0f172a; border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 12px; padding: 30px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
        <tr>
            <td align="center" style="padding-bottom: 20px;">
                <div style="font-size: 24px; font-weight: 800; color: #10b981; font-family: sans-serif; letter-spacing: 2px;">
                    CYBER SIMULATOR
                </div>
            </td>
        </tr>
        <tr>
            <td style="color: #94a3b8; font-size: 16px; line-height: 1.6; padding-bottom: 20px;">
                Hello,
                <br/><br/>
                We received a request to reset the password associated with your training account. Click the button below to choose a new password:
            </td>
        </tr>
        <tr>
            <td align="center" style="padding-bottom: 30px;">
                <a href="{reset_link}" style="background-color: #f43f5e; color: #ffffff; text-decoration: none; padding: 12px 24px; font-weight: 700; border-radius: 6px; font-size: 14px; letter-spacing: 1px; display: inline-block;">
                    RESET PASSWORD
                </a>
            </td>
        </tr>
        <tr>
            <td style="color: #64748b; font-size: 12px; line-height: 1.6; border-top: 1px solid rgba(255, 255, 255, 0.08); padding-top: 20px;">
                Or copy and paste this link in your browser:
                <br/>
                <a href="{reset_link}" style="color: #10b981; text-decoration: none;">{reset_link}</a>
                <br/><br/>
                This link was generated by the Cybersecurity Incident Simulator local server.
            </td>
        </tr>
    </table>
</body>
</html>
"""

    part1 = MIMEText(text, "plain")
    part2 = MIMEText(html, "html")
    message.attach(part1)
    message.attach(part2)

    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(sender_email, sender_password)
    server.sendmail(sender_email, to_email, message.as_string())
    server.quit()
    return True


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2A: FORGOT PASSWORD
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/forgot-password')
def forgot_password_page(request: Request):
    ui.add_head_html(SHARED_CSS)

    with ui.element('div').classes('register-page-wrapper'):
        with ui.element('div').classes('auth-card fade-in').style('display:flex; flex-direction:column; gap:20px; margin:auto;'):
            with ui.column().style('align-items:center; gap:8px; margin-bottom:8px;'):
                ui.icon('shield', size='36px').style('color:#00ff66;')
                ui.label('Reset Your Password').style(
                    'font-family:"Orbitron",sans-serif; font-size:18px; font-weight:800; '
                    'color:#00ff66; letter-spacing:0.06em;'
                )
                ui.label('Enter your email to receive a password reset link').style(
                    'font-size:13px; color:#64748b; text-align:center;'
                )

            email_input = ui.input('Email Address') \
                .props('outlined dense dark color=green-13 type=email') \
                .style('width:100%;')

            feedback_label = ui.label('').style(
                'color:#f43f5e; font-size:12px; min-height:18px;'
            )

            # Simulated Mailbox container
            mailbox_container = ui.column().style('width:100%; display:none; gap:12px; margin-top:10px;')

            def do_request_reset():
                feedback_label.set_text('')
                feedback_label.style('color:#f43f5e;')
                mailbox_container.style('display:none;')

                if not email_input.value:
                    feedback_label.set_text('Please enter your email address.')
                    return

                db = SessionLocal()
                try:
                    user = crud.get_user_by_email(db, email_input.value)
                    if user:
                        # Construct link dynamically using request location
                        base_url = str(request.base_url).rstrip('/')
                        reset_link = f"{base_url}/reset-password?email={user.email}"
                        
                        # Try to send real email first
                        sent_real = False
                        if os.getenv("SMTP_SENDER_EMAIL") and os.getenv("SMTP_SENDER_PASSWORD"):
                            try:
                                send_smtp_email(user.email, reset_link)
                                sent_real = True
                                feedback_label.set_text('A password reset link has been sent to your Gmail inbox!')
                                feedback_label.style('color:#10b981;')
                            except Exception as email_err:
                                feedback_label.set_text(f'Real SMTP sending failed: {email_err}. Showing Simulator fallback below.')
                        else:
                            feedback_label.set_text('Real SMTP server unconfigured. Showing Simulator fallback below.')

                        if not sent_real:
                            # Populate simulated mail preview
                            mailbox_container.clear()
                            with mailbox_container:
                                with ui.element('div').style(
                                    'background: rgba(0, 255, 102, 0.05); border: 1px solid rgba(0, 255, 102, 0.25); '
                                    'border-radius: 12px; padding: 16px; width: 100%; display: flex; flex-direction: column; gap: 8px;'
                                ):
                                    with ui.row().style('align-items: center; gap: 6px;'):
                                        ui.icon('mail', size='16px').style('color: #00ff66;')
                                        ui.label('SMTP Mail Simulator').style(
                                            'font-family:"Orbitron",sans-serif; font-size: 11px; font-weight: 700; color: #00ff66;'
                                        )
                                    ui.label(f'To: {user.email}').style('font-size: 11px; color: #94a3b8;')
                                    ui.label('Subject: Cyber Simulator Password Reset').style('font-size: 11px; font-weight: 600; color: #e2e8f0;')
                                    ui.label('You requested a password reset. Click the button below to update your password:').style(
                                        'font-size: 11px; color: #94a3b8; line-height: 1.4;'
                                    )
                                    ui.button('RESET PASSWORD', on_click=lambda: ui.navigate.to(f'/reset-password?email={user.email}')).props(
                                        'color=green-6 unelevated dense'
                                    ).style('font-size: 10px; font-family:"Orbitron",sans-serif; width:100%; margin-top: 6px;')
                            
                            mailbox_container.style('display:flex;')
                    else:
                        feedback_label.set_text('Email address not found.')
                except Exception as e:
                    feedback_label.set_text(f'An error occurred: {e}')
                finally:
                    db.close()

            ui.button('SEND RESET MAIL', on_click=do_request_reset).props(
                'color=green-6 unelevated'
            ).style(
                'width:100%; font-family:"Orbitron",sans-serif; font-size:12px; '
                'font-weight:700; letter-spacing:0.08em; padding:12px;'
            )

            with ui.row().style('justify-content:center; gap:6px;'):
                ui.link('Back to Log In', '/login').style(
                    'font-size:12px; color:#00ff66; text-decoration:none; font-weight:600;'
                )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2B: RESET PASSWORD
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/reset-password')
def reset_password_page(email: str = None):
    ui.add_head_html(SHARED_CSS)

    if not email:
        ui.navigate.to('/login')
        return

    with ui.element('div').classes('register-page-wrapper'):
        with ui.element('div').classes('auth-card fade-in').style('display:flex; flex-direction:column; gap:20px; margin:auto;'):
            with ui.column().style('align-items:center; gap:8px; margin-bottom:8px;'):
                ui.icon('shield', size='36px').style('color:#00ff66;')
                ui.label('Choose New Password').style(
                    'font-family:"Orbitron",sans-serif; font-size:18px; font-weight:800; '
                    'color:#00ff66; letter-spacing:0.06em;'
                )
                ui.label(f'Resetting password for {email}').style(
                    'font-size:12px; color:#64748b; text-align:center;'
                )

            new_password = ui.input('New Password', password=True, password_toggle_button=True) \
                .props('outlined dense dark color=green-13') \
                .style('width:100%;')

            confirm_password = ui.input('Confirm New Password', password=True, password_toggle_button=True) \
                .props('outlined dense dark color=green-13') \
                .style('width:100%;')

            feedback_label = ui.label('').style(
                'color:#f43f5e; font-size:12px; min-height:18px;'
            )

            def do_reset_password():
                feedback_label.set_text('')
                if not new_password.value or not confirm_password.value:
                    feedback_label.set_text('Please enter and confirm your password.')
                    return

                if new_password.value != confirm_password.value:
                    feedback_label.set_text('Passwords do not match.')
                    return

                # Validate strength
                strength = crud.check_password_strength(new_password.value)
                if not strength['is_strong']:
                    # Build list of missing criteria
                    missing = []
                    checks = strength['checks']
                    if not checks['min_length']: missing.append("at least 12 characters")
                    if not checks['has_upper']: missing.append("an uppercase letter")
                    if not checks['has_lower']: missing.append("a lowercase letter")
                    if not checks['has_digit']: missing.append("a digit")
                    if not checks['has_symbol']: missing.append("a special character")
                    if not checks['no_common']: missing.append("no common patterns")
                    feedback_label.set_text(f"Password too weak. Needs: {', '.join(missing)}")
                    return

                db = SessionLocal()
                try:
                    user = crud.update_user_password(db, email, new_password.value)
                    if user:
                        # Log in automatically
                        nicegui_app.storage.user['user_id'] = user.id
                        nicegui_app.storage.user['user_name'] = user.first_name
                        nicegui_app.storage.user['user_email'] = user.email
                        ui.navigate.to('/')
                except Exception as e:
                    feedback_label.set_text(f'Password reset failed: {e}')
                finally:
                    db.close()

            ui.button('RESET & LOG IN', on_click=do_reset_password).props(
                'color=green-6 unelevated'
            ).style(
                'width:100%; font-family:"Orbitron",sans-serif; font-size:12px; '
                'font-weight:700; letter-spacing:0.08em; padding:12px;'
            )

            with ui.row().style('justify-content:center; gap:6px;'):
                ui.link('Back to Log In', '/login').style(
                    'font-size:12px; color:#00ff66; text-decoration:none; font-weight:600;'
                )
# PAGE 3: HOME — Attack Categories
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/')
def home_page():
    user_id = _auth_guard()
    if not user_id:
        return

    ui.add_head_html(SHARED_CSS)
    user_name = nicegui_app.storage.user.get('user_name', 'User')
    _navbar(user_name)

    # Import scenario data
    from scenarios import ATTACK_CATEGORIES

    # Get user stats
    db = SessionLocal()
    try:
        stats = crud.get_user_stats(db, user_id)
        past_sessions = crud.get_user_sessions(db, user_id)
    finally:
        db.close()

    with ui.column().classes('page-container').style('gap:32px;'):

        # Welcome + Stats Row
        with ui.row().style(
            'width:100%; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px;'
        ).classes('fade-in'):
            with ui.column().style('gap:4px;'):
                ui.label(f'Welcome back, {user_name}!').style(
                    'font-size:24px; font-weight:800; color:#e2e8f0;'
                )
                ui.label('Choose an attack category to practice your cybersecurity skills.').style(
                    'font-size:14px; color:#64748b;'
                )

            # Mini stats
            with ui.row().style('gap:16px;'):
                for val, label, icon, color in [
                    (stats['total_simulations'], 'Simulations', 'play_circle', '#38bdf8'),
                    (stats['completed'], 'Completed', 'check_circle', '#10b981'),
                    (stats['total_score'], 'Total Score', 'stars', '#f59e0b'),
                ]:
                    with ui.column().style(
                        f'align-items:center; padding:12px 20px; background:rgba(15,23,42,0.6); '
                        f'border:1px solid {color}20; border-radius:12px; min-width:90px;'
                    ):
                        ui.icon(icon, size='20px').style(f'color:{color};')
                        ui.label(str(val)).style(
                            f'font-size:20px; font-weight:800; color:{color};'
                        )
                        ui.label(label).style(
                            'font-size:10px; color:#64748b; font-weight:600; letter-spacing:0.05em;'
                        )

        # Section title
        with ui.row().style('align-items:center; gap:10px;').classes('fade-d1'):
            ui.icon('category', size='20px').style('color:#00ff66;')
            ui.label('ATTACK CATEGORIES').style(
                'font-family:"Orbitron",sans-serif; font-size:12px; font-weight:800; '
                'color:#00ff66; letter-spacing:0.12em;'
            )

        # Category grid
        with ui.row().style(
            'width:100%; gap:20px; flex-wrap:wrap;'
        ).classes('fade-d2'):
            for cat in ATTACK_CATEGORIES:
                with ui.element('div').classes('cat-card').style(
                    'flex:1; min-width:340px; max-width:calc(50% - 10px);'
                ).on('click', lambda _e, slug=cat['slug']: ui.navigate.to(f'/category/{slug}')):

                    with ui.row().style('align-items:center; gap:12px; margin-bottom:14px;'):
                        with ui.element('div').style(
                            'width:44px; height:44px; border-radius:12px; display:flex; '
                            'align-items:center; justify-content:center; '
                            'background:rgba(0, 255, 102, 0.08); border:1px solid rgba(0, 255, 102, 0.2);'
                        ):
                            ui.icon(cat['icon'], size='22px').style('color:#00ff66;')

                        with ui.column().style('gap:2px; flex:1;'):
                            ui.label(cat['name']).style(
                                'font-size:16px; font-weight:700; color:#e2e8f0;'
                            )
                            with ui.row().style('gap:8px; align-items:center;'):
                                ui.label(cat['difficulty']).style(
                                    'font-size:10px; font-weight:700; color:#00ff66; '
                                    'background:rgba(0, 255, 102, 0.08); padding:2px 10px; border-radius:6px;'
                                )
                                ui.label(f'{cat["scenario_count"]} scenarios').style(
                                    'font-size:10px; color:#64748b; font-weight:600;'
                                )

                    ui.label(cat['description']).style(
                        'font-size:13px; color:#94a3b8; line-height:1.7;'
                    )

                    with ui.row().style(
                        'margin-top:16px; padding-top:14px; border-top:1px solid rgba(0, 255, 102, 0.08); '
                        'align-items:center; justify-content:space-between;'
                    ):
                        ui.label('Explore scenarios →').style(
                            'font-size:11px; font-weight:700; color:#00ff66; letter-spacing:0.05em;'
                        )

        # Footer
        _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3.5: ACTIVITY LOG — Dedicated History Page
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/activity')
def activity_page():
    user_id = _auth_guard()
    if not user_id:
        return

    ui.add_head_html(SHARED_CSS)
    user_name = nicegui_app.storage.user.get('user_name', 'User')
    _navbar(user_name)

    # Get user sessions
    db = SessionLocal()
    try:
        past_sessions = crud.get_user_sessions(db, user_id)
    finally:
        db.close()

    with ui.column().classes('page-container').style('gap:24px;'):

        # Breadcrumb
        with ui.row().style('align-items:center; gap:8px;').classes('fade-in'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.icon('chevron_right', size='16px').style('color:#334155;')
            ui.label('Activity Log').style('font-size:13px; font-weight:600; color:#00ff66;')

        # Title
        with ui.row().style('align-items:center; gap:10px; width:100%; justify-content:space-between;').classes('fade-in'):
            with ui.row().style('align-items:center; gap:10px;'):
                ui.icon('history', size='24px').style('color:#00ff66;')
                ui.label('SECURITY RESPONSE LOGS').style(
                    'font-family:"Orbitron",sans-serif; font-size:20px; font-weight:900; '
                    'color:#00ff66; letter-spacing:0.12em;'
                )
            ui.label(f'Total Simulations: {len(past_sessions)}').style(
                'font-size:13px; color:#64748b; font-weight:600;'
            )

        if not past_sessions:
            with ui.column().classes('glass-card fade-d1').style('padding:48px 24px; align-items:center; gap:16px; width:100%; text-align:center;'):
                ui.icon('history_toggle_off', size='48px').style('color:#64748b;')
                ui.label('No Response Log Entries Found').style(
                    'font-family:"Orbitron",sans-serif; font-size:16px; font-weight:700; color:#e2e8f0;'
                )
                ui.label('You have not simulated any incident responses yet. Choose a category from the home dashboard to start testing your defensive options.').style(
                    'font-size:13px; color:#94a3b8; max-width:500px; line-height:1.6;'
                )
                ui.button('EXPLORE ATTACK CATEGORIES', on_click=lambda: ui.navigate.to('/')).props('color=green-6 unelevated').style('font-family:"Orbitron",sans-serif; font-size:11px;')
        else:
            with ui.column().style('width:100%; gap:14px;').classes('fade-d1'):
                for sess in past_sessions:
                    status_color = '#10b981' if sess.is_completed else (
                        '#f43f5e' if sess.is_game_over else '#00e5ff'
                    )
                    status_text = 'Resolved' if sess.is_completed else (
                        'Failed / Breached' if sess.is_game_over else 'Active Simulation'
                    )
                    
                    created_str = sess.created_at.strftime('%Y-%m-%d %H:%M') if sess.created_at else 'Unknown Date'
                    
                    with ui.row().classes('glass-card').style(
                        f'width:100%; padding:18px 24px; align-items:center; justify-content:space-between; '
                        f'border-left:4px solid {status_color}80; transition: border-left-color 0.3s;'
                    ):
                        with ui.column().style('gap:4px; flex:1;'):
                            with ui.row().style('align-items:center; gap:12px;'):
                                ui.label(sess.scenario_type).style(
                                    'font-size:16px; font-weight:700; color:#e2e8f0;'
                                )
                                ui.label(status_text).style(
                                    f'font-size:9px; font-weight:700; color:{status_color}; '
                                    f'background:{status_color}15; padding:2px 8px; border-radius:4px; text-transform:uppercase; letter-spacing:0.05em;'
                                )
                            with ui.row().style('gap:16px; align-items:center;'):
                                ui.label(f'Incident ID: {sess.scenario_id}').style('font-size:11px; color:#64748b;')
                                ui.label(f'Initiated: {created_str}').style('font-size:11px; color:#64748b;')
                                
                        with ui.row().style('align-items:center; gap:24px;'):
                            with ui.column().style('align-items:flex-end; gap:2px;'):
                                ui.label(f'{sess.score} / {sess.total_steps * 100 if sess.total_steps else 300}').style(
                                    f'font-size:18px; font-weight:800; color:{status_color}; font-family:"Orbitron",sans-serif;'
                                )
                                ui.label('Defensive Score').style('font-size:10px; color:#64748b; font-weight:600;')
                            
                            # Navigation button
                            dest_url = f'/simulate/{sess.scenario_id}'
                            btn_text = 'Practice Again' if (sess.is_completed or sess.is_game_over) else 'Resume Response'
                            btn_icon = 'replay' if (sess.is_completed or sess.is_game_over) else 'play_arrow'
                            btn_color = 'grey-7' if (sess.is_completed or sess.is_game_over) else 'blue-8'
                            
                            ui.button(btn_text, on_click=lambda _e, url=dest_url: ui.navigate.to(url)).props(
                                f'color={btn_color} unelevated icon={btn_icon} size=sm'
                            ).style('font-family:"Orbitron",sans-serif; font-size:11px;')

        _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: CATEGORY — Scenario List
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/category/{slug}')
def category_page(slug: str):
    user_id = _auth_guard()
    if not user_id:
        return

    ui.add_head_html(SHARED_CSS)
    user_name = nicegui_app.storage.user.get('user_name', 'User')
    _navbar(user_name)

    from scenarios import ATTACK_CATEGORIES, SCENARIOS

    # Find category
    cat = next((c for c in ATTACK_CATEGORIES if c['slug'] == slug), None)
    if not cat:
        with ui.column().classes('page-container'):
            ui.label('Category not found.').style('color:#f43f5e; font-size:16px;')
        return

    # Get scenarios for this category
    cat_scenarios = {k: v for k, v in SCENARIOS.items() if v['category'] == slug}

    with ui.column().classes('page-container').style('gap:28px;'):

        # Breadcrumb
        with ui.row().style('align-items:center; gap:8px;').classes('fade-in'):
            ui.link('Home', '/').style(
                'color:#64748b; text-decoration:none; font-size:13px; font-weight:500;'
            )
            ui.icon('chevron_right', size='16px').style('color:#334155;')
            ui.label(cat['name']).style(
                f'font-size:13px; font-weight:600; color:{cat["color"]};'
            )

        # Category header
        with ui.row().style('align-items:center; gap:16px;').classes('fade-d1'):
            with ui.element('div').style(
                f'width:56px; height:56px; border-radius:14px; display:flex; '
                f'align-items:center; justify-content:center; '
                f'background:{cat["color"]}15; border:1px solid {cat["color"]}30;'
            ):
                ui.icon(cat['icon'], size='28px').style(f'color:{cat["color"]};')
            with ui.column().style('gap:4px;'):
                ui.label(cat['name']).style(
                    'font-size:22px; font-weight:800; color:#e2e8f0;'
                )
                ui.label(cat['description']).style(
                    'font-size:13px; color:#94a3b8; max-width:600px; line-height:1.6;'
                )

        # Info hint
        with ui.element('div').style(
            'background:rgba(0, 255, 102, 0.04); border:1px solid rgba(0, 255, 102, 0.12); '
            'border-radius:12px; padding:14px 18px; border-left:3px solid #00ff66;'
        ).classes('fade-d2'):
            ui.label(
                'Select a scenario below to start an interactive simulation. '
                'You will investigate the attack, fix vulnerabilities, run defensive commands, '
                'and secure the system — just like a real cybersecurity professional.'
            ).style('font-size:12px; color:#94a3b8; line-height:1.7;')

        # Scenario grid
        with ui.row().style('width:100%; gap:16px; flex-wrap:wrap;').classes('fade-d3'):
            for sc_id, sc in cat_scenarios.items():
                bright_vars = (
                    f'--sc-bright-color: {cat["color"]}; '
                    f'--sc-bright-shadow: {cat["color"]}30; '
                    f'--sc-bright-shadow-hover: {cat["color"]}60; '
                    f'flex:1; min-width:300px; max-width:calc(33.33% - 12px);'
                )
                with ui.element('div').classes('bright-scenario-card').style(bright_vars) \
                     .on('click', lambda _e, sid=sc_id: ui.navigate.to(f'/simulate/{sid}')):

                    with ui.row().style('justify-content:space-between; align-items:flex-start; width:100%;'):
                        ui.label(sc['title']).style(
                            'font-size:16px; font-weight:800; color:#ffffff; flex:1; line-height:1.4;'
                        )
                        ui.label(sc['difficulty']).style(
                            'font-size:9px; font-weight:800; color:#ffffff; '
                            'background:rgba(0, 0, 0, 0.25); padding:3px 10px; '
                            'border-radius:6px; white-space:nowrap; text-transform:uppercase; letter-spacing:0.05em;'
                        )

                    ui.label(sc['description']).style(
                        'font-size:12px; color:rgba(255, 255, 255, 0.9); line-height:1.7; margin:6px 0;'
                    )

                    with ui.row().style(
                        'margin-top:auto; padding-top:12px; border-top:1px solid rgba(255, 255, 255, 0.15); '
                        'align-items:center; gap:16px; width:100%;'
                    ):
                        with ui.row().style('align-items:center; gap:4px;'):
                            ui.icon('timer', size='14px').style('color:rgba(255, 255, 255, 0.8);')
                            ui.label(sc['estimated_time']).style(
                                'font-size:11px; color:rgba(255, 255, 255, 0.85); font-weight:600;'
                            )
                        with ui.row().style('align-items:center; gap:4px;'):
                            ui.icon('format_list_numbered', size='14px').style('color:rgba(255, 255, 255, 0.8);')
                            ui.label(f'{len(sc.get("objectives", []))} tasks').style(
                                'font-size:11px; color:rgba(255, 255, 255, 0.85); font-weight:600;'
                            )
                        ui.label('Start →').style(
                            'font-size:11px; font-weight:700; color:#ffffff; margin-left:auto;'
                        )

        _footer()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5: SIMULATE — Interactive Hands-On Simulation
# ══════════════════════════════════════════════════════════════════════════════
@ui.page('/simulate/{scenario_id}')
def simulate_page(scenario_id: str):
    user_id = _auth_guard()
    if not user_id:
        return

    ui.add_head_html(SHARED_CSS)
    user_name = nicegui_app.storage.user.get('user_name', 'User')
    _navbar(user_name)

    from scenarios import SCENARIOS, ATTACK_CATEGORIES

    scenario = SCENARIOS.get(scenario_id)
    if not scenario:
        with ui.column().classes('page-container'):
            ui.label('Scenario not found.').style('color:#f43f5e;')
        return

    cat = next((c for c in ATTACK_CATEGORIES if c['slug'] == scenario['category']), None)
    cat_color = cat['color'] if cat else '#38bdf8'

    # Create session in DB (always 3 objectives in sandbox)
    db = SessionLocal()
    try:
        sim_session = crud.create_simulation_session(
            db, user_id, scenario_id, scenario['title'], 3
        )
        session_id = sim_session.id
    finally:
        db.close()

    # Local state
    state = {
        'session_id': session_id,
        'completed': False,
        'terminal_history': [],
        'code_contents': scenario['vulnerable_code'],
        'applied_password': '',
        'applied_config': None,
        'verify_clicked': False,
        
        # Checking flags
        'cmd_ok': False,
        'code_ok': False,
        'config_ok': False,
        
        'score': 0
    }

    # Add initial telemetry log
    state['terminal_history'].append("[SYSTEM INITIALIZED] Monitoring telemetry feed...")
    for line in scenario['telemetry_logs'].split('\n'):
        state['terminal_history'].append(line)

    with ui.column().classes('page-container').style('gap:20px;'):

        # Breadcrumb
        with ui.row().style('align-items:center; gap:8px;').classes('fade-in'):
            ui.link('Home', '/').style('color:#64748b; text-decoration:none; font-size:13px;')
            ui.icon('chevron_right', size='16px').style('color:#334155;')
            ui.link(cat['name'] if cat else 'Category', f'/category/{scenario["category"]}').style(
                'color:#64748b; text-decoration:none; font-size:13px;'
            )
            ui.icon('chevron_right', size='16px').style('color:#334155;')
            ui.label(scenario['title']).style(f'font-size:13px; font-weight:600; color:{cat_color};')

        # ── Refreshable sandbox workspace area ──
        @ui.refreshable
        def render_sandbox():
            if state['completed']:
                # Success screen
                with ui.column().style('width:100%; align-items:center; gap:24px; padding:48px 0;').classes('fade-in'):
                    ui.label('🎉').style('font-size:64px;')
                    ui.label('Incident Successfully Contained!').style(
                        'font-family:"Orbitron",sans-serif; font-size:24px; font-weight:900; '
                        'color:#00ff66; letter-spacing:0.05em;'
                    )
                    
                    with ui.column().style(
                        'background:rgba(5, 20, 14, 0.7); border:1px solid rgba(0, 255, 102, 0.25); '
                        'border-radius:16px; padding:24px 48px; align-items:center; gap:8px;'
                    ):
                        ui.label(f'Final Score: {state["score"]} / 300').style(
                            'font-size:26px; font-weight:900; color:#00ff66; text-shadow: 0 0 10px rgba(0,255,102,0.3);'
                        )
                        ui.label('Status: SecOps Seal of Approval').style(
                            'font-size:12px; color:#64748b; font-weight:600;'
                        )

                    with ui.column().style('width:100%; max-width:650px; gap:12px; margin-top:12px;'):
                        ui.label('INCIDENT DEBRIEF').style(
                            'font-family:"Orbitron",sans-serif; font-size:11px; color:#64748b; letter-spacing:0.1em;'
                        )
                        with ui.element('div').style(
                            'background:rgba(5, 20, 14, 0.5); border:1px solid rgba(0, 255, 102, 0.15); '
                            'border-radius:12px; padding:16px 20px; line-height:1.7;'
                        ):
                            ui.label(scenario['explanation']).style('font-size:13px; color:#94a3b8;')

                    with ui.row().style('gap:16px; margin-top:16px;'):
                        ui.button('PRACTICE AGAIN', on_click=lambda: ui.navigate.to(f'/simulate/{scenario_id}')) \
                            .props('outline color=green-5').style('font-family:"Orbitron",sans-serif; font-size:12px;')
                        ui.button('RETURN TO HOME', on_click=lambda: ui.navigate.to('/')) \
                            .props('color=green-6 unelevated').style('font-family:"Orbitron",sans-serif; font-size:12px;')
                return

            # Active Sandbox split layout
            with ui.row().style('width:100%; gap:24px; align-items:stretch; flex-wrap:wrap;'):
                
                # LEFT PANEL: Telemetry & Checklist
                with ui.column().style('flex:1; min-width:320px; gap:20px;'):
                    
                    # Scenario card
                    with ui.element('div').classes('glass-card').style('padding:20px; width:100%;'):
                        with ui.row().style('justify-content:space-between; align-items:center; margin-bottom:8px;'):
                            ui.label('INCIDENT DOSSIER').style(
                                'font-family:"Orbitron",sans-serif; font-size:11px; font-weight:700; '
                                'color:#64748b; letter-spacing:0.08em;'
                            )
                            ui.label(scenario['difficulty']).style(
                                f'font-size:9px; font-weight:700; color:{scenario["difficulty_color"]}; '
                                f'background:{scenario["difficulty_color"]}15; padding:2px 8px; border-radius:4px;'
                            )
                        ui.label(scenario['description']).style(
                            'font-size:13px; color:#94a3b8; line-height:1.6;'
                        )

                    # Telemetry monitor
                    with ui.column().style('width:100%; gap:6px;'):
                        ui.label('TELEMETRY FEED & SYSTEM LOGS').style(
                            'font-family:"Orbitron",sans-serif; font-size:10px; font-weight:700; '
                            'color:#64748b; letter-spacing:0.08em;'
                        )
                        with ui.column().classes('terminal-box').style('padding:14px; height:180px; overflow-y:auto; width:100%;'):
                            for log in state['terminal_history']:
                                color = '#f43f5e' if '[ALERT]' in log else ('#f59e0b' if '[WARN]' in log else '#00ff66')
                                if '[CMD]' in log:
                                    color = '#00e5ff'
                                ui.label(log).style(f'color:{color}; font-size:11px; margin:2px 0; font-family:"JetBrains Mono",monospace;')

                    # Objectives checklist
                    with ui.column().style(
                        'width:100%; padding:20px; background:rgba(5, 20, 14, 0.45); '
                        'border:1px solid var(--border); border-radius:12px; gap:10px;'
                    ):
                        ui.label('DEFENSIVE OBJECTIVES').style(
                            'font-family:"Orbitron",sans-serif; font-size:11px; font-weight:700; '
                            'color:#00ff66; letter-spacing:0.08em;'
                        )
                        for obj in scenario['objectives']:
                            ui.label(obj).style('font-size:12px; color:#94a3b8; line-height:1.5;')
                        
                        # Hint trigger
                        async def show_all_hints():
                            for h in scenario['hints']:
                                ui.notify(f'💡 {h}', type='info', timeout=8000)
                        ui.button('Show Hints', on_click=show_all_hints).props('flat color=green-13 icon=lightbulb size=sm').style('font-size:11px;')

                    # Verification status box
                    if state['verify_clicked']:
                        with ui.column().style(
                            'width:100%; padding:16px; background:rgba(5, 20, 14, 0.6); '
                            'border:1px solid rgba(0, 255, 102, 0.25); border-radius:12px; gap:8px;'
                        ).classes('fade-in'):
                            ui.label('DEFENSIVE STATUS CHECK').style(
                                'font-family:"Orbitron",sans-serif; font-size:10px; font-weight:700; '
                                'color:#e2e8f0; letter-spacing:0.05em;'
                            )
                            
                            checks = [
                                (state['cmd_ok'], "Network Perimeter Protection (Terminal)"),
                                (state['code_ok'], "Source Code Bug Fix (Editor)"),
                            ]
                            if scenario.get('needs_password_change') or scenario.get('config_options'):
                                checks.append((state['config_ok'], "System Configuration (Settings)"))
                            
                            for ok, label in checks:
                                icon = 'check_circle' if ok else 'cancel'
                                color = '#10b981' if ok else '#f43f5e'
                                text = '[✓] Secured' if ok else '[✗] Vulnerable'
                                with ui.row().style('width:100%; align-items:center; justify-content:space-between;'):
                                    ui.label(label).style('font-size:12px; color:#94a3b8;')
                                    ui.label(text).style(f'font-size:11px; font-weight:700; color:{color};')

                    # Deployment button
                    async def do_verify():
                        state['verify_clicked'] = True
                        
                        # Check 1: Command check
                        cmd_match = False
                        target_cmd = scenario['correct_cmd_keyword'].lower().replace(' ', '')
                        for log in state['terminal_history']:
                            if '[CMD]' in log:
                                ran_cmd = log.split('[CMD]')[-1].lower().replace(' ', '')
                                if target_cmd in ran_cmd:
                                    cmd_match = True
                                    break
                        state['cmd_ok'] = cmd_match

                        # Check 2: Code check
                        target_code_kw = scenario['correct_code_keyword'].lower().strip()
                        state['code_ok'] = target_code_kw in state['code_contents'].lower()

                        # Check 3: Config / Password check
                        config_required = False
                        config_match = True
                        
                        if scenario.get('needs_password_change'):
                            config_required = True
                            check = crud.check_password_strength(state['applied_password'])
                            config_match = config_match and check['is_strong']
                            
                        if scenario.get('config_options'):
                            config_required = True
                            target_cfg = scenario['correct_config'].lower().strip()
                        config_match = config_match and (state['applied_config'] and target_cfg in state['applied_config'].lower().strip())
                            
                        if config_required:
                            state['config_ok'] = config_match
                        else:
                            state['config_ok'] = True

                        # Calculate score
                        earned = 0
                        if state['cmd_ok']: earned += 100
                        if state['code_ok']: earned += 100
                        if state['config_ok']: earned += 100
                        state['score'] = earned

                        # If all OK -> Victory!
                        all_clear = state['cmd_ok'] and state['code_ok'] and state['config_ok']
                        if all_clear:
                            state['completed'] = True
                            # Save to DB
                            db = SessionLocal()
                            try:
                                # Mark objectives as complete
                                crud.record_step_result(db, session_id, 0, "Network block", "terminal", "success", True, 100)
                                crud.record_step_result(db, session_id, 1, "Code patched", "editor", "success", True, 100)
                                crud.record_step_result(db, session_id, 2, "Security configure", "settings", "success", True, 100)
                            finally:
                                db.close()
                        else:
                            ui.notify('System checks failed! Security vulnerabilities still exist.', type='negative')
                        
                        render_sandbox.refresh()

                    ui.button('VERIFY SYSTEMS & DEPLOY', on_click=do_verify).props(
                        'color=green-6 unelevated icon=shield'
                    ).style(
                        'width:100%; font-family:"Orbitron",sans-serif; font-size:12px; '
                        'font-weight:700; letter-spacing:0.05em; padding:12px; margin-top:8px;'
                    )

                # RIGHT PANEL: Interactive Workspace Tabs
                with ui.column().style('flex:1.2; min-width:340px; gap:16px;'):
                    with ui.tabs().classes('w-full border-b border-green-400/10') as tabs:
                        tab_terminal = ui.tab('🖥️ TERMINAL')
                        tab_code = ui.tab('📝 CODE EDITOR')
                        tab_settings = ui.tab('⚙️ SETTINGS')
                    
                    with ui.tab_panels(tabs, value=tab_terminal).classes('w-full bg-transparent'):
                        
                        # Terminal Panel
                        with ui.tab_panel(tab_terminal).style('padding:0; gap:12px; display:flex; flex-direction:column;'):
                            ui.label('Defensive Firewall & Shell Console').style('font-size:12px; color:#64748b; font-weight:600;')
                            
                            cmd_input = ui.input(placeholder='Type command (e.g. iptables, kill, service)...') \
                                .props('outlined dark dense color=green-13') \
                                .style('width:100%; font-family:"JetBrains Mono",monospace; font-size:13px;')
                            
                            async def run_terminal_command(ci=cmd_input):
                                cmd = ci.value or ''
                                if not cmd.strip(): return
                                state['terminal_history'].append(f"[CMD] $ {cmd}")
                                # Mock terminal response
                                cmd_clean = cmd.strip().lower()
                                if 'iptables' in cmd_clean:
                                    state['terminal_history'].append("[SYSTEM] Rule added to iptables chains successfully.")
                                elif 'kill' in cmd_clean:
                                    state['terminal_history'].append("[SYSTEM] Process terminated successfully.")
                                elif 'nslookup' in cmd_clean:
                                    state['terminal_history'].append("[DNS] Query resolved. MX priority 10 mail.cleanrelay.com")
                                elif 'crontab' in cmd_clean:
                                    state['terminal_history'].append("[SYSTEM] User crontab cleared.")
                                elif 'fuser' in cmd_clean:
                                    state['terminal_history'].append("[PORT] Socket process terminated.")
                                elif 'rmmod' in cmd_clean:
                                    state['terminal_history'].append("[KERNEL] Driver module unloaded.")
                                else:
                                    state['terminal_history'].append("[SYSTEM] Command executed.")
                                ci.value = ''
                                render_sandbox.refresh()
                            
                            ui.button('RUN COMMAND', on_click=run_terminal_command).props(
                                'color=green-6 unelevated icon=play_arrow'
                            ).style('font-family:"Orbitron",sans-serif; font-size:11px; align-self:flex-start;')
                        
                        # Code Editor Panel
                        with ui.tab_panel(tab_code).style('padding:0; gap:12px; display:flex; flex-direction:column;'):
                            ui.label('Bug Patch Workspace').style('font-size:12px; color:#64748b; font-weight:600;')
                            
                            code_area = ui.textarea(value=state['code_contents']) \
                                .props('outlined dark rows=12') \
                                .style('width:100%; font-family:"JetBrains Mono",monospace; font-size:12px;')
                            
                            async def save_code(ca=code_area):
                                state['code_contents'] = ca.value or ''
                                ui.notify('Code buffer updated.', type='positive')
                            
                            ui.button('UPDATE CODE BUFFER', on_click=save_code).props(
                                'color=green-6 unelevated icon=save'
                            ).style('font-family:"Orbitron",sans-serif; font-size:11px; align-self:flex-start;')
                        
                        # Security Settings Panel
                        with ui.tab_panel(tab_settings).style('padding:0; gap:20px; display:flex; flex-direction:column;'):
                            ui.label('Server Configurations & Credentials').style('font-size:12px; color:#64748b; font-weight:600;')
                            
                            # Password update
                            if scenario.get('needs_password_change'):
                                with ui.column().style('width:100%; gap:6px;'):
                                    ui.label('Rotate Domain Admin Password:').style('font-size:13px; font-weight:600; color:#e2e8f0;')
                                    pw_input = ui.input(
                                        placeholder='Enter strong password...',
                                        value=state['applied_password']
                                    ).props('outlined dark dense type=password color=green-13') \
                                     .style('width:100%;')
                                    
                                    async def update_pw(pi=pw_input):
                                        state['applied_password'] = pi.value or ''
                                        ui.notify('Password rotated.', type='positive')
                                    
                                    ui.button('SAVE PASSWORD', on_click=update_pw).props('color=green-6 unelevated size=sm').style('font-family:"Orbitron",sans-serif; font-size:11px;')

                            # Custom config radio options
                            if scenario.get('config_options'):
                                with ui.column().style('width:100%; gap:8px;'):
                                    ui.label('Apply Active Configuration Profile:').style('font-size:13px; font-weight:600; color:#e2e8f0;')
                                    opts = scenario['config_options']
                                    opt_labels = {opt: opt.replace('_', ' ').title() for opt in opts}
                                    config_select = ui.radio(
                                        options=opt_labels,
                                        value=state['applied_config']
                                    ).props('dark color=green-13')
                                    
                                    async def save_config(cs=config_select):
                                        state['applied_config'] = cs.value or ''
                                        ui.notify('Configuration applied.', type='positive')
                                        
                                    ui.button('SAVE CONFIGURATION', on_click=save_config).props('color=green-6 unelevated size=sm').style('font-family:"Orbitron",sans-serif; font-size:11px;')

                            if not scenario.get('needs_password_change') and not scenario.get('config_options'):
                                ui.label('No system settings configs required for this scenario. Check Terminal or Code Editor instead.').style('color:#64748b; font-size:13px;')

        render_sandbox()
        _footer()



# ─── Run ───────────────────────────────────────────────────────────────────────
ui.run_with(
    app,
    title='Cyber Incident Simulator',
    storage_secret='cybersec_platform_secret_2024_prod',
    favicon='🛡️',
)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8080, reload=True)