"""Quiénes somos y Contacto (B-56, requisito de la revisión de AdSense).

Uso: python tests/test_sobre_la_web.py
- Las dos páginas existen, tienen título, descripción, H1, canonical y fecha de actualización.
- Contacto muestra el correo de paginas_legales.TITULAR como enlace mailto.
- Todas las páginas de la web las enlazan desde el pie y desde el menú lateral.
- Están en el sitemap.
- Contacto no tiene formularios (la política de privacidad dice que no hay).
"""
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parent.parent
WEB = BASE / "web"
sys.path.insert(0, str(BASE))
import paginas_legales  # noqa: E402
import sobre_la_web as sw  # noqa: E402

fallos = 0


def comprobar(descripcion, errores):
    global fallos
    errores = list(errores)
    if errores:
        fallos += 1
    print(f"[{'OK' if not errores else 'FALLA':9}] {descripcion}")
    for e in errores[:8]:
        print("            -", e)
    if len(errores) > 8:
        print(f"            ... y {len(errores) - 8} más")


err = []
paginas_sw = {}
for c in sw.PAGINAS:
    f = WEB / c / "index.html"
    if not f.exists():
        err.append(f"falta web/{c}/index.html")
        continue
    s = f.read_text(encoding="utf-8")
    paginas_sw[c] = s
    for patron, nombre in ((r"<title>[^<]{10,}</title>", "título"), (r'<meta name="description" content="[^"]{50,}"', "descripción"),
                           (r"<h1>[^<]+</h1>", "H1"), (rf'rel="canonical" href="[^"]*/{c}/"', "canonical"),
                           (r"Última actualización: \d\d/\d\d/\d{4}", "fecha de actualización")):
        if not re.search(patron, s):
            err.append(f"{c}: sin {nombre}")
    if re.search(r"\{\w+\}|\bNone\b|\bnan\b", s):
        err.append(f"{c}: variable sin rellenar")
comprobar("Quiénes somos y Contacto existen y están completas", err)

email = paginas_legales.TITULAR["email"].strip()
s = paginas_sw.get("contacto", "")
comprobar("Contacto muestra el correo como enlace y no tiene formularios",
          ([] if f'href="mailto:{email}"' in s else ["falta el enlace mailto"])
          + (["tiene un <form>: revisa la política de privacidad"] if "<form" in s else []))

err = []
for f in WEB.rglob("*.html"):
    h = f.read_text(encoding="utf-8")
    pie = h[h.find("<footer"):]
    menu = h[h.find('id="menu"'):h.find("</header>") if "</header>" in h else None] if 'id="menu"' in h else h
    for c in sw.PAGINAS:
        if not re.search(rf'href="(\.\./)*{c}/"', pie):
            err.append(f"{f.relative_to(WEB)}: el pie no enlaza a {c}")
        if not re.search(rf'href="(\.\./)*{c}/"', h.split("<footer")[0]):
            err.append(f"{f.relative_to(WEB)}: el menú no enlaza a {c}")
comprobar("Todas las páginas enlazan a Quiénes somos y Contacto (pie y menú)", err)

mapa = (WEB / "sitemap.xml").read_text(encoding="utf-8") if (WEB / "sitemap.xml").exists() else ""
comprobar("Quiénes somos y Contacto están en el sitemap",
          [c for c in sw.PAGINAS if f"/{c}/</loc>" not in mapa])

sys.exit(1 if fallos else 0)
