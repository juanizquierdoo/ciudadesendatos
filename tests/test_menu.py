"""Comprobaciones del menú lateral (menu_lateral.py).

Uso (desde la carpeta del proyecto):   python tests/test_menu.py
Solo usa la biblioteca estándar. Imprime OK o FALLA y termina con código 1 si algo falla.
La parte interactiva (abrir, cerrar, Esc, foco) se prueba aparte en un navegador.
"""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import sys

BASE = Path(__file__).resolve().parent.parent
WEB = BASE / "web"
resultados = []

# Páginas a las que el menú debe llevar siempre (rutas desde la raíz)
OBLIGATORIAS = ["", "comunidades/", "mapa/", "comparar-ciudades/", "donde-vivir-con-mi-sueldo/",
                "rankings/alquiler-mediano/", "rankings/donde-mas-sube-el-alquiler/",
                "rankings/ciudad-mas-barata-de-cada-comunidad/", "alquiler-barato/madrid/"]


def comprobar(descripcion, errores):
    errores = list(errores)
    estado = "OK" if not errores else "FALLA"
    resultados.append(estado)
    print(f"[{estado:5}] {descripcion}")
    for e in errores[:8]:
        print("        -", e)
    if len(errores) > 8:
        print(f"        ... y {len(errores) - 8} más")


paginas = sorted(WEB.rglob("index.html"))
sin_menu, mal_boton, rotos, menus = [], [], [], {}
for p in paginas:
    s = p.read_text(encoding="utf-8")
    rel = p.relative_to(WEB).as_posix()
    m = re.search(r'<nav id="menu" class="menu" aria-label="Menú">(.*?)</nav>', s, re.S)
    if not m:
        sin_menu.append(rel)
        continue
    if not re.search(r'<button type="button" class="menu-btn" aria-controls="menu" aria-expanded="false" aria-label="Abrir menú">', s):
        mal_boton.append(rel)
    destinos = set()
    for href in re.findall(r'<a [^>]*href="([^"]+)"', m.group(1)):
        u = urlsplit(href)
        destino = (p.parent / unquote(u.path)).resolve()
        if destino.is_dir():
            destino = destino / "index.html"
        if not destino.exists():
            rotos.append(f"{rel}: {href}")
        else:
            destinos.add(destino.relative_to(WEB.resolve()).as_posix())
    menus[rel] = destinos

comprobar(f"Todas las páginas ({len(paginas)}) tienen el menú lateral", sin_menu)
comprobar("El botón del menú es accesible (aria-controls, aria-expanded, aria-label)", mal_boton)
comprobar("Todos los enlaces del menú llevan a páginas que existen", rotos)
faltan = [f"falta {r or 'portada'}" for r in OBLIGATORIAS
          if (r + "index.html") not in menus.get("index.html", set())]
comprobar("El menú enlaza la portada, las herramientas, los rankings y las páginas de alquiler barato", faltan)
distintos = {frozenset(v) for v in menus.values()}
comprobar("El menú es el mismo en todas las páginas", [] if len(distintos) <= 1 else [f"{len(distintos)} versiones distintas"])
js = (WEB / "assets" / "app.js").read_text(encoding="utf-8")
css = (WEB / "assets" / "estilo.css").read_text(encoding="utf-8")
comprobar("El script y los estilos del menú están en app.js y estilo.css",
          [x for x, ok in (("app.js", "menu-btn" in js and "Escape" in js), ("estilo.css", ".menu.abierto" in css)) if not ok])

sys.exit(1 if "FALLA" in resultados else 0)
