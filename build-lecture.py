"""Recopie plans/*.json dans index.html, puis génère lecture/index.html (74 km en lecture seule). À relancer après chaque modification."""
import glob, json, os, re
s = open("index.html", encoding="utf-8").read()

plans = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob("plans/*.json"))]
for p in plans:
    n = len(p["weeks"])
    assert p["type"] == "trail", f"{p['id']} : pas encore de règles de placement pour le type {p['type']}"
    assert re.fullmatch(r"[a-z0-9-]+", p["id"]) and p["name"]
    assert [x for q in p["phases"] for x in range(q["from"], q["to"] + 1)] == list(range(1, n + 1)), "phases incomplètes"
    assert all(1 <= g["week"] <= n for g in p["goals"]) and p["weeks"][-1].get("final") and p["weeks"][-1].get("race")
    assert all(w["t"] in ("C", "A", "R", "Rc", "T") and (w["t"] != "R" or w.get("raceMin")) for w in p["weeks"])
assert len({p["id"] for p in plans}) == len(plans)
a, z = s.index("/*PLANS*/") + 9, s.index("/*FIN*/")
s = s[:a] + json.dumps(plans, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + s[z:]
open("index.html", "w", encoding="utf-8").write(s)

def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)

def cut(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    i = s.index(a)
    s = s[:i] + s[s.index(b, i):]

rep("const RO=false;", "const RO=true;")
# Pas d'installation ni de service worker propres à cette page
cut("\n<script>\n// Recharge la page", "\n</body>")
rep('<link rel="manifest" href="manifest.webmanifest">', '<meta name="robots" content="noindex">')
rep('href="icon-192.png"', 'href="../icon-192.png"')
rep('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"')
cut("// Copie des saisies sur GitHub", "const sync=RO")
cut('  <div class="sec" id="done-sec"', '  <details class="fold"')
# Ni poids ni connexion en lecture seule (la section Connexion suit celle du poids, son onglet aussi)
cut('<div class="run-bar" id="run-bar"', '<section id="v-week"')
cut('<section id="v-weight"', '<dialog id="sheet"')
rep("</svg>Suivi</button>", "</svg>Plan</button>")
cut('  <button type="button" class="tab" role="tab" data-v="weight"', '</nav>')
# Pas de validation en lecture seule
cut('<dialog id="sheet"', '<nav class="tabs"')
# Commandes et textes qui n'ont pas de sens en lecture seule
rep('<div class="site" role="group"', '<div class="site" hidden role="group"')
os.makedirs("lecture", exist_ok=True)
open("lecture/index.html", "w", encoding="utf-8").write(s)
print("lecture/index.html généré")
