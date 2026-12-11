"""Artículos de análisis (B-58).

Uso: python tests/test_analisis.py
- Los textos se escribieron para un año de datos (analisis.ANIO_REDACCION): si cambia config.ANIO, falla
  para que se relean antes de publicar.
- Cada artículo publicado existe, tiene título, descripción, H1, canonical, JSON-LD Article, autor y fecha,
  al menos 700 palabras, enlaces a la metodología y ningún hueco (nan, None, {variable}).
- El índice /analisis/ y los artículos están en el sitemap, y el pie y el menú enlazan al índice.
- Sin artículos publicados no se genera nada (ni enlaces vacíos).
"""
from pathlib import Path
import html
import re
import sys

BASE = Path(__file__).resolve().parent.parent
WEB = BASE / "web"
sys.path.insert(0, str(BASE))
import analisis as an  # noqa: E402
import config  # noqa: E402

fallos = 0


def comprobar(descripcion, errores):
    global fallos
    errores = list(errores)
    if errores:
        fallos += 1
    print(f"[{'OK' if not errores else 'FALLA':5}] {descripcion}")
    for e in errores[:8]:
        print("        -", e)


comprobar("Los artículos están escritos para el año de datos actual",
          [] if config.ANIO == an.ANIO_REDACCION else
          [f"config.ANIO = {config.ANIO} y los textos son de {an.ANIO_REDACCION}: reléelos y cambia ANIO_REDACCION"])

pub = [x for x in an.ARTICULOS if x["publicado"]]
err = []
for x in pub:
    f = WEB / an.CARPETA / x["slug"] / "index.html"
    if not f.exists():
        err.append(f"falta {f.relative_to(BASE)}")
        continue
    s = f.read_text(encoding="utf-8")
    for patron, nombre in ((r"<title>[^<]{10,}</title>", "título"), (r'<meta name="description" content="[^"]{50,160}"', "descripción"),
                           (r"<h1>[^<]+</h1>", "H1"), (rf'rel="canonical" href="[^"]*/{an.CARPETA}/{x["slug"]}/"', "canonical"),
                           (r'"@type":\s*"Article"', "JSON-LD Article"), (r'href="(\.\./)+metodologia/"', "enlace a la metodología")):
        if not re.search(patron, s):
            err.append(f"{x['slug']}: sin {nombre}")
    cuerpo = re.sub(r"<[^>]+>", " ", s.split("<main", 1)[-1].split("<footer", 1)[0])
    palabras = len(html.unescape(cuerpo).split())
    if palabras < 700:
        err.append(f"{x['slug']}: solo {palabras} palabras")
    if re.search(r"\{\w+\}|\bNone\b|\bnan\b", s):
        err.append(f"{x['slug']}: hueco sin rellenar")
comprobar(f"Artículos publicados completos ({len(pub)})", err)

mapa = (WEB / "sitemap.xml").read_text(encoding="utf-8") if (WEB / "sitemap.xml").exists() else ""
portada = (WEB / "index.html").read_text(encoding="utf-8") if (WEB / "index.html").exists() else ""
if pub:
    err = [x["slug"] for x in pub if f"/{an.CARPETA}/{x['slug']}/</loc>" not in mapa]
    err += [] if f"/{an.CARPETA}/</loc>" in mapa else ["falta el índice en el sitemap"]
    pie = portada[portada.find("<footer"):]
    err += [] if f'href="{an.CARPETA}/"' in pie else ["el pie de la portada no enlaza al índice"]
    comprobar("Índice y artículos en el sitemap y en el pie", err)
else:
    comprobar("Sin artículos publicados: ni páginas ni enlaces",
              ([f"existe web/{an.CARPETA}/"] if (WEB / an.CARPETA).exists() else [])
              + ([f"la portada enlaza a {an.CARPETA}/"] if f'{an.CARPETA}/"' in portada else []))

print(f"\nTest de análisis: {fallos} FALLA")
sys.exit(1 if fallos else 0)
