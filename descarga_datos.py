"""Descarga de datos abiertos en CSV y JSON (Fase 2, último punto de la hoja de ruta; B-54).

    /descargar-datos/                                  página con los ficheros, el diccionario de columnas y cómo citar
    /descargar-datos/ciudadesendatos-ciudades.csv      una fila por ciudad (último dato de cada tema)
    /descargar-datos/ciudadesendatos-distritos.csv     una fila por distrito
    /descargar-datos/ciudadesendatos-evolucion.csv     una fila por ciudad y año (alquiler, renta, paro, valor tasado)
    /descargar-datos/ciudadesendatos.json              todo lo anterior junto, con metadatos (fuentes, licencias, fechas)
    /descargar-datos/LEEME.txt                         licencia y cita, para quien baje solo un fichero

Solo usa datos que ya están en ciudades_nivel1.json: no hay datos nuevos ni estimaciones nuevas.
Se aplican las mismas reglas que en la web:
- Fiabilidad del alquiler: menos de 30 inmuebles = celda vacía (no se publica el alquiler);
  de 30 a 99 = se publica con fiabilidad "pocos_datos".
- Nada de códigos postales.
- Nombres de distrito: solo los oficiales (con_nombre_oficial). Las etiquetas con barrios de
  OpenStreetMap (ODbL) o de Málaga (CC BY-SA) NO van en los ficheros, para que todo el conjunto
  se pueda publicar con una sola licencia (CC BY 4.0). Cada fila lleva el enlace a su ficha.

Formato CSV pensado para abrirse con doble clic en Excel en español: separador «;», coma decimal y
UTF-8 con BOM. En Python: pd.read_csv(url, sep=";", decimal=",", dtype={"cod_ine": str}).

Las columnas se definen una sola vez (COL_CIUDADES, COL_DISTRITOS, COL_EVOLUCION): de ahí salen la
cabecera de cada CSV y el diccionario de la página. Para añadir un dato de un módulo nuevo: una línea
en la lista que toque, con su función que lo saca de la ciudad.

generar_web.py solo hace tres cosas con este módulo: tarjeta() en la portada, generar() en main()
(devuelve la URL para el sitemap) y el enlace del pie. El menú lateral lo enlaza en «Herramientas».
Test: tests/test_descarga_datos.py.
"""
import csv
import io
import json

import herramienta_sueldo as hs
import paro
import precio_vivienda

SLUG = "descargar-datos"
TITULO = "Descargar datos (CSV y JSON)"
H1 = "Descarga los datos de alquiler, renta y población de las ciudades de España"
DESC_TARJETA = "Todos los datos de la web en CSV y JSON, con licencia abierta: ciudades, distritos y evolución año a año."
F_CIUDADES = "ciudadesendatos-ciudades.csv"
F_DISTRITOS = "ciudadesendatos-distritos.csv"
F_EVOLUCION = "ciudadesendatos-evolucion.csv"
F_JSON = "ciudadesendatos.json"
F_LEEME = "LEEME.txt"
MIN_MOSTRAR, MIN_OK = 30, 100      # misma regla de fiabilidad que toda la web
_TODAS = []                        # ciudades de la web (las fija generar())


def tarjeta(root):
    return (f'<a class="card" href="{root}{SLUG}/"><strong>{hs._esc(TITULO)}</strong>'
            f'<span>{hs._esc(DESC_TARJETA)}</span></a>')


def enlace_pie(root):
    return f'<li><a href="{root}{SLUG}/">Descargar datos</a></li>'


# ------------------------------------------------------------------ reglas
def fiabilidad(inmuebles):
    if inmuebles is None or inmuebles < MIN_MOSTRAR:
        return "no_mostrar"
    return "ok" if inmuebles >= MIN_OK else "pocos_datos"


def _alq(x, clave):
    """Dato de alquiler solo si hay 30 inmuebles o más (regla de fiabilidad)."""
    return x.get(clave) if fiabilidad(x.get("inmuebles")) != "no_mostrar" else None


def _ccaa(gw, c):
    x = gw.ccaa_de(c)
    return x["nombre"] if x else None


def _url(gw, ruta):
    return gw.url_abs(ruta) or f"/{ruta}"


def _paro(c, k):
    return (c.get("paro") or {}).get(k)


def _compra(c, k):
    return (c.get("compra") or {}).get(k)


# [columna, descripción, fuente, función(gw, ciudad[, fila])]
INE, VIV, SEPE, TRA, PROPIA = "INE (ADRH)", "Ministerio de Vivienda (SERPAVI)", "SEPE", "Ministerio de Transportes", "Estimación propia"


def COL_CIUDADES(gw):
    A = gw.ANIO
    return [
        ["cod_ine", "Código INE del municipio (5 cifras; léelo como texto para no perder el cero inicial)", INE, lambda c: c["cod_muni"]],
        ["ciudad", "Nombre oficial del municipio", INE, lambda c: c["nombre"]],
        ["provincia", "Provincia", INE, lambda c: c["provincia"]],
        ["comunidad_autonoma", "Comunidad autónoma", INE, lambda c: _ccaa(gw, c)],
        ["poblacion", f"Población ({A})", INE, lambda c: c.get("poblacion")],
        ["edad_media", f"Edad media de la población ({A})", INE, lambda c: c.get("edad_media")],
        ["pct_menores_18", f"% de población menor de 18 años ({A})", INE, lambda c: c.get("pct_menor_18")],
        ["pct_65_y_mas", f"% de población de 65 años o más ({A})", INE, lambda c: c.get("pct_65_mas")],
        ["pct_nacionalidad_espanola", f"% de población con nacionalidad española ({A})", INE, lambda c: c.get("pct_espanola")],
        ["pct_hogares_unipersonales", f"% de hogares de una sola persona ({A})", INE, lambda c: c.get("pct_unipersonales")],
        ["tamano_medio_hogar", f"Personas por hogar ({A})", INE, lambda c: c.get("tam_hogar")],
        ["renta_neta_media_hogar_eur", f"Renta neta media por hogar, euros al año ({A})", INE, lambda c: c.get("renta_hogar")],
        ["renta_neta_media_persona_eur", f"Renta neta media por persona, euros al año ({A})", INE, lambda c: c.get("renta_persona")],
        ["renta_mediana_unidad_consumo_eur", f"Mediana de la renta por unidad de consumo, euros al año ({A})", INE, lambda c: c.get("renta_mediana_uc")],
        ["alquiler_mediano_mes_eur", f"Alquiler mediano de un piso, euros al mes ({A}). Vacío si hay menos de 30 inmuebles", VIV, lambda c: _alq(c, "alquiler_mes")],
        ["alquiler_eur_m2", f"Alquiler mediano por m², euros al mes ({A})", VIV, lambda c: _alq(c, "eur_m2")],
        ["alquiler_eur_m2_p25", f"Percentil 25 del alquiler por m² ({A})", VIV, lambda c: _alq(c, "eur_m2_p25")],
        ["alquiler_eur_m2_p75", f"Percentil 75 del alquiler por m² ({A})", VIV, lambda c: _alq(c, "eur_m2_p75")],
        ["superficie_mediana_m2", f"Superficie mediana de los pisos alquilados, m² ({A})", VIV, lambda c: _alq(c, "superficie_m2")],
        ["inmuebles_muestra", f"Pisos alquilados declarados en el IRPF que forman la muestra ({A})", VIV, lambda c: c.get("inmuebles")],
        ["fiabilidad_alquiler", "ok = 100 inmuebles o más; pocos_datos = de 30 a 99 (interprétalo con cuidado); no_mostrar = menos de 30 (alquiler vacío)", PROPIA, lambda c: fiabilidad(c.get("inmuebles"))],
        ["alquiler_sobre_renta_pct", "Alquiler mediano × 12 / renta neta media del hogar, en %. Aproximación: compara la mediana de los inquilinos con la media de todos los hogares", PROPIA, lambda c: _alq(c, "alquiler_pct_renta")],
        ["paro_registrado", "Parados registrados en las oficinas de empleo el último día del mes de paro_mes (no es la tasa de paro de la EPA)", SEPE, lambda c: _paro(c, "total")],
        ["paro_mes", "Mes del dato de paro (AAAA-MM)", SEPE, lambda c: (lambda m: f"{m[:4]}-{m[4:]}" if m else None)(_paro(c, "mes"))],
        ["paro_por_100_hab_18_64", "Parados registrados por cada 100 habitantes de 18 a 64 años", PROPIA, lambda c: _paro(c, "por_100")],
        ["valor_tasado_eur_m2", "Valor tasado medio de la vivienda libre, euros/m², en el trimestre de valor_tasado_trimestre", TRA, lambda c: _compra(c, "valor_m2")],
        ["valor_tasado_trimestre", "Trimestre del valor tasado (AAAATn)", TRA, lambda c: _compra(c, "periodo")],
        ["tasaciones", "Número de tasaciones de ese trimestre", TRA, lambda c: _compra(c, "tasaciones")],
        ["rentabilidad_bruta_alquiler_pct", f"Alquiler por m² × 12 / valor tasado medio de {A}, en %. Rentabilidad bruta aproximada", PROPIA, lambda c: _compra(c, "rentabilidad")],
        ["url_ficha", "Ficha de la ciudad en ciudadesendatos", "ciudadesendatos", lambda c: _url(gw, f"{c['slug']}/")],
    ]


def COL_DISTRITOS(gw):
    A = gw.ANIO
    return [
        ["cod_ine_distrito", "Código INE del distrito (7 cifras: municipio + distrito)", INE, lambda c, x: x["codigo"]],
        ["cod_ine", "Código INE del municipio", INE, lambda c, x: c["cod_muni"]],
        ["ciudad", "Municipio", INE, lambda c, x: c["nombre"]],
        ["numero_distrito", "Número del distrito dentro del municipio", INE, lambda c, x: x["numero"]],
        ["nombre_oficial", "Nombre oficial del distrito, solo cuando el ayuntamiento lo publica con una licencia abierta y coincide con el distrito del INE. Vacío en el resto: en la ficha se nombra por sus barrios o calles", "Ayuntamiento", lambda c, x: x["nombre"] if x.get("con_nombre_oficial") else None],
        ["renta_neta_media_hogar_eur", f"Renta neta media por hogar, euros al año ({A})", INE, lambda c, x: x.get("renta_hogar")],
        ["renta_neta_media_persona_eur", f"Renta neta media por persona, euros al año ({A})", INE, lambda c, x: x.get("renta_persona")],
        ["alquiler_mediano_mes_eur", f"Alquiler mediano de un piso, euros al mes ({A}). Vacío si hay menos de 30 inmuebles", VIV, lambda c, x: _alq(x, "alquiler_mes")],
        ["alquiler_eur_m2", f"Alquiler mediano por m², euros al mes ({A})", VIV, lambda c, x: _alq(x, "eur_m2")],
        ["superficie_mediana_m2", f"Superficie mediana de los pisos alquilados, m² ({A})", VIV, lambda c, x: _alq(x, "superficie_m2")],
        ["inmuebles_muestra", "Pisos alquilados declarados que forman la muestra", VIV, lambda c, x: x.get("inmuebles")],
        ["fiabilidad_alquiler", "ok, pocos_datos o no_mostrar (igual que en el fichero de ciudades)", PROPIA, lambda c, x: fiabilidad(x.get("inmuebles"))],
        ["alquiler_sobre_renta_pct", "Alquiler mediano × 12 / renta neta media del hogar del distrito, en %", PROPIA, lambda c, x: _alq(x, "alquiler_pct_renta")],
        ["url_ficha", "Ficha de la ciudad (tabla de distritos)", "ciudadesendatos", lambda c, x: _url(gw, f"{c['slug']}/")],
    ]


def COL_EVOLUCION(gw):
    mes = next((c["paro"]["mes_texto"].split(" de ")[0] for c in _TODAS if c.get("paro")), "el mismo mes")
    tri = next((c["compra"]["periodo"][-1] + ".º trimestre" for c in _TODAS if c.get("compra")), "mismo trimestre")
    return [
        ["cod_ine", "Código INE del municipio", INE, None],
        ["ciudad", "Municipio", INE, None],
        ["anio", "Año", "", None],
        ["alquiler_mediano_mes_eur", "Alquiler mediano de un piso, euros al mes. Vacío si ese año hay menos de 30 inmuebles", VIV, None],
        ["alquiler_eur_m2", "Alquiler mediano por m², euros al mes. Para comparar años, mejor esta columna: el alquiler al mes depende del tamaño de los pisos de cada año", VIV, None],
        ["inmuebles_muestra", "Pisos alquilados declarados que forman la muestra de ese año", VIV, None],
        ["fiabilidad_alquiler", "ok, pocos_datos o no_mostrar", PROPIA, None],
        ["renta_neta_media_hogar_eur", "Renta neta media por hogar, euros al año (desde 2015)", INE, None],
        ["paro_registrado", f"Parados registrados en {mes} de cada año", SEPE, None],
        ["valor_tasado_eur_m2", f"Valor tasado medio de la vivienda libre, euros/m², en el {tri} de cada año", TRA, None],
    ]


def filas_evolucion(c):
    alq = {s["anio"]: s for s in c.get("serie_alquiler", [])}
    ren = {s["anio"]: s.get("renta_hogar") for s in c.get("serie_renta", [])}
    par = {s["anio"]: s.get("total") for s in (c.get("paro") or {}).get("serie", [])}
    com = {s["anio"]: s.get("valor_m2") for s in (c.get("compra") or {}).get("serie", [])}
    out = []
    for a in sorted(set(alq) | set(ren) | set(par) | set(com)):
        s = alq.get(a, {})
        fila = [c["cod_muni"], c["nombre"], a, _alq(s, "alquiler_mes"), _alq(s, "eur_m2"), s.get("inmuebles"),
                fiabilidad(s.get("inmuebles")) if a in alq else None, ren.get(a), par.get(a), com.get(a)]
        if any(v is not None for v in fila[3:]):
            out.append(fila)
    return out


# ------------------------------------------------------------------ ficheros
def _celda(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "sí" if v else "no"
    if isinstance(v, float):
        if v.is_integer():
            return str(int(v))
        return repr(round(v, 4)).replace(".", ",")
    return str(v)


def csv_texto(cabecera, filas):
    """CSV para Excel en español: «;», coma decimal y BOM (lo añade escribir_bytes)."""
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow(cabecera)
    for f in filas:
        w.writerow([_celda(v) for v in f])
    return buf.getvalue()


def _num(v):
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def tablas(gw, todas):
    cc, cd, ce = COL_CIUDADES(gw), COL_DISTRITOS(gw), COL_EVOLUCION(gw)
    t_c = [[f(c) for _, _, _, f in cc] for c in todas]
    t_d = [[f(c, x) for _, _, _, f in cd] for c in todas for x in c.get("distritos", [])]
    t_e = [f for c in todas for f in filas_evolucion(c)]
    return (cc, t_c), (cd, t_d), (ce, t_e)


def fuentes(gw):
    """Fuentes con su cita, fecha y licencia (las mismas que el pie de la web)."""
    return [
        {"tema": "Alquiler", "fuente": "Ministerio de Vivienda y Agenda Urbana, Sistema Estatal de Referencia del Precio del Alquiler de Vivienda (SERPAVI)",
         "cita": "Origen de los datos: Ministerio de Vivienda y Agenda Urbana", "datos_de": gw.ANIO, "actualizado": gw.FECHA_SERPAVI,
         "licencia": "Reutilización permitida, también comercial (aviso legal de mivau.gob.es)", "url": "https://www.mivau.gob.es/ministerio/aviso-legal"},
        {"tema": "Renta y población", "fuente": "INE, Atlas de Distribución de Renta de los Hogares (ADRH)",
         "cita": "Elaboración propia con datos extraídos del sitio web del INE: www.ine.es", "datos_de": gw.ANIO, "actualizado": gw.FECHA_ADRH,
         "licencia": "CC BY 4.0", "url": "https://ine.es/dyngs/AYU/es/index.htm?cid=125"},
        {"tema": "Paro registrado", "fuente": "Servicio Público de Empleo Estatal (SEPE), Paro registrado por municipio",
         "cita": "Fuente: Servicio Público de Empleo Estatal (SEPE)", "datos_de": next((c["paro"]["mes_texto"] for c in _TODAS if c.get("paro")), ""),
         "actualizado": paro.DESCARGA, "licencia": "CC BY 4.0", "url": "https://datos.gob.es/"},
        {"tema": "Precio de compra", "fuente": "Ministerio de Transportes y Movilidad Sostenible, Boletín Estadístico, valor tasado de la vivienda libre",
         "cita": "Origen de los datos: Ministerio de Transportes y Movilidad Sostenible", "datos_de": next((c["compra"]["periodo_texto"] for c in _TODAS if c.get("compra")), ""),
         "actualizado": precio_vivienda.PUBLICADO, "licencia": "Reutilización permitida, también comercial (aviso legal de transportes.gob.es)",
         "url": "https://www.transportes.gob.es/aviso-legal"},
    ]


def cita(gw):
    return (f"ciudadesendatos ({gw.ANIO}), {_url(gw, SLUG + '/')}, con datos del Ministerio de Vivienda y Agenda Urbana (SERPAVI), "
            "del INE (ADRH), del SEPE y del Ministerio de Transportes y Movilidad Sostenible.")


def json_datos(gw, todas):
    (cc, t_c), (cd, t_d), (ce, t_e) = tablas(gw, todas)
    dic = lambda cols: {k: d_ for k, d_, *_ in cols}
    ciudades = []
    for c, fila in zip(todas, t_c):
        o = {k: _num(v) for (k, *_), v in zip(cc, fila)}
        o["distritos"] = [{k: _num(v) for (k, *_), v in zip(cd, f) if k not in ("cod_ine", "ciudad", "url_ficha")}
                          for f in t_d if f[1] == c["cod_muni"]]
        o["evolucion"] = [{k: _num(v) for (k, *_), v in zip(ce, f) if k not in ("cod_ine", "ciudad")}
                          for f in t_e if f[0] == c["cod_muni"]]
        ciudades.append(o)
    meta = {
        "titulo": f"Alquiler, renta, población, paro y precio de la vivienda en las ciudades de España ({gw.ANIO})",
        "editor": "ciudadesendatos", "web": _url(gw, ""), "pagina": _url(gw, SLUG + "/"),
        "generado": gw.FECHA_GEN, "anio_datos": gw.ANIO, "periodo_alquiler": f"{gw.ANIO_INICIO_ALQUILER}-{gw.ANIO}",
        "ambito": f"Municipios de España de más de {gw.MIN_POB} habitantes con alquiler fiable",
        "licencia": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/deed.es) para los datos elaborados por ciudadesendatos; "
                    "los datos de origen mantienen la licencia de sus fuentes",
        "como_citar": cita(gw), "fuentes": fuentes(gw),
        "aviso": "Los indicadores combinados (alquiler sobre la renta, parados por cada 100 habitantes, rentabilidad bruta) son "
                 "estimaciones propias y aproximadas. ciudadesendatos no está vinculada al INE, a los Ministerios de Vivienda y de "
                 "Transportes ni al SEPE.",
        "columnas": {"ciudad": dic(cc), "distrito": dic([x for x in cd if x[0] not in ("cod_ine", "ciudad", "url_ficha")]),
                     "evolucion": dic([x for x in ce if x[0] not in ("cod_ine", "ciudad")])},
    }
    return {"metadatos": meta, "ciudades": ciudades}


def leeme(gw, n_c, n_d, n_e):
    fs = "\n".join(f"- {f['tema']}: {f['fuente']}. Cita: «{f['cita']}». Datos de {f['datos_de']}; actualizado el {f['actualizado']}. "
                   f"Licencia: {f['licencia']}." for f in fuentes(gw))
    t = (f"ciudadesendatos: datos abiertos\n{'=' * 31}\n\n"
         f"Explicación de cada columna: {_url(gw, SLUG + '/')}\n"
         f"Generado el {gw.fecha_es(gw.FECHA_GEN) if gw.FECHA_GEN else ''}.\n\n"
         f"{F_CIUDADES}: {n_c} ciudades, una fila por ciudad.\n{F_DISTRITOS}: {n_d} distritos.\n"
         f"{F_EVOLUCION}: {n_e} filas, una por ciudad y año.\n{F_JSON}: todo junto, con metadatos.\n\n"
         "CSV: separador «;», coma decimal, UTF-8. Se abren con doble clic en Excel.\n"
         "Python: pandas.read_csv(fichero, sep=';', decimal=',', dtype={'cod_ine': str})\n\n"
         "Licencia: los datos elaborados por ciudadesendatos se publican con CC BY 4.0 "
         "(https://creativecommons.org/licenses/by/4.0/deed.es). Puedes usarlos, también con fines comerciales, citando la fuente.\n"
         f"Cómo citar: {cita(gw)}\n\nFuentes:\n{fs}\n\n"
         "Celda vacía = dato no disponible. El alquiler no se publica si la muestra tiene menos de 30 inmuebles.\n"
         "Los indicadores combinados (alquiler sobre la renta, parados por cada 100 habitantes, rentabilidad bruta) son estimaciones "
         "propias y aproximadas. ciudadesendatos no está vinculada al INE, a los Ministerios de Vivienda y de Transportes ni al SEPE.\n")
    return t.replace("\n", "\r\n")


def _escribir_bytes(ruta, texto, bom=False):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(("﻿" if bom else "").encode("utf-8") + texto.encode("utf-8"))


def _kb(ruta):
    b = ruta.stat().st_size
    return f"{b / 1024 / 1024:.1f} MB".replace(".", ",") if b >= 1024 * 1024 else f"{max(1, round(b / 1024))} KB"


# ------------------------------------------------------------------ página
def _diccionario(gw, cols):
    esc = gw.esc
    filas = "".join(f'<tr><td><code>{esc(k)}</code></td><td>{esc(d_)}</td><td>{esc(f)}</td></tr>' for k, d_, f, _ in cols)
    return (f'<div class="wrap"><table class="dicc"><thead><tr><th>Columna</th><th>Qué es</th><th>Fuente</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div>')


CSS_PAGINA = """<style>
.descargas{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin:12px 0}
.descargas a{display:block;border:1px solid var(--line,#d8dee8);border-radius:10px;padding:12px 14px;text-decoration:none}
.descargas a strong{display:block}.descargas a span{display:block;font-size:.9em;color:var(--muted,#5b6575)}
table.dicc td:first-child,table.dicc th:first-child,table.dicc td:nth-child(2),table.dicc th:nth-child(2),table.dicc td:nth-child(3),table.dicc th:nth-child(3){text-align:left}
table.dicc td{vertical-align:top}table.dicc code{white-space:nowrap}
pre.codigo.cita{white-space:pre-wrap;word-break:break-word}
pre.codigo{overflow-x:auto;background:var(--soft,#f3f5f8);padding:10px 12px;border-radius:8px;font-size:.9em}
</style>"""


def pagina(gw, todas, n, tam):
    root = "../"
    esc = gw.esc
    cc, cd, ce = COL_CIUDADES(gw), COL_DISTRITOS(gw), COL_EVOLUCION(gw)
    A = gw.ANIO
    a0 = min(s["anio"] for c in todas for s in c.get("serie_alquiler", []))
    tarj = [
        (F_CIUDADES, "Ciudades (CSV)", f"{n['c']} ciudades, una fila cada una: alquiler, renta, población, paro y valor tasado."),
        (F_DISTRITOS, "Distritos (CSV)", f"{n['d']} distritos: alquiler y renta de {A}."),
        (F_EVOLUCION, "Evolución año a año (CSV)", f"{n['e']} filas, una por ciudad y año ({a0}-{A})."),
        (F_JSON, "Todo junto (JSON)", "Ciudades con sus distritos y su evolución, más fuentes, licencias y fechas."),
    ]
    descargas = "".join(f'<a href="{f}" download><strong>{esc(t)}</strong><span>{esc(d_)}</span><span>{tam[f]}</span></a>' for f, t, d_ in tarj)
    ej = next(c for c in todas if c["slug"] == "madrid") if any(c["slug"] == "madrid" for c in todas) else todas[0]
    lead = (f"Todos los datos de ciudadesendatos en ficheros abiertos: alquiler, renta, población, paro registrado y valor tasado de las "
            f"{n['c']} ciudades españolas de más de {gw.MIN_POB} habitantes y de sus {n['d']} distritos, con la evolución desde {a0}. "
            "Gratis, sin registro y con licencia CC BY 4.0: solo tienes que citar la fuente.")
    sec_desc = (f'<section id="ficheros"><h2>Ficheros</h2>{CSS_PAGINA}<div class="descargas">{descargas}</div>'
                f'<p class="sub">Datos de {A} (alquiler y renta), {esc(fuentes(gw)[2]["datos_de"])} (paro) y {esc(fuentes(gw)[3]["datos_de"])} (valor tasado). '
                f'Ficheros generados el {gw.fecha_es(gw.FECHA_GEN) if gw.FECHA_GEN else ""}. Las direcciones no cambian al actualizar los datos. '
                f'Licencia y cita también en <a href="{F_LEEME}">{F_LEEME}</a>.</p></section>')
    sec_uso = ('<section id="como-usar"><h2>Cómo abrirlos</h2><ul class="notes">'
               "<li><strong>Excel o LibreOffice:</strong> doble clic. Los CSV usan punto y coma como separador y coma decimal, como Excel en español.</li>"
               "<li><strong>Google Sheets:</strong> Archivo › Importar › Subir, y en «Tipo de separador» elige «Punto y coma».</li>"
               "<li><strong>Python (pandas):</strong></li></ul>"
               f'<pre class="codigo">import pandas as pd\nurl = "{esc(_url(gw, SLUG + "/" + F_CIUDADES))}"\n'
               'df = pd.read_csv(url, sep=";", decimal=",", dtype={"cod_ine": str})</pre>'
               '<ul class="notes"><li><strong>R:</strong> <code>read.csv2(url, colClasses = c(cod_ine = "character"))</code></li>'
               "<li>Celda vacía = dato no disponible. Los códigos INE empiezan a veces por 0: léelos como texto.</li></ul></section>")
    sec_cita = ('<section id="licencia"><h2>Licencia y cómo citar</h2>'
                f'<p>Los datos elaborados por ciudadesendatos se publican con licencia <a href="{gw.LICENCIA_URL}" rel="license">{gw.LICENCIA}</a>: '
                "puedes copiarlos, transformarlos y usarlos, también con fines comerciales, siempre que cites la fuente. "
                "En un artículo, un trabajo o un informe, basta con:</p>"
                f'<pre class="codigo cita">{esc(cita(gw))}</pre>'
                "<p>Si los publicas en la web, enlaza a esta página. Los datos de origen mantienen la licencia de sus fuentes; "
                "estas son sus citas y fechas:</p><ul class=\"notes\">"
                + "".join(f'<li><strong>{esc(f["tema"])}:</strong> {esc(f["fuente"])}. «{esc(f["cita"])}». Datos de {esc(str(f["datos_de"]))}; '
                          f'actualizado el {esc(f["actualizado"])}. Licencia: {esc(f["licencia"])}.</li>' for f in fuentes(gw))
                + "</ul><p class=\"sub\">ciudadesendatos no está vinculada al INE, a los Ministerios de Vivienda y de Transportes ni al SEPE. "
                "Esto no es asesoramiento legal.</p></section>")
    met = ('<section id="metodologia"><h2>Qué tienes que saber de estos datos</h2><ul class="notes">'
           "<li><strong>Alquiler:</strong> mediana de los alquileres de vivienda habitual declarados en el IRPF (SERPAVI), solo pisos. "
           "Son contratos vigentes, no anuncios: por eso son más bajos que los precios de los portales inmobiliarios.</li>"
           "<li><strong>Fiabilidad:</strong> si la muestra tiene menos de 30 inmuebles, el alquiler va vacío; de 30 a 99, la columna "
           "<code>fiabilidad_alquiler</code> dice <code>pocos_datos</code>. Es la misma regla que en toda la web.</li>"
           "<li><strong>Estimaciones propias:</strong> el alquiler sobre la renta compara la mediana de los inquilinos con la media de todos los hogares; "
           "la rentabilidad bruta compara el alquiler por m² con el valor tasado medio. Son aproximaciones.</li>"
           "<li><strong>Paro registrado:</strong> parados inscritos en las oficinas de empleo. No es la tasa de paro de la EPA, que no existe por municipio.</li>"
           "<li><strong>Distritos:</strong> son los distritos censales del INE. Solo llevan nombre cuando el ayuntamiento lo publica con licencia abierta "
           "y coincide con el del INE; en la ficha de cada ciudad se nombran también por sus barrios o calles.</li>"
           "</ul>" + gw.aviso_turistico() + "</section>")
    dicc = (f'<section id="columnas"><h2>Qué hay en cada columna</h2><h3>{esc(F_CIUDADES)}</h3>{_diccionario(gw, cc)}'
            f'<h3>{esc(F_DISTRITOS)}</h3>{_diccionario(gw, cd)}<h3>{esc(F_EVOLUCION)}</h3>{_diccionario(gw, ce)}'
            f'<p class="sub">{esc(F_JSON)} tiene las mismas columnas, con los distritos y la evolución dentro de cada ciudad, '
            'y un bloque <code>metadatos</code> con las fuentes, las licencias y la descripción de cada columna.</p></section>')
    rel = (f'<section><h2>Relacionado</h2><ul class="lnk"><li><a href="{root}{ej["slug"]}/">Ficha de {esc(gw.nombre_comun(ej))}, con sus distritos</a></li>'
           f'<li><a href="{root}comparar-ciudades/">Comparador de ciudades</a></li><li><a href="{root}mapa/">Mapa de precios de España</a></li>'
           f'<li><a href="{root}#rankings">Rankings</a></li></ul></section>')
    cuerpo = (gw.cabecera(root, [("#ficheros", "Ficheros"), ("#como-usar", "Cómo abrirlos"), ("#licencia", "Licencia"), ("#columnas", "Columnas")]) +
              f'<div class="hero"><div>{gw.migas_html(root, [("Inicio", "")], TITULO)}<h1>{esc(H1)}</h1>'
              f'<p class="lead">{esc(lead)}</p></div></div><main>{sec_desc}{sec_uso}{sec_cita}{met}{dicc}{rel}{gw.pie(root)}</main>')
    titulo_a = "Descargar datos de alquiler y renta por municipio (CSV y JSON)"
    desc = (f"Descarga gratis en CSV y JSON el alquiler, la renta, la población, el paro y el precio de {n['c']} ciudades "
            f"y {n['d']} distritos de España. Licencia CC BY 4.0.")
    ld = gw.dataset(f"Alquiler, renta y población de las ciudades de España ({A})", desc, f"{SLUG}/", "España",
                    ["Alquiler mensual mediano", "Alquiler por m²", "Renta neta media del hogar", "Población",
                     "Paro registrado", "Valor tasado de la vivienda"], periodo=f"{a0}/{A}")
    ld["distribution"] = [{"@type": "DataDownload", "encodingFormat": fmt, "contentUrl": gw.url_abs(f"{SLUG}/{f}")}
                          for f, fmt in ((F_CIUDADES, "text/csv"), (F_DISTRITOS, "text/csv"), (F_EVOLUCION, "text/csv"), (F_JSON, "application/json"))]
    ld["isAccessibleForFree"] = True
    return gw.head(titulo_a, desc, root, f"{SLUG}/", [ld, gw.migas([("Inicio", ""), (TITULO, f"{SLUG}/")])]) + cuerpo + gw.fin(root)


def generar(gw, todas):
    """Escribe los ficheros y la página en web/descargar-datos/ y devuelve la URL de la página para el sitemap."""
    _TODAS[:] = todas
    carpeta = gw.WEB / SLUG
    (cc, t_c), (cd, t_d), (ce, t_e) = tablas(gw, todas)
    _escribir_bytes(carpeta / F_CIUDADES, csv_texto([k for k, *_ in cc], t_c), bom=True)
    _escribir_bytes(carpeta / F_DISTRITOS, csv_texto([k for k, *_ in cd], t_d), bom=True)
    _escribir_bytes(carpeta / F_EVOLUCION, csv_texto([k for k, *_ in ce], t_e), bom=True)
    _escribir_bytes(carpeta / F_JSON, json.dumps(json_datos(gw, todas), ensure_ascii=False, separators=(",", ":")))
    _escribir_bytes(carpeta / F_LEEME, leeme(gw, len(t_c), len(t_d), len(t_e)), bom=True)
    tam = {f: _kb(carpeta / f) for f in (F_CIUDADES, F_DISTRITOS, F_EVOLUCION, F_JSON)}
    gw.escribir(carpeta / "index.html", pagina(gw, todas, {"c": len(t_c), "d": len(t_d), "e": len(t_e)}, tam))
    return [f"{SLUG}/"]
