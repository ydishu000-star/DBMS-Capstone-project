from pathlib import Path
import shutil

css_dir = Path("static/css")
css_dir.mkdir(parents=True, exist_ok=True)

css = r"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
  --bg:#090d18;
  --surface:#111827;
  --surface2:#182236;
  --surface3:#202c43;
  --primary:#8175ff;
  --blue:#4da9ff;
  --cyan:#42d8e8;
  --text:#f1f5ff;
  --muted:#94a3b8;
  --border:rgba(148,163,184,.13);
  --radius:18px;
}

* { box-sizing:border-box; }

html { scroll-behavior:smooth; }

body {
  margin:0!important;
  min-height:100vh;
  font-family:'DM Sans',sans-serif!important;
  color:var(--text)!important;
  background:
    radial-gradient(ellipse at 12% 0%,rgba(91,79,220,.19),transparent 36%),
    radial-gradient(ellipse at 95% 20%,rgba(31,135,204,.12),transparent 30%),
    var(--bg)!important;
  line-height:1.65;
}

h1,h2,h3,h4,h5 {
  font-family:'Space Grotesk',sans-serif!important;
  color:var(--text)!important;
  letter-spacing:-.6px;
}

h1 { font-size:clamp(28px,4vw,42px)!important;font-weight:700!important; }
h2 { font-size:25px!important;font-weight:650!important; }
h3 { font-size:19px!important; }

p,label,small { color:var(--muted); }

a {
  color:#a5b4fc;
  text-decoration:none;
  transition:color .2s;
}
a:hover { color:#67e8f9; }

nav,header {
  background:rgba(12,18,32,.88)!important;
  border-bottom:1px solid var(--border)!important;
  backdrop-filter:blur(22px);
}

main,.container,.content,.dashboard,.wrapper {
  max-width:1440px;
  margin-left:auto;
  margin-right:auto;
}

.card,.panel,.job,.stat,.stat-card,.dashboard-card,
[class*="card"],[class*="panel"],[class*="stat"] {
  background:linear-gradient(145deg,rgba(25,37,59,.96),rgba(16,25,42,.98))!important;
  border:1px solid var(--border)!important;
  border-radius:var(--radius)!important;
  color:var(--text)!important;
  box-shadow:0 14px 45px rgba(0,0,0,.19);
  transition:transform .22s,border-color .22s,box-shadow .22s;
}

.card:hover,.job:hover,[class*="card"]:hover {
  border-color:rgba(129,117,255,.42)!important;
  box-shadow:0 18px 48px rgba(0,0,0,.27);
  transform:translateY(-3px);
}

button,.btn,input[type="submit"],input[type="button"] {
  border:1px solid rgba(255,255,255,.09)!important;
  border-radius:11px!important;
  padding:11px 19px!important;
  color:white!important;
  background:linear-gradient(115deg,#6558e8,#347de8)!important;
  font-family:'DM Sans',sans-serif!important;
  font-weight:700!important;
  cursor:pointer;
  box-shadow:0 6px 20px rgba(91,82,222,.18);
  transition:all .2s ease;
}

button:hover,.btn:hover,input[type="submit"]:hover {
  transform:translateY(-2px);
  box-shadow:0 10px 27px rgba(91,82,222,.32);
  filter:brightness(1.12);
}

input,select,textarea {
  width:100%;
  max-width:100%;
  background:#0c1526!important;
  border:1px solid #2a3852!important;
  border-radius:10px!important;
  padding:12px 14px!important;
  color:#f1f5f9!important;
  font:inherit!important;
  outline:none!important;
  transition:border-color .2s,box-shadow .2s;
}

input:focus,select:focus,textarea:focus {
  border-color:#8175ff!important;
  box-shadow:0 0 0 3px rgba(129,117,255,.14)!important;
}

input::placeholder,textarea::placeholder { color:#64748b; }

form {
  display:block;
}

form label {
  display:block;
  margin:10px 0 6px;
  font-weight:600;
  font-size:13px;
}

table {
  width:100%;
  border-collapse:separate!important;
  border-spacing:0!important;
  background:#111a2b!important;
  border:1px solid var(--border);
  border-radius:14px;
  overflow:hidden;
}

th {
  background:#1c2941!important;
  color:#c7d2fe!important;
  font-size:12px;
  text-transform:uppercase;
  letter-spacing:.7px;
  font-weight:700;
}

td,th {
  padding:15px!important;
  border-bottom:1px solid var(--border)!important;
  text-align:left;
}

td { color:#dbe5f6; }
tr:last-child td { border-bottom:0!important; }
tbody tr:hover td { background:rgba(129,117,255,.055); }

hr { border:0;border-top:1px solid var(--border); }

img { max-width:100%; }

ul { padding-left:22px; }

.badge,.status,.tag {
  display:inline-block;
  border-radius:30px;
  padding:4px 11px;
  background:rgba(99,102,241,.14);
  color:#c7d2fe;
  font-size:12px;
  font-weight:700;
}

::selection { background:#6558e8;color:white; }

::-webkit-scrollbar { width:8px;height:8px; }
::-webkit-scrollbar-track { background:#0b1220; }
::-webkit-scrollbar-thumb { background:#354365;border-radius:20px; }

@media(max-width:900px) {
  body { padding:14px!important; }
  .container,.content,.dashboard { width:100%!important; }
  table { display:block;overflow-x:auto;white-space:nowrap; }
}

@media(max-width:600px) {
  h1 { font-size:28px!important; }
  h2 { font-size:21px!important; }
  .card,.panel,.job { padding:15px!important; }
  button,.btn { max-width:100%; }
}
"""

(css_dir / "premium.css").write_text(css, encoding="utf-8")

app_path = Path("app.py")
source = app_path.read_text(encoding="utf-8")

marker = "# ===== LOAD_ADVANCED_DESIGN_SYSTEM ====="

if marker in source:
    print("Design system already connected.")
else:
    startup = 'if __name__ == "__main__":'
    if startup not in source:
        raise SystemExit("Could not find app startup section.")

    shutil.copy2(app_path, "app_before_design_system.py")

    integration = r'''
# ===== LOAD_ADVANCED_DESIGN_SYSTEM =====
@app.after_request
def load_advanced_design_system(response):
    if response.content_type and "text/html" in response.content_type:
        html = response.get_data(as_text=True)
        loader = """
<script>
(function(){
  if(document.getElementById('advanced-design-system')) return;
  var link=document.createElement('link');
  link.id='advanced-design-system';
  link.rel='stylesheet';
  link.href='/static/css/premium.css?v=20261201';
  document.head.appendChild(link);
})();
</script>
"""
        if "</body>" in html.lower():
            import re
            html = re.sub(
                r"</body>",
                lambda match: loader + match.group(0),
                html,
                count=1,
                flags=re.IGNORECASE
            )
            response.set_data(html)
    return response
# ===== END ADVANCED DESIGN SYSTEM =====

'''

    source = source.replace(startup, integration + "\n" + startup, 1)
    app_path.write_text(source, encoding="utf-8")

print("Premium design system created.")
print("Stylesheet: static/css/premium.css")
print("Backup: app_before_design_system.py")
