"""
Patch script: reads new_pages.py content and splices it + footer updates into main.py
"""

with open('new_pages.py', 'r', encoding='utf-8') as f:
    NEW_PAGES = f.read()

OLD_RESOURCES = (
    "            with ui.element('div').classes('footer-col'):\n"
    "                ui.label('RESOURCES').classes('footer-col-title')\n"
    "                ui.html('<a href=\"#\">Documentation</a>'\n"
    "                        '<a href=\"#\">Support</a>'\n"
    "                        '<a href=\"#\">Submit Feedback</a>')"
)
NEW_RESOURCES = (
    "            with ui.element('div').classes('footer-col'):\n"
    "                ui.label('RESOURCES').classes('footer-col-title')\n"
    "                ui.html('<a href=\"/docs\">Documentation</a>'\n"
    "                        '<a href=\"/support\">Support</a>'\n"
    "                        '<a href=\"/feedback\">Submit Feedback</a>')"
)

OLD_COMPANY = (
    "            with ui.element('div').classes('footer-col'):\n"
    "                ui.label('COMPANY').classes('footer-col-title')\n"
    "                ui.html('<a href=\"/about\">About Us</a>'\n"
    "                        '<a href=\"#\">Contact Us</a>'\n"
    "                        '<a href=\"#\">Affiliates</a>'\n"
    "                        '<a href=\"#\">Privacy Policy</a>')"
)
NEW_COMPANY = (
    "            with ui.element('div').classes('footer-col'):\n"
    "                ui.label('COMPANY').classes('footer-col-title')\n"
    "                ui.html('<a href=\"/about\">About Us</a>'\n"
    "                        '<a href=\"/contact\">Contact Us</a>'\n"
    "                        '<a href=\"/affiliates\">Affiliates</a>'\n"
    "                        '<a href=\"/privacy\">Privacy Policy</a>')"
)

REGISTER_MARKER = (
    "# \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\n"
    "# PAGE 1: REGISTER\n"
    "# \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\n"
)

with open('backend/main.py', 'r', encoding='utf-8') as f:
    src = f.read()

print("Resources match:", OLD_RESOURCES in src)
print("Company match:", OLD_COMPANY in src)
print("Register marker match:", REGISTER_MARKER in src)

src = src.replace(OLD_RESOURCES, NEW_RESOURCES, 1)
src = src.replace(OLD_COMPANY, NEW_COMPANY, 1)
src = src.replace(REGISTER_MARKER, NEW_PAGES + '\n\n' + REGISTER_MARKER, 1)

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.write(src)

print('Done. Lines:', src.count('\n'))
