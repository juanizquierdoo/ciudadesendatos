"""Comprobaciones de la descarga de datos en CSV y JSON (descarga_datos.py, B-54).

Uso (desde la carpeta del proyecto):   python tests/test_descarga_datos.py
Solo usa la biblioteca estándar. Imprime OK o FALLA y termina con código 1 si algo falla.
"""
from pathlib import Path
import csv
import json
import re
import sys

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import descarga_datos as dd  # noqa: E402

WEB = BASE / "web"
CARP = WEB / dd.SLUG
DATOS = BASE / "datos_limpios" / "ciudades_nivel1.json"
REFERENCIA = {"28079": ("868,75", "53213", "19,6"), "46250": ("680,83", "42374", "19,3"), "47186": ("530,83", "39685", "16,1")}
resultados = []


def comprobar(descripcion, errores):
    errores = list(errores)
    estado = "OK" if not errores else "FALLA"
    resultados.append(estado)
    print(f"[{estado:5}] {descripcion}")
    for e in errores[:8]:
        print("        -", e)


ficheros = [dd.F_CIUDADES, dd.F_DISTRITOS, dd.F_EVOLUCION, dd.F_JSON, dd.F_LEEME, "index.html"]
falta = [f for f in ficheros if not (CARP / f).exists()]
comprobar("Existen la página y los ficheros de descarga", falta)
if falta:
    sys.exit(1)


def leer(f):
    b = (CARP / f).read_bytes()
    return b.startswith(b"\xef\xbb\xbf"), list(csv.DictReader(b.decode("utf-8-sig").splitlines(), delimiter=";"))


fuente = json.loads(DATOS.read_text(encoding="utf-8"))["ciudades"]
pag = (CARP / "index.html").read_text(encoding="utf-8")
fichas = {p.parent.name for p in WEB.glob("*/index.html")}
web_ciudades = [c for c in fuente if c["slug"] in fichas]
bom_c, ciu = leer(dd.F_CIUDADES)
bom_d, dis = leer(dd.F_DISTRITOS)
bom_e, evo = leer(dd.F_EVOLUCION)
js = json.loads((CARP / dd.F_JSON).read_text(encoding="utf-8"))

# 1. Formato: BOM (Excel), «;», cabecera = columnas definidas en el módulo
err = [f for f, b in ((dd.F_CIUDADES, bom_c), (dd.F_DISTRITOS, bom_d), (dd.F_EVOLUCION, bom_e)) if not b]
comprobar("Los CSV llevan BOM UTF-8 y separador «;» (se abren bien en Excel en español)", err + ([] if ciu and ";" in (CARP / dd.F_CIUDADES).read_text(encoding="utf-8-sig").splitlines()[0] else ["sin «;»"]))

# 2. Una fila por ciudad con ficha y por distrito
err = []
if len(ciu) != len(web_ciudades):
    err.append(f"{len(ciu)} filas de ciudades y {len(web_ciudades)} fichas")
n_dis = sum(len(c["distritos"]) for c in web_ciudades)
if len(dis) != n_dis:
    err.append(f"{len(dis)} filas de distritos y {n_dis} en el JSON")
if len(js["ciudades"]) != len(ciu):
    err.append("el JSON no tiene las mismas ciudades que el CSV")
comprobar(f"Una fila por ciudad ({len(ciu)}) y por distrito ({len(dis)}); JSON con las mismas ciudades", err)

# 3. Valores de referencia
err = []
por_cod = {r["cod_ine"]: r for r in ciu}
for cod, (alq, renta, pct) in REFERENCIA.items():
    r = por_cod.get(cod)
    got = (r["alquiler_mediano_mes_eur"], r["renta_neta_media_hogar_eur"], r["alquiler_sobre_renta_pct"]) if r else None
    if got != (alq, renta, pct):
        err.append(f"{cod}: {got} en vez de {(alq, renta, pct)}")
    j = next((x for x in js["ciudades"] if x["cod_ine"] == cod), None)
    if not j or (j["alquiler_mediano_mes_eur"], j["renta_neta_media_hogar_eur"], j["alquiler_sobre_renta_pct"]) != (float(alq.replace(",", ".")), int(renta), float(pct.replace(",", "."))):
        err.append(f"{cod}: el JSON no coincide")
comprobar("Valores de referencia (Madrid, Valencia, Valladolid) en CSV y JSON", err)

# 4. Regla de fiabilidad: menos de 30 inmuebles = alquiler vacío
err = []
for nombre, filas in (("distritos", dis), ("evolución", evo), ("ciudades", ciu)):
    for r in filas:
        n = int(r["inmuebles_muestra"]) if r["inmuebles_muestra"] else None
        esperado = dd.fiabilidad(n) if (n is not None or nombre != "evolución") else r["fiabilidad_alquiler"]
        if r["fiabilidad_alquiler"] != esperado:
            err.append(f"{nombre} {r['cod_ine']}: fiabilidad {r['fiabilidad_alquiler']} con {n} inmuebles")
        if (n is None or n < 30) and (r["alquiler_mediano_mes_eur"] or r["alquiler_eur_m2"]):
            err.append(f"{nombre} {r['cod_ine']} {r.get('anio', '')}: alquiler publicado con {n} inmuebles")
comprobar("Menos de 30 inmuebles = alquiler vacío; 30-99 = pocos_datos", err)

# 5. Sin nan/None, sin códigos postales y sin barrios de OSM
err = []
textos = {f: (CARP / f).read_text(encoding="utf-8-sig") for f in (dd.F_CIUDADES, dd.F_DISTRITOS, dd.F_EVOLUCION, dd.F_JSON)}
for f, t in textos.items():
    if re.search(r"(?<![A-Za-z])(nan|None|NaN|null)(?![A-Za-z])", t.replace('"nombre_oficial":null', "").replace(":null", "")):
        err.append(f"{f}: nan/None")
    if re.search(r"\bCP\s?\d{5}\b|\b(0[1-9]|[1-4]\d|5[0-2])\d{3}\b(?=\s*[·)])", t):
        err.append(f"{f}: parece llevar un código postal")
oficiales = {x["codigo"]: x["nombre"] for c in fuente for x in c["distritos"] if x.get("con_nombre_oficial")}
for r in dis:
    if r["nombre_oficial"] and oficiales.get(r["cod_ine_distrito"]) != r["nombre_oficial"]:
        err.append(f"{r['cod_ine_distrito']}: nombre no oficial «{r['nombre_oficial']}»")
if '"barrios":' in textos[dd.F_JSON]:
    err.append("el JSON lleva la lista de barrios (OSM/ODbL o CC BY-SA)")
comprobar("Sin nan/None, sin códigos postales y solo nombres oficiales de distrito (nada de OSM)", err)

# 6. La evolución coincide con el JSON de origen
err = []
por = {(r["cod_ine"], int(r["anio"])): r for r in evo}
for c in web_ciudades:
    for s in c["serie_alquiler"]:
        r = por.get((c["cod_muni"], s["anio"]))
        if s.get("inmuebles") and s["inmuebles"] >= 30 and s.get("alquiler_mes") is not None:
            if not r or abs(float(r["alquiler_mediano_mes_eur"].replace(",", ".")) - s["alquiler_mes"]) > 0.005:
                err.append(f"{c['slug']} {s['anio']}: no coincide")
comprobar("Evolución año a año igual que en las fichas", err)

# 7. Metadatos, licencia, cita y fechas
err = []
m = js.get("metadatos", {})
for k in ("licencia", "como_citar", "fuentes", "generado", "columnas"):
    if not m.get(k):
        err.append(f"falta metadatos.{k}")
for f in m.get("fuentes", []):
    if not (f.get("cita") and f.get("actualizado") and f.get("licencia")):
        err.append(f"fuente sin cita, fecha o licencia: {f.get('tema')}")
leeme = (CARP / dd.F_LEEME).read_text(encoding="utf-8-sig")
for frase in ("CC BY 4.0", "Elaboración propia con datos extraídos del sitio web del INE", "Ministerio de Vivienda y Agenda Urbana", "SEPE", "Transportes"):
    if frase not in leeme or frase not in pag:
        err.append(f"«{frase}» falta en LEEME.txt o en la página")
comprobar("Licencia, cita, fuentes y fechas en el JSON, en LEEME.txt y en la página", err)

# 8. Página: enlaces a los ficheros, diccionario completo, Dataset con distribution, sitemap, portada, menú y pie
err = []
for f in (dd.F_CIUDADES, dd.F_DISTRITOS, dd.F_EVOLUCION, dd.F_JSON):
    if f'href="{f}"' not in pag:
        err.append(f"la página no enlaza {f}")
for cab in (ciu[0].keys(), dis[0].keys(), evo[0].keys()):
    for k in cab:
        if f"<code>{k}</code>" not in pag:
            err.append(f"columna sin explicar: {k}")
ld = [json.loads(x.replace("<\\/", "</")) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', pag, re.S)]
ds = next((x for x in ld if x.get("@type") == "Dataset"), {})
if len(ds.get("distribution", [])) != 4:
    err.append("Dataset sin las 4 distribuciones")
if f"/{dd.SLUG}/</loc>" not in (WEB / "sitemap.xml").read_text(encoding="utf-8"):
    err.append("no está en el sitemap")
if f'href="{dd.SLUG}/"' not in (WEB / "index.html").read_text(encoding="utf-8"):
    err.append("sin tarjeta en la portada")
madrid = (WEB / "madrid" / "index.html").read_text(encoding="utf-8")
if madrid.count(f'href="../{dd.SLUG}/"') < 2:
    err.append("la ficha de Madrid no la enlaza desde el menú y el pie")
comprobar("Página con enlaces, diccionario de todas las columnas, Dataset, sitemap, portada, menú y pie", err)

print(f"\nTest de descarga de datos: {resultados.count('OK')} OK, {resultados.count('FALLA')} FALLA")
sys.exit(1 if "FALLA" in resultados else 0)
