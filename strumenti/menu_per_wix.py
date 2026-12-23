#!/usr/bin/env python3
"""Crea assets/wix/menu-wix.html: il solo menu interattivo, da incollare
nel riquadro HTML della pagina Menu di Wix. Rilanciare dopo ogni build_menu.py."""
import re, pathlib, json, base64, io
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent
s = (R/"menucompleto/index.html").read_text(encoding="utf-8")
css = re.search(r"<style>(.*?)</style>", s, re.S).group(1)
css = re.sub(r"@font-face\{.*?\}\n?", "", css)
corpo = re.search(r'<main id="contenuto">(.*?)</main>\s*<footer class="site-footer">', s, re.S).group(1)
corpo = re.sub(r'<p class="ftr-brand"><a href="\.\./".*?</p>', "", corpo)
dati = re.search(r'<script id="menu-data".*?</script>\s*<script>.*?</script>', s, re.S).group(0)
# foto dentro al codice: nessuna dipendenza da siti esterni
foto = {}
for f in sorted((R/"menu/img").glob("*.jpg")):
    im = Image.open(f).convert("RGB"); im.thumbnail((800, 800)); b = io.BytesIO()
    im.save(b, "WEBP", quality=72, method=6)
    foto[f.name] = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
n = dati.count("(window.AL21_IMG || 'img/') + imgB64"); assert n == 2, n
dati = dati.replace("(window.AL21_IMG || 'img/') + imgB64", "(window.AL21_FOTO[imgB64] || '')")
extra = '''
html,body{margin:0;background:#F5F0E4}
.hdr{top:0 !important}
.hdr-top{display:flex !important;justify-content:flex-end}
.hdr-top .brand{display:none}
'''
out = f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@300;400;600;700&family=Rozha+One&display=swap">
<style>{css}
{extra}
</style></head><body>
{corpo}
<script>window.AL21_FOTO={json.dumps(foto)};</script>
{dati}
</body></html>'''
assert not re.search(r'(src|href)="\.\./', out)
usate = set(re.findall(r'"([\w-]+\.jpg)"', dati)); assert usate <= set(foto), usate - set(foto)
(R/"assets/wix/menu-wix.html").write_text(out, encoding="utf-8")
print(len(out.encode()))
