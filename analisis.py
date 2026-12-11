"""Artículos de análisis escritos a mano con los datos de la web (B-58, tras el rechazo de AdSense).

Cada artículo es una página /analisis/<slug>/ con texto redactado (no de plantilla). Las cifras
se leen de ciudades_nivel1.json para que nunca contradigan las fichas, pero el texto que las
rodea está escrito para el año de datos indicado en ANIO_REDACCION: si cambia config.ANIO,
el test tests/test_analisis.py avisa para que se relean los artículos antes de publicar.

generar_web.py llama a generar() (devuelve las URL para el sitemap), tarjeta() (portada)
y enlace_pie(); menu_lateral.py llama a menu().

Un artículo solo se publica con "publicado": True, después de que Juan lo revise.
Para ver los borradores: variable de entorno ANALISIS_BORRADORES=1 (no usar al publicar).
"""
import html
import os
import statistics

CARPETA = "analisis"
TITULO = "Análisis"
ANIO_REDACCION = 2024      # año de los datos con el que se escribieron los textos
AUTOR = "Equipo de ciudadesendatos"


def esc(s):
    return html.escape(str(s), quote=True)


def _ciudad(todas, slug):
    return next(c for c in todas if c["slug"] == slug)


def _a(root, c, gw, texto=None):
    return f'<a href="{root}{c["slug"]}/">{esc(texto or gw.nombre_comun(c))}</a>'


# ------------------------------------------------------------------ artículo 1
def _alquiler_real(gw, root, todas):
    mad, bcn, vll = (_ciudad(todas, s) for s in ("madrid", "barcelona", "valladolid"))
    med = statistics.median(c["alquiler_mes"] for c in todas)
    pisos = sum(c["inmuebles"] for c in todas)
    a = gw.ANIO
    s19 = {x["anio"]: x["alquiler_mes"] for x in mad["serie_alquiler"]}
    dist = [x for x in bcn["distritos"] if x.get("alquiler_mes") and (x.get("inmuebles") or 0) >= 100]
    bmin, bmax = min(dist, key=lambda x: x["alquiler_mes"]), max(dist, key=lambda x: x["alquiler_mes"])
    piso70_p25, piso70_p75 = 70 * mad["eur_m2_p25"], 70 * mad["eur_m2_p75"]
    return f"""
<p>Si buscas piso en Madrid y abres nuestra <a href="{root}madrid/">ficha de la ciudad</a>, verás que el alquiler mediano es de {gw.n(mad['alquiler_mes'])} € al mes. Si después abres un portal inmobiliario, es fácil que casi todos los precios que veas estén por encima. No es un error de ninguno de los dos: son dos números que responden a preguntas distintas. Este artículo explica de dónde sale el nuestro, por qué suele ser más bajo y para qué sirve cada uno.</p>

<h2>De dónde sale nuestra cifra</h2>
<p>Los alquileres de ciudadesendatos vienen del <strong>Sistema Estatal de Referencia del Precio del Alquiler de Vivienda (SERPAVI)</strong>, del Ministerio de Vivienda y Agenda Urbana. Se construye con los alquileres que los propietarios declaran en la declaración de la renta: cada piso alquilado como vivienda habitual aparece ahí con lo que su inquilino pagó durante el año. Las {len(todas)} ciudades de esta web suman {gw.n(pisos)} pisos alquilados declarados en {a}; solo en Madrid son {gw.n(mad['inmuebles'])}.</p>
<p>Con todos esos contratos se calcula la <strong>mediana</strong>: el alquiler que deja la mitad de los pisos por debajo y la otra mitad por encima. No es lo que cuesta el piso más barato ni el más habitual en los anuncios, sino el centro de lo que paga de verdad la gente que ya vive de alquiler.</p>

<h2>Por qué sale más baja que en los anuncios</h2>
<p><strong>1. Mide contratos en vigor, no pisos que se ofrecen hoy.</strong> Es la diferencia más importante. Un inquilino que firmó hace cinco años sigue pagando su renta de entonces, actualizada una vez al año según lo que diga su contrato, y no el precio al que se anunciaría hoy su piso. En un mercado que sube, los contratos antiguos tiran de la mediana hacia abajo. En Madrid, el alquiler mediano pasó de {gw.n(s19[2019])} € en 2019 a {gw.n(mad['alquiler_mes'])} € en {a}; los anuncios recogen sobre todo el final de esa subida, porque solo muestran los pisos que cambian de inquilino.</p>
<p><strong>2. Un anuncio es un precio de salida.</strong> El precio publicado es lo que pide el propietario, no necesariamente lo que acaba firmando. Además, los pisos que se alquilan rápido desaparecen pronto de los portales, mientras que los que se quedan más tiempo anunciados (a menudo, los más caros para lo que ofrecen) se ven más. Lo que ves en un momento dado no es una muestra equilibrada de lo que se alquila.</p>
<p><strong>3. La mediana no se deja arrastrar por los pisos más caros.</strong> Unos pocos áticos de lujo suben mucho una media, pero apenas mueven una mediana. Por eso preferimos la mediana, aunque eso también la aleja de las cifras «medias» que publican algunos portales.</p>
<p><strong>4. Los datos llegan con retraso.</strong> Como salen de la declaración de la renta, los alquileres de {a} se publicaron en 2026. Es el precio de hace dos años, y si el mercado sigue subiendo, el de hoy será algo mayor.</p>
<p><strong>5. Solo cuenta lo que se declara.</strong> Un alquiler que el propietario no declara no aparece en el SERPAVI. No sabemos si esos contratos son más caros o más baratos que los declarados, así que no podemos decir hacia dónde inclinan la cifra; solo que no están.</p>

<h2>Entonces, ¿qué cifra uso?</h2>
<p>Depende de la pregunta que te hagas:</p>
<ul>
<li><strong>«¿Cuánto me va a costar alquilar un piso este mes?»</strong> Los anuncios son la referencia más directa, porque son los pisos que puedes alquilar hoy. Nuestra cifra te sirve para saber si lo que te piden está muy por encima de lo que se paga en la zona.</li>
<li><strong>«¿Es caro vivir de alquiler en esta ciudad comparada con otra?»</strong> Aquí el SERPAVI es mejor: mide todas las ciudades igual, con contratos reales ({gw.n(pisos)} solo en estas {len(todas)} ciudades), y permite compararlas entre sí y con la renta de sus hogares. Es lo que hacemos en el <a href="{root}comparar-ciudades/">comparador</a> y en los <a href="{root}rankings/peso-del-alquiler/">rankings</a>.</li>
<li><strong>«¿Cuánto ha subido el alquiler?»</strong> También el SERPAVI, porque es una serie larga (desde 2011) y homogénea. Los anuncios cambian según qué pisos se publican cada mes.</li>
<li><strong>«¿Qué renta máxima se puede pedir en una zona tensionada?»</strong> El SERPAVI es la base del <strong>índice de referencia del precio del alquiler</strong> que el Ministerio aprobó en marzo de 2024, al amparo de la Ley por el Derecho a la Vivienda. En las zonas que su comunidad autónoma declara tensionadas limita la renta de algunos contratos; fuera de ellas tiene solo carácter informativo. Ese índice se consulta piso a piso en la web del Ministerio, con la referencia catastral, y tiene en cuenta cosas que nuestras medianas no recogen, como la planta, el ascensor o la antigüedad del edificio.</li>
</ul>

<h2>Cómo leer bien una ficha</h2>
<p>Además de la mediana, cada ficha da el precio por metro cuadrado y la horquilla en la que está la mitad central de los pisos. En Madrid, una cuarta parte de los pisos se alquila por menos de {gw.d(mad['eur_m2_p25'], 2)} € por m² al mes y otra cuarta parte por más de {gw.d(mad['eur_m2_p75'], 2)} €. Para un piso de 70 m², eso es una horquilla aproximada de {gw.n(round(piso70_p25, -1))} a {gw.n(round(piso70_p75, -1))} € al mes. Multiplicar el precio por metro cuadrado por los metros del piso que buscas da una idea más fina que la mediana, porque el tamaño de los pisos cambia mucho de una ciudad a otra: el piso alquilado mediano tiene {gw.n(mad['superficie_m2'])} m² en Madrid y {gw.n(vll['superficie_m2'])} m² en <a href="{root}valladolid/">Valladolid</a>.</p>
<p>Y si la ciudad tiene distritos, mira el tuyo: dentro de una misma ciudad la diferencia entre zonas puede ser mayor que entre dos ciudades distintas. En <a href="{root}barcelona/">Barcelona</a>, por ejemplo, el alquiler mediano de la ciudad es de {gw.n(bcn['alquiler_mes'])} €, pero va de {gw.n(bmin['alquiler_mes'])} € en {esc(bmin['nombre'])} a {gw.n(bmax['alquiler_mes'])} € en {esc(bmax['nombre'])}.</p>

<h2>En resumen</h2>
<p>El alquiler de los anuncios te dice cuánto piden hoy por los pisos libres. El del SERPAVI te dice cuánto paga de verdad la gente que vive de alquiler. Para la mitad de las {len(todas)} ciudades de esta web, ese alquiler mediano no llega a {gw.n(med)} € al mes. Las dos cifras son útiles, siempre que no se comparen como si midieran lo mismo.</p>
<p class="sub">Datos: SERPAVI (origen de los datos: Ministerio de Vivienda y Agenda Urbana), alquileres de {a}. Cómo calculamos cada cifra: <a href="{root}metodologia/">metodología</a>.</p>"""


# ------------------------------------------------------------------ artículo 2
DESDE_RENTA = 2015   # primer año con renta del ADRH


def _series_alq_renta(todas, desde, hasta):
    """Ciudades con alquiler fiable (100+ pisos) en `desde` y con renta en los dos años."""
    filas = []
    for c in todas:
        a = {x["anio"]: x for x in c["serie_alquiler"] if x.get("eur_m2")}
        r = {x["anio"]: x["renta_hogar"] for x in c["serie_renta"] if x.get("renta_hogar")}
        if desde in a and hasta in a and desde in r and hasta in r and (a[desde]["inmuebles"] or 0) >= 100:
            filas.append({"c": c, "a": a, "r": r,
                          "g_m2": a[hasta]["eur_m2"] / a[desde]["eur_m2"] - 1,
                          "g_mes": a[hasta]["alquiler_mes"] / a[desde]["alquiler_mes"] - 1,
                          "g_renta": r[hasta] / r[desde] - 1,
                          "sup0": a[desde]["alquiler_mes"] / a[desde]["eur_m2"],
                          "sup1": a[hasta]["alquiler_mes"] / a[hasta]["eur_m2"],
                          "peso0": a[desde]["alquiler_mes"] * 12 / r[desde],
                          "peso1": a[hasta]["alquiler_mes"] * 12 / r[hasta]})
    return filas


def _alquiler_vs_renta(gw, root, todas):
    a0, a1 = DESDE_RENTA, gw.ANIO
    f = _series_alq_renta(todas, a0, a1)
    nf = len(f)
    med = statistics.median
    pct = lambda x: gw.n(round(100 * x))
    mas = [x for x in f if x["g_m2"] > x["g_renta"]]
    m_m2, m_renta = med(x["g_m2"] for x in f), med(x["g_renta"] for x in f)
    fuera = sorted(gw.nombre_comun(c) for c in todas if c["slug"] not in {x["c"]["slug"] for x in f})
    # año a año (índice respecto a a0, mediana de las mismas ciudades)
    filas_anio = []
    for y in range(a0, a1 + 1):
        ia = med(x["a"][y]["eur_m2"] / x["a"][a0]["eur_m2"] for x in f if y in x["a"])
        ir = med(x["r"][y] / x["r"][a0] for x in f if y in x["r"])
        filas_anio.append((y, ia - 1, ir - 1))
    tabla_anio = "".join(f"<tr><td>{y}</td><td>{gw.pc_signo(100 * ia)}</td><td>{gw.pc_signo(100 * ir)}</td></tr>" for y, ia, ir in filas_anio)
    y19 = dict((y, (ia, ir)) for y, ia, ir in filas_anio)
    hasta19_a, hasta19_r = y19[2019]
    desde19_a = (1 + m_m2) / (1 + hasta19_a) - 1
    desde19_r = (1 + m_renta) / (1 + hasta19_r) - 1
    orden = sorted(f, key=lambda x: x["g_m2"] - x["g_renta"], reverse=True)
    top = orden[:10]
    fila = lambda x: (f'<tr><td>{_a(root, x["c"], gw)}</td><td>{esc(x["c"]["provincia"])}</td>'
                      f'<td>{gw.pc_signo(100 * x["g_m2"])}</td><td>{gw.pc_signo(100 * x["g_renta"])}</td>'
                      f'<td>{gw.n(round(100 * (x["g_m2"] - x["g_renta"])))} puntos</td></tr>')
    cab = "<tr><th>Ciudad</th><th>Provincia</th><th>Alquiler (€/m²)</th><th>Renta del hogar</th><th>Diferencia</th></tr>"
    levante = {"Valencia/Valéncia", "Alicante", "Castellón/Castelló", "Málaga"}
    n_lev = sum(1 for x in orden[:15] if x["c"]["provincia"] in levante)
    abajo = [x for x in f if x["g_renta"] > x["g_m2"]]
    ultimos = list(reversed(orden[-5:]))
    mes_mas = [x for x in f if x["g_mes"] > x["g_renta"]]
    sup0, sup1 = med(x["sup0"] for x in f), med(x["sup1"] for x in f)
    baja_sup = sum(1 for x in f if x["sup1"] < x["sup0"])
    p0, p1 = med(x["peso0"] for x in f), med(x["peso1"] for x in f)
    grandes = sorted((x for x in f if x["c"]["poblacion"] >= 500_000), key=lambda x: -x["c"]["poblacion"])
    t_grandes = "".join(f'<tr><td>{_a(root, x["c"], gw)}</td><td>{gw.pc_signo(100 * x["g_m2"])}</td><td>{gw.pc_signo(100 * x["g_renta"])}</td>'
                        f'<td>{gw.d(100 * x["peso0"])} % → {gw.d(100 * x["peso1"])} %</td></tr>' for x in grandes)
    return f"""
<p>Es una de las quejas más repetidas: el alquiler sube mucho más deprisa que lo que gana la gente. Con los datos oficiales podemos comprobarlo ciudad a ciudad. Hemos comparado cuánto ha subido el alquiler de los pisos y cuánto la renta de los hogares entre {a0} y {a1} en {nf} ciudades españolas de más de 50.000 habitantes. La respuesta corta es que sí, en {len(mas)} de ellas. La respuesta larga tiene bastantes matices, y algunos sorprenden.</p>

<h2>Qué hemos comparado</h2>
<p>Para el alquiler usamos el precio mediano por metro cuadrado de los pisos alquilados como vivienda habitual que declaran los propietarios en el IRPF (SERPAVI, Ministerio de Vivienda). Usamos el precio por metro cuadrado y no el alquiler mensual porque así no influye que un año se alquilen pisos más grandes o más pequeños; más abajo veremos por qué eso importa. Para los ingresos usamos la renta neta media por hogar del INE. Empezamos en {a0} porque es el primer año con datos de renta por municipio, y terminamos en {a1}, el último publicado.</p>
<p>Quedan fuera {len(fuera)} ciudades: {gw.y_lista(fuera)}. En el País Vasco y Navarra la declaración de la renta la gestionan sus haciendas forales y el SERPAVI no tiene sus datos de {a0}.</p>

<h2>En conjunto, casi un empate</h2>
<p>En la ciudad mediana, el alquiler por metro cuadrado ha subido un {pct(m_m2)} % desde {a0} y la renta de los hogares un {pct(m_renta)} %. Es menos diferencia de la que cabría esperar. Pero el camino no ha sido el mismo:</p>
<ul>
<li><strong>Hasta 2018, la renta subió algo más que el alquiler.</strong></li>
<li><strong>En 2019 el alquiler dio un salto</strong> y se puso por delante, y en 2020 la renta se frenó por la pandemia mientras el alquiler seguía subiendo. En 2020 la distancia llegó a unos seis puntos.</li>
<li><strong>Desde 2022 la renta sube más deprisa que el alquiler</strong> y ha recortado parte de esa distancia. Contando desde 2019, los dos han subido casi lo mismo: el alquiler un {pct(desde19_a)} % y la renta un {pct(desde19_r)} %.</li>
</ul>
<table><thead><tr><th>Año</th><th>Alquiler (€/m²) desde {a0}</th><th>Renta del hogar desde {a0}</th></tr></thead><tbody>{tabla_anio}</tbody></table>
<p class="sub">Mediana de las {nf} ciudades: subida acumulada respecto a {a0}.</p>

<h2>Donde el alquiler se ha despegado</h2>
<p>La media esconde ciudades donde la diferencia es enorme. En las diez de la tabla, el alquiler ha subido entre {gw.n(round(100 * (top[-1]["g_m2"] - top[-1]["g_renta"])))} y {gw.n(round(100 * (top[0]["g_m2"] - top[0]["g_renta"])))} puntos más que la renta:</p>
<table><thead>{cab}</thead><tbody>{"".join(fila(x) for x in top)}</tbody></table>
<p>Llama la atención la geografía: {n_lev} de las 15 ciudades con más diferencia están en las provincias de Valencia, Alicante, Castellón o Málaga. En <a href="{root}valencia/">València</a>, una de las ciudades más grandes del país, el alquiler por metro cuadrado ha subido un {pct(next(x for x in f if x["c"]["slug"] == "valencia")["g_m2"])} % en nueve años. Con los datos que tenemos no podemos atribuirlo a una sola causa, pero sí ver que es un fenómeno concentrado en el Mediterráneo y no general en todo el país.</p>

<h2>Y donde ha pasado lo contrario</h2>
<p>En {len(abajo)} ciudades la renta de los hogares ha subido más que el alquiler. Las cinco con más diferencia a favor de la renta son {gw.y_lista([_a(root, x["c"], gw) for x in ultimos])}. Arona y San Bartolomé de Tirajana son municipios muy turísticos, y ahí hay que leer los datos con cuidado: la renta es la de quienes ya viven en el municipio y el SERPAVI solo recoge alquileres de vivienda habitual, no los de temporada ni los turísticos. Que la renta suba más no quiere decir que sea fácil encontrar piso allí.</p>

<h2>El matiz: los pisos alquilados son cada vez más pequeños</h2>
<p>Si en lugar del precio por metro cuadrado miramos el <strong>alquiler mensual</strong>, lo que de verdad paga cada inquilino, la cuenta cambia: el alquiler mensual ha subido más que la renta solo en {len(mes_mas)} de las {nf} ciudades, no en {len(mas)}. La razón es que la superficie de los pisos alquilados ha bajado en {baja_sup} de ellas (en la ciudad mediana, de {gw.n(sup0)} a {gw.n(sup1)} m²). El precio de cada metro ha subido más que los ingresos, pero se alquilan pisos algo más pequeños y la factura mensual sube menos.</p>
<p>Por eso, el peso del alquiler sobre la renta del hogar en la ciudad mediana apenas se ha movido: del {gw.d(100 * p0)} % en {a0} al {gw.d(100 * p1)} % en {a1}. En las ciudades más grandes ha pasado esto:</p>
<table><thead><tr><th>Ciudad</th><th>Alquiler (€/m²)</th><th>Renta del hogar</th><th>Peso del alquiler, {a0} → {a1}</th></tr></thead><tbody>{t_grandes}</tbody></table>
<p>Los datos no dicen por qué los pisos alquilados son más pequeños. Puede ser que la gente se adapte al precio alquilando menos metros, que haya más pisos pequeños en el mercado o las dos cosas. Lo que sí muestran es que, si se mide por metro cuadrado, vivir de alquiler es hoy más caro en relación con los ingresos que en {a0} en la mayoría de las ciudades.</p>

<h2>Lo que hay que tener en cuenta</h2>
<ul>
<li>La renta es la media de <strong>todos</strong> los hogares, no solo de los inquilinos, que suelen ganar menos. Para un inquilino concreto, el peso del alquiler puede ser bastante mayor.</li>
<li>El alquiler es el de los contratos en vigor, no el de los anuncios: los pisos que se alquilan hoy son más caros que la mediana. Lo explicamos en <a href="{root}analisis/alquiler-real-frente-a-anuncios/">por qué el alquiler «real» es más bajo que el de los anuncios</a>.</li>
<li>Las dos cifras son nominales, sin descontar la inflación. Como se comparan entre sí, la inflación no cambia la conclusión.</li>
</ul>
<p>Puedes ver la serie completa de cada ciudad en su ficha, en la sección de evolución, y las que más han subido en los últimos años en el ranking <a href="{root}rankings/donde-mas-sube-el-alquiler/">ciudades donde más ha subido el alquiler</a>.</p>
<p class="sub">Datos: SERPAVI (origen de los datos: Ministerio de Vivienda y Agenda Urbana) y Atlas de Distribución de Renta de los Hogares (elaboración propia con datos extraídos del sitio web del INE: www.ine.es), {a0}-{a1}. Solo ciudades con al menos 100 pisos alquilados declarados en {a0}. Cómo calculamos cada cifra: <a href="{root}metodologia/">metodología</a>.</p>"""


# ------------------------------------------------------------------ artículo 3
MIN_PISOS_DISTRITO = 100
MIN_DISTRITOS = 5


def _barrios(todas):
    """Ciudades con 5+ distritos con alquiler fiable (100+ pisos) y renta."""
    out = []
    for c in todas:
        ds = [x for x in c.get("distritos") or [] if x.get("alquiler_mes") and (x.get("inmuebles") or 0) >= MIN_PISOS_DISTRITO
              and x.get("renta_hogar") and x.get("alquiler_pct_renta")]
        if len(ds) >= MIN_DISTRITOS:
            caro = max(ds, key=lambda x: x["alquiler_mes"])
            barato = min(ds, key=lambda x: x["alquiler_mes"])
            rico = max(ds, key=lambda x: x["renta_hogar"])
            pobre = min(ds, key=lambda x: x["renta_hogar"])
            por_renta = sorted(ds, key=lambda x: x["renta_hogar"])
            t = len(ds) // 3
            out.append({"c": c, "ds": ds, "caro": caro, "barato": barato, "rico": rico, "pobre": pobre,
                        "v_alq": caro["alquiler_mes"] / barato["alquiler_mes"],
                        "v_renta": rico["renta_hogar"] / pobre["renta_hogar"],
                        "peso_pobres": statistics.median(x["alquiler_pct_renta"] for x in por_renta[:t]),
                        "peso_ricos": statistics.median(x["alquiler_pct_renta"] for x in por_renta[-t:]),
                        "peso_max": max(ds, key=lambda x: x["alquiler_pct_renta"])})
    return out


def _corto(x):
    if " · " in x["nombre"] and x.get("barrios"):
        return x["barrios"][0]
    return x["nombre"]


def _diferencia_barrios(gw, root, todas):
    a = gw.ANIO
    b = _barrios(todas)
    nb = len(b)
    med = statistics.median
    v = lambda x: gw.d(x, 2).rstrip("0").rstrip(",")
    orden = sorted(b, key=lambda x: -x["v_alq"])
    mad = next(x for x in b if x["c"]["slug"] == "madrid")
    bcn = next(x for x in b if x["c"]["slug"] == "barcelona")
    fila = lambda x: (f'<tr><td>{_a(root, x["c"], gw)}</td><td>{esc(_corto(x["caro"]))}: {gw.n(x["caro"]["alquiler_mes"])} €</td>'
                      f'<td>{esc(_corto(x["barato"]))}: {gw.n(x["barato"]["alquiler_mes"])} €</td><td>{v(x["v_alq"])} veces</td></tr>')
    homog = sorted(b, key=lambda x: x["v_alq"])[:5]
    pobres_mas = sum(1 for x in b if x["peso_pobres"] > x["peso_ricos"])
    max_es_pobre = sum(1 for x in b if x["peso_max"] is x["pobre"])
    caro_es_rico = sum(1 for x in b if x["caro"] is x["rico"])
    t_peso = "".join(f'<tr><td>{_a(root, x["c"], gw)}</td><td>{gw.d(min(d["alquiler_pct_renta"] for d in x["ds"]))} %</td>'
                     f'<td>{gw.d(max(d["alquiler_pct_renta"] for d in x["ds"]))} %</td><td>{esc(_corto(x["peso_max"]))}</td></tr>'
                     for x in orden[:6])
    return f"""
<p>En <a href="{root}madrid/">Madrid</a>, la mitad de los pisos alquilados en {esc(_corto(mad["caro"]))} cuesta más de {gw.n(mad["caro"]["alquiler_mes"])} € al mes. En {esc(_corto(mad["barato"]))} la cifra equivalente es de {gw.n(mad["barato"]["alquiler_mes"])} €. Son {gw.n(mad["caro"]["alquiler_mes"] - mad["barato"]["alquiler_mes"])} € de diferencia cada mes dentro de la misma ciudad, más de lo que separa el alquiler mediano de muchas ciudades entre sí. Hemos medido esa diferencia en todas las ciudades donde los datos lo permiten, y también algo que se comenta menos: en qué barrios pesa más el alquiler sobre lo que ganan sus vecinos.</p>

<h2>Qué hemos comparado</h2>
<p>Usamos los <strong>distritos censales</strong> del INE, que son las zonas para las que hay datos oficiales tanto de alquiler (SERPAVI) como de renta de los hogares (INE), y los datos de {a}. Para que la comparación sea fiable, solo cuentan los distritos con al menos {MIN_PISOS_DISTRITO} pisos alquilados declarados, y solo las ciudades que tienen al menos {MIN_DISTRITOS} distritos así. Son {nb} ciudades. Los distritos censales no siempre coinciden con los barrios que conoce la gente; en cada ficha indicamos qué barrios o calles forman cada uno.</p>

<h2>Las ciudades donde más cambia el alquiler de un barrio a otro</h2>
<table><thead><tr><th>Ciudad</th><th>Distrito más caro</th><th>Distrito más barato</th><th>El más caro cuesta</th></tr></thead><tbody>{"".join(fila(x) for x in orden[:10])}</tbody></table>
<p class="sub">Alquiler mediano mensual de un piso, {a}. Distritos con al menos {MIN_PISOS_DISTRITO} pisos alquilados declarados.</p>
<p>Las cuatro primeras son también las cuatro ciudades más pobladas de España, lo que tiene lógica: tienen centros muy cotizados y periferias muy extensas. En la ciudad mediana de las {nb}, en cambio, el distrito más caro cuesta {v(med(x["v_alq"] for x in b))} veces el más barato, una diferencia bastante más moderada. Y en algunas ciudades el barrio casi no cambia el precio: en {gw.y_lista([_a(root, x["c"], gw) for x in homog])} la diferencia entre el distrito más caro y el más barato no llega al {gw.n(round(100 * (homog[-1]["v_alq"] - 1)) + 1)} %.</p>

<h2>La renta cambia más que el alquiler</h2>
<p>Lo más interesante aparece al poner al lado la renta de los hogares. Entre el distrito más rico y el más pobre de cada ciudad, la renta media cambia mucho más que el alquiler: en la ciudad mediana, el distrito más rico gana {v(med(x["v_renta"] for x in b))} veces lo que el más pobre, mientras que el más caro cuesta {v(med(x["v_alq"] for x in b))} veces lo que el más barato. En Madrid, la renta del distrito más rico multiplica por {v(mad["v_renta"])} la del más pobre; en <a href="{root}barcelona/">Barcelona</a>, por {v(bcn["v_renta"])}.</p>
<p>La consecuencia es que <strong>el alquiler pesa más en los barrios con menos renta</strong>. Si dividimos los distritos de cada ciudad en tres grupos según su renta, el peso del alquiler sobre la renta del hogar es mayor en el grupo de menos renta {"en todas las " + str(nb) + " ciudades, sin excepción" if pobres_mas == nb else f"en {pobres_mas} de las {nb} ciudades"}: en la ciudad mediana, un {gw.d(med(x["peso_pobres"] for x in b))} % frente a un {gw.d(med(x["peso_ricos"] for x in b))} % en el grupo de más renta. En {max_es_pobre} de las {nb} ciudades, el distrito donde más pesa el alquiler es justamente el de menos renta.</p>
<table><thead><tr><th>Ciudad</th><th>Peso del alquiler, distrito con menos</th><th>Distrito con más</th><th>Dónde pesa más</th></tr></thead><tbody>{t_peso}</tbody></table>
<p class="sub">Peso del alquiler = alquiler mediano × 12 ÷ renta neta media del hogar del distrito ({a}). Es una estimación propia y aproximada: compara lo que pagan los inquilinos con la renta de todos los hogares del distrito.</p>
<p>Dicho de otra forma: mudarse a un barrio más barato ahorra dinero, pero menos de lo que la diferencia de renta entre barrios haría pensar. Los barrios con alquileres más bajos suelen ser también los de hogares con menos ingresos, y allí el alquiler se lleva una parte mayor del presupuesto.</p>

<h2>No siempre el barrio más rico es el más caro</h2>
<p>Solo en {caro_es_rico} de las {nb} ciudades el distrito con el alquiler más alto es también el de más renta. En el resto, el más caro suele ser un distrito céntrico o con mucha demanda (por ejemplo, junto a la costa), aunque sus vecinos no sean los que más ganan. En <a href="{root}malaga/">Málaga</a>, por ejemplo, el distrito más caro para alquilar es el de {esc(_corto(next(x for x in b if x["c"]["slug"] == "malaga")["caro"]))}, que no es el de más renta.</p>

<h2>Cómo usar estos datos si buscas piso</h2>
<ul>
<li>Mira la tabla de distritos de la ficha de tu ciudad: tiene el alquiler mediano, el precio por metro cuadrado y la renta de cada distrito, y los barrios que lo forman.</li>
<li>Si te planteas vivir algo más lejos, las páginas de <a href="{root}alquiler-barato/madrid/">dónde alquilar más barato</a> juntan los distritos de la capital de provincia con las ciudades de alrededor.</li>
<li>En el <a href="{root}mapa/">mapa de precios</a> puedes ver los distritos de toda España con sus límites reales.</li>
<li>Recuerda que son contratos en vigor, no anuncios: los pisos que se ofrecen hoy suelen ser más caros. Lo explicamos en <a href="{root}analisis/alquiler-real-frente-a-anuncios/">por qué el alquiler «real» es más bajo que el de los anuncios</a>.</li>
</ul>
<p class="sub">Datos: SERPAVI (origen de los datos: Ministerio de Vivienda y Agenda Urbana) y Atlas de Distribución de Renta de los Hogares (elaboración propia con datos extraídos del sitio web del INE: www.ine.es), {a}. Cómo calculamos cada cifra: <a href="{root}metodologia/">metodología</a>.</p>"""


# ------------------------------------------------------------------ artículo 4
def _comprar_o_alquilar(gw, root, todas):
    a = gw.ANIO
    med = statistics.median
    r = [c for c in todas if c.get("compra") and c["compra"].get("rentabilidad")]
    nr = len(r)
    orden = sorted(r, key=lambda c: -c["compra"]["rentabilidad"])
    por_valor = sorted(r, key=lambda c: c["compra"]["valor_m2_anio"])
    t = nr // 3
    mad = next(c for c in r if c["slug"] == "madrid")
    cm = mad["compra"]
    grandes = sorted((c for c in r if c["poblacion"] >= 500_000), key=lambda c: -c["poblacion"])
    med_r = med(c["compra"]["rentabilidad"] for c in r)
    sube = [c for c in r if c["compra"]["valor_m2"] > c["compra"]["valor_m2_anio"]]
    cambio = med(c["compra"]["valor_m2"] / c["compra"]["valor_m2_anio"] - 1 for c in r)
    anios = [c["compra"]["anios_renta"] for c in r if c["compra"].get("anios_renta")]
    min_a = min((c for c in r if c["compra"].get("anios_renta")), key=lambda c: c["compra"]["anios_renta"])
    max_a = max((c for c in r if c["compra"].get("anios_renta")), key=lambda c: c["compra"]["anios_renta"])
    fila = lambda c: (f'<tr><td>{_a(root, c, gw)}</td><td>{gw.d(c["compra"]["rentabilidad"])} %</td>'
                      f'<td>{gw.n(c["compra"]["valor_m2_anio"])} €</td><td>{gw.d(c["eur_m2"], 2)} €</td></tr>')
    cab = f"<tr><th>Ciudad</th><th>Rentabilidad bruta</th><th>Valor tasado {a} (€/m²)</th><th>Alquiler {a} (€/m² al mes)</th></tr>"
    return f"""
<p>«¿Me compensa comprar o sigo de alquiler?» y «¿cuánto rinde un piso alquilado en mi ciudad?» son dos caras de la misma cuenta: la relación entre lo que cuesta un piso y lo que se paga por alquilarlo. Con datos oficiales de {nr} ciudades hemos calculado esa relación, la <strong>rentabilidad bruta del alquiler</strong>, y lo que dice sobre dónde sale más a cuenta comprar o alquilar.</p>
<p class="aviso">Este artículo explica datos estadísticos. No es asesoramiento financiero ni de inversión: cada piso y cada situación personal son distintos.</p>

<h2>Cómo se calcula</h2>
<p>La rentabilidad bruta es lo que da un piso alquilado en un año, dividido entre lo que vale:</p>
<p class="formula"><strong>Rentabilidad bruta = alquiler por m² al mes × 12 ÷ precio por m²</strong></p>
<p>Para el alquiler usamos la mediana de los contratos declarados en el IRPF de {a} (SERPAVI, Ministerio de Vivienda). Para el precio usamos el <strong>valor tasado</strong> medio de la vivienda libre en {a}, que publica el Ministerio de Transportes con las tasaciones hechas sobre todo para conceder hipotecas. Usamos el mismo año en las dos cifras para no mezclar periodos.</p>
<p>Un ejemplo: en <a href="{root}madrid/">Madrid</a>, el alquiler mediano fue de {gw.d(mad["eur_m2"], 2)} € por m² al mes y el valor tasado medio de {gw.n(cm["valor_m2_anio"])} € por m². Al año, {gw.d(mad["eur_m2"], 2)} × 12 = {gw.d(mad["eur_m2"] * 12, 2)} €, que es un {gw.d(cm["rentabilidad"])} % de {gw.n(cm["valor_m2_anio"])} €.</p>

<h2>Dónde rinde más y dónde menos</h2>
<p>En la ciudad mediana, la rentabilidad bruta fue del {gw.d(med(c["compra"]["rentabilidad"] for c in r))} %. Estas son las ciudades donde más rinde:</p>
<table><thead>{cab}</thead><tbody>{"".join(fila(c) for c in orden[:8])}</tbody></table>
<p>Y estas, donde menos:</p>
<table><thead>{cab}</thead><tbody>{"".join(fila(c) for c in reversed(orden[-6:]))}</tbody></table>
<p>El patrón es claro: <strong>donde la vivienda es más barata, la rentabilidad es mayor</strong>. Si ordenamos las ciudades por su valor tasado, el tercio con la vivienda más barata tiene una rentabilidad mediana del {gw.d(med(c["compra"]["rentabilidad"] for c in por_valor[:t]))} %, y el tercio con la vivienda más cara, del {gw.d(med(c["compra"]["rentabilidad"] for c in por_valor[-t:]))} %. Los alquileres cambian menos de una ciudad a otra que los precios de compra. En las ciudades con la vivienda más cara, como varios municipios turísticos de Baleares y la Costa del Sol, el precio de compra recoge también la demanda de segunda residencia y de inversión, que no se traslada igual al alquiler de vivienda habitual.</p>
<p>Entre las ciudades de más de medio millón de habitantes, {gw.y_lista([_a(root, c, gw) for c in grandes if c["compra"]["rentabilidad"] < med_r])} están por debajo de la mediana{(", y " + gw.y_lista([_a(root, c, gw) for c in grandes if c["compra"]["rentabilidad"] >= med_r]) + ", algo por encima") if any(c["compra"]["rentabilidad"] >= med_r for c in grandes) else ""}:</p>
<ul>{"".join(f'<li>{_a(root, c, gw)}: {gw.d(c["compra"]["rentabilidad"])} %</li>' for c in grandes)}</ul>

<h2>Lo que la rentabilidad bruta no cuenta</h2>
<ul>
<li><strong>Gastos e impuestos.</strong> Al propietario hay que restarle el IBI, la comunidad, los seguros, las reparaciones y los impuestos sobre el alquiler. La rentabilidad neta es siempre más baja que la bruta, y cuánto depende de cada piso: no tenemos datos oficiales para calcularla.</li>
<li><strong>Meses sin inquilino e impagos.</strong> La cuenta supone que el piso está alquilado los doce meses.</li>
<li><strong>El valor tasado no es el precio de compra.</strong> Es la media de las tasaciones, no lo que se paga al final, y no incluye los gastos de la compraventa.</li>
<li><strong>El alquiler es el de los contratos en vigor.</strong> Un contrato nuevo suele ser más caro que la mediana (lo explicamos en <a href="{root}analisis/alquiler-real-frente-a-anuncios/">por qué el alquiler «real» es más bajo que el de los anuncios</a>), así que quien alquila hoy un piso recién comprado puede cobrar más.</li>
<li><strong>Los precios han seguido subiendo.</strong> El valor tasado del segundo trimestre de 2026 es mayor que la media de {a} en las {len(sube)} ciudades (un {gw.n(round(100 * cambio))} % más en la ciudad mediana). Todavía no hay datos oficiales de alquiler posteriores a {a}, así que no sabemos si la rentabilidad con los precios de hoy es mayor o menor.</li>
</ul>

<h2>¿Y para quien vive de alquiler?</h2>
<p>La misma cuenta, vista desde el inquilino, dice cuánto cuesta un piso en años de alquiler. Con una rentabilidad del 5 %, un piso cuesta lo mismo que unos 20 años de alquiler; con una del 4 %, unos 25. Cuanto más baja es la rentabilidad, más años de alquiler equivale comprar, y más difícil es que comprar salga a cuenta solo por el ahorro en alquiler.</p>
<p>Pero para la mayoría de los hogares el obstáculo no es la cuenta a largo plazo, sino reunir la entrada: los bancos no suelen financiar el precio completo, y a eso se suman los impuestos y gastos de la compra. Por eso, en cada ficha damos también las <strong>veces la renta</strong>: lo que cuesta un piso del tamaño típico alquilado en la ciudad, en años de renta neta de un hogar medio. En la ciudad mediana es de {gw.d(med(anios))} años; va de {gw.d(min_a["compra"]["anios_renta"])} años en {_a(root, min_a, gw)} a {gw.d(max_a["compra"]["anios_renta"])} en {_a(root, max_a, gw)}.</p>
<p>Puedes ver la rentabilidad, el valor tasado y su evolución desde 2015 en la sección de precio de compra de cada ficha, y comparar varias ciudades en el <a href="{root}comparar-ciudades/">comparador</a>.</p>
<p class="sub">Datos: valor tasado medio de vivienda libre (origen de los datos: Ministerio de Transportes y Movilidad Sostenible, Boletín Estadístico), SERPAVI (origen de los datos: Ministerio de Vivienda y Agenda Urbana) y Atlas de Distribución de Renta de los Hogares (elaboración propia con datos extraídos del sitio web del INE: www.ine.es). Rentabilidad y veces la renta: estimaciones propias con datos de {a}. Cómo calculamos cada cifra: <a href="{root}metodologia/">metodología</a>.</p>"""


ARTICULOS = [
    {"slug": "alquiler-real-frente-a-anuncios",
     "h1": "¿Por qué el alquiler «real» es más bajo que el de los anuncios?",
     "titulo": "Por qué el alquiler real es más bajo que el de los anuncios",
     "desc": "El alquiler de los contratos declarados (SERPAVI) suele ser más bajo que el de los portales. Explicamos por qué y qué cifra usar en cada caso.",
     "lead": "Contratos en vigor frente a pisos que se anuncian hoy: por qué no coinciden y para qué sirve cada cifra.",
     "fecha": "2026-12-11",
     "cuerpo": _alquiler_real,
     "publicado": False},
    {"slug": "alquiler-frente-a-renta",
     "h1": "¿Ha subido el alquiler más que los sueldos? En la mayoría de las ciudades, sí, pero con matices",
     "titulo": "Alquiler frente a renta: cuál ha subido más en cada ciudad",
     "desc": "Comparamos la subida del alquiler y de la renta de los hogares de 2015 a 2024 en 144 ciudades: dónde el alquiler se ha despegado y dónde no.",
     "lead": "Del alquiler de los contratos declarados y la renta de los hogares del INE, ciudad a ciudad.",
     "fecha": "2026-12-11",
     "cuerpo": _alquiler_vs_renta,
     "publicado": False},
    {"slug": "diferencia-de-alquiler-entre-barrios",
     "h1": "El barrio importa: cuánto cambia el alquiler dentro de cada ciudad",
     "titulo": "Cuánto cambia el alquiler entre barrios de una misma ciudad",
     "desc": "Comparamos el distrito más caro y el más barato de 79 ciudades, y en qué barrios pesa más el alquiler sobre la renta de sus vecinos.",
     "lead": "El distrito más caro y el más barato de cada ciudad, y dónde el alquiler se lleva más parte de la renta.",
     "fecha": "2026-12-11",
     "cuerpo": _diferencia_barrios,
     "publicado": False},
    {"slug": "comprar-o-alquilar-rentabilidad",
     "h1": "¿Comprar o alquilar? Dónde rinde más un piso alquilado",
     "titulo": "Comprar o alquilar: rentabilidad del alquiler por ciudad",
     "desc": "Rentabilidad bruta del alquiler en 151 ciudades con datos oficiales: dónde rinde más un piso, qué no incluye la cifra y qué significa para quien alquila.",
     "lead": "Lo que cuesta un piso frente a lo que se paga por alquilarlo, ciudad a ciudad.",
     "fecha": "2026-12-11",
     "cuerpo": _comprar_o_alquilar,
     "publicado": False},
]


# ------------------------------------------------------------------ comunes
def _borradores():
    return os.environ.get("ANALISIS_BORRADORES") == "1"


def visibles():
    return [x for x in ARTICULOS if x["publicado"] or _borradores()]


def tarjeta(root):
    if not visibles():
        return ""
    return (f'<a class="card" href="{root}{CARPETA}/"><strong>{TITULO}</strong>'
            f'<span>Artículos que explican qué dicen los datos: alquiler, renta, barrios y compra.</span></a>')


def enlace_pie(root):
    return f'<li><a href="{root}{CARPETA}/">{TITULO}</a></li>' if visibles() else ""


def menu():
    if not visibles():
        return []
    return [(f"{CARPETA}/", "Todos los artículos")] + [(f"{CARPETA}/{x['slug']}/", x["titulo"]) for x in visibles()]


def _fecha(iso):
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
             "octubre", "noviembre", "diciembre"]
    a, m, d = iso.split("-")
    return f"{int(d)} de {meses[int(m) - 1]} de {a}"


def generar(gw, todas):
    arts = visibles()
    if not arts:
        return []
    urls = []
    root = "../../"
    for x in arts:
        ruta = f"{CARPETA}/{x['slug']}/"
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": x["titulo"],
              "description": x["desc"], "inLanguage": "es", "datePublished": x["fecha"],
              "dateModified": x.get("modificado", x["fecha"]),
              "author": {"@type": "Organization", "name": gw.SITIO, **({"url": gw.url_abs("")} if gw.BASE_URL else {})},
              "publisher": {"@type": "Organization", "name": gw.SITIO,
                            **({"logo": {"@type": "ImageObject", "url": gw.url_abs("logo-512.png")}} if gw.BASE_URL else {})},
              **({"url": gw.url_abs(ruta), "mainEntityOfPage": gw.url_abs(ruta)} if gw.BASE_URL else {})}
        cuerpo = x["cuerpo"](gw, root, todas)
        texto = (gw.head(x["titulo"], x["desc"], root, ruta,
                         [ld, gw.migas([("Inicio", ""), (TITULO, f"{CARPETA}/"), (x["titulo"], ruta)])])
                 + gw.cabecera(root, [])
                 + f'<div class="hero"><div>{gw.migas_html(root, [("Inicio", ""), (TITULO, f"{CARPETA}/")], x["titulo"])}'
                 + f'<h1>{esc(x["h1"])}</h1><p class="lead">{esc(x["lead"])}</p>'
                 + f'<p class="sub">{esc(AUTOR)} · {_fecha(x["fecha"])}</p></div></div>'
                 + f'<main class="sobre articulo">{cuerpo}'
                 + _otros(root, x) + f'{gw.pie(root)}</main>' + gw.fin(root))
        gw.escribir(gw.WEB / CARPETA / x["slug"] / "index.html", texto)
        urls.append(ruta)
    # índice
    root = "../"
    ruta = f"{CARPETA}/"
    lista = "".join(f'<a class="card" href="{x["slug"]}/"><strong>{esc(x["titulo"])}</strong>'
                    f'<span>{esc(x["lead"])} ({_fecha(x["fecha"])})</span></a>' for x in sorted(arts, key=lambda x: x["fecha"], reverse=True))
    desc = "Artículos de ciudadesendatos que explican qué dicen los datos oficiales sobre el alquiler, la renta, los barrios y el precio de la vivienda en España."
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": TITULO, "description": desc, "inLanguage": "es",
          **({"url": gw.url_abs(ruta)} if gw.BASE_URL else {})}
    texto = (gw.head("Análisis del alquiler y la vivienda en las ciudades de España", desc, root, ruta,
                     [ld, gw.migas([("Inicio", ""), (TITULO, ruta)])])
             + gw.cabecera(root, [])
             + f'<div class="hero"><div>{gw.migas_html(root, [("Inicio", "")], TITULO)}<h1>{TITULO}</h1>'
             + '<p class="lead">Lo que dicen los datos oficiales, explicado con calma: qué miden, qué no y qué conclusiones se pueden sacar.</p></div></div>'
             + f'<main class="sobre"><div class="cards">{lista}</div>{gw.pie(root)}</main>' + gw.fin(root))
    gw.escribir(gw.WEB / CARPETA / "index.html", texto)
    urls.append(ruta)
    return urls


def _otros(root, actual):
    otros = [x for x in visibles() if x is not actual]
    if not otros:
        return ""
    return ('<section id="mas-analisis"><h2>Más análisis</h2><ul>'
            + "".join(f'<li><a href="{root}{CARPETA}/{x["slug"]}/">{esc(x["titulo"])}</a></li>' for x in otros)
            + "</ul></section>")
