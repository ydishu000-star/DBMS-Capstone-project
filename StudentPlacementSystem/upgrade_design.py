from pathlib import Path
import shutil

path = Path("app.py")

if not path.exists():
    print("ERROR: app.py not found. Open your project folder first.")
    raise SystemExit(1)

source = path.read_text(encoding="utf-8")

if "PREMIUM_PLACEMENT_THEME" in source:
    print("Premium theme is already installed.")
    raise SystemExit(0)

marker = 'if __name__ == "__main__":'

if marker not in source:
    print("ERROR: Could not find Flask startup section.")
    raise SystemExit(1)

upgrade = r'''

# ===== PREMIUM_PLACEMENT_THEME =====
from flask import make_response

@app.after_request
def premium_placement_theme(response):
    if response.content_type and "text/html" in response.content_type:
        css = """
<style id="premium-placement-theme">
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
 --bg:#080d1b;
 --surface:#111a2e;
 --surface2:#17233b;
 --accent:#6366f1;
 --accent2:#38bdf8;
 --text:#edf2ff;
 --muted:#9baac5;
 --border:rgba(148,163,184,.16);
}

* { box-sizing:border-box; }

body {
 font-family:Inter,Arial,sans-serif !important;
 background:radial-gradient(ellipse at top left,#17264b 0%,#080d1b 48%) fixed !important;
 color:var(--text) !important;
 line-height:1.6;
}

h1,h2,h3,h4 {
 color:#f8fafc !important;
 letter-spacing:-.5px;
 font-weight:750 !important;
}

p,label,small { color:var(--muted); }

a {
 color:#7dd3fc;
 text-decoration:none;
 transition:.2s ease;
}

a:hover { color:#a5b4fc; }

nav,header,aside {
 background:rgba(12,20,39,.94) !important;
 border-color:var(--border) !important;
}

button,.btn,input[type=submit] {
 background:linear-gradient(120deg,#4f46e5,#2563eb) !important;
 color:white !important;
 border:0 !important;
 border-radius:10px !important;
 padding:11px 19px !important;
 font-weight:650 !important;
 cursor:pointer;
 transition:transform .2s,box-shadow .2s;
}

button:hover,.btn:hover,input[type=submit]:hover {
 transform:translateY(-2px);
 box-shadow:0 8px 25px rgba(79,70,229,.3);
}

input,select,textarea {
 background:#0b1427 !important;
 color:#f1f5f9 !important;
 border:1px solid #33415f !important;
 border-radius:9px !important;
 padding:11px !important;
 max-width:100%;
}

input:focus,select:focus,textarea:focus {
 outline:none !important;
 border-color:#818cf8 !important;
 box-shadow:0 0 0 3px rgba(99,102,241,.16);
}

.card,.job,.stat,.stat-card,.dashboard-card,.panel,
[class*="card"],[class*="stat"] {
 background:linear-gradient(145deg,#17233b,#101a2e) !important;
 color:#edf2ff !important;
 border:1px solid var(--border) !important;
 border-radius:16px !important;
 box-shadow:0 12px 30px rgba(0,0,0,.18);
 transition:transform .2s,border-color .2s;
}

.card:hover,.job:hover,[class*="card"]:hover {
 border-color:rgba(129,140,248,.5) !important;
 transform:translateY(-3px);
}

table {
 width:100%;
 border-collapse:collapse;
 background:#111a2e !important;
 border-radius:12px;
 overflow:hidden;
}

th {
 background:#202e4c !important;
 color:#c7d2fe !important;
 text-align:left;
}

td,th {
 padding:13px !important;
 border-bottom:1px solid var(--border) !important;
 color:#e2e8f0;
}

tr:hover td { background:#1b2943; }

hr { border-color:var(--border); }

img { max-width:100%; height:auto; }

@media(max-width:768px) {
 body { padding:12px !important; }
 table { display:block; overflow-x:auto; }
 h1 { font-size:26px !important; }
 .card,.job { padding:15px !important; }
}
</style>
"""
        html = response.get_data(as_text=True)
        if "</head>" in html.lower():
            import re
            html = re.sub(
                r"</head>",
                lambda match: css + match.group(0),
                html,
                count=1,
                flags=re.IGNORECASE
            )
            response.set_data(html)
    return response
# ===== END PREMIUM_PLACEMENT_THEME =====

'''

shutil.copy2("app.py", "app_before_premium_backup.py")
source = source.replace(marker, upgrade + "\n" + marker, 1)
path.write_text(source, encoding="utf-8")

print("Premium CSS upgrade installed.")
print("Backup created: app_before_premium_backup.py")
