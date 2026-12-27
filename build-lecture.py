"""Génère lecture/index.html (plan en lecture seule) à partir de index.html. À relancer après chaque modification."""
import os
s = open("index.html", encoding="utf-8").read()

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
cut('<section id="v-weight"', '<dialog id="sheet"')
cut('  <button type="button" class="tab" role="tab" data-v="weight"', '</nav>')
# Pas de validation en lecture seule
cut('<dialog id="sheet"', '<nav class="tabs"')
# Commandes et textes qui n'ont pas de sens en lecture seule
rep('<div class="site" role="group"', '<div class="site" hidden role="group"')
rep(".site{margin-top:12px;", ".site[hidden]{display:none}\n.site:not([hidden]){margin-top:12px;")
os.makedirs("lecture", exist_ok=True)
open("lecture/index.html", "w", encoding="utf-8").write(s)
print("lecture/index.html généré")
