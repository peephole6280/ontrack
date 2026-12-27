"""Vérifie plans/*.json et les recopie dans index.html. À relancer après chaque modification d'un plan."""
import glob, json, re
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
print("index.html : plans recopiés")
