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
<p>Y si la ciudad tiene distritos, mira el tuyo: dentro de una misma ciudad la diferencia entre zonas puede ser mayor que entre ciudades. En <a href="{root}barcelona/">Barcelona</a>, por ejemplo, el alquiler mediano de la ciudad es de {gw.n(bcn['alquiler_mes'])} €, pero va de {gw.n(bmin['alquiler_mes'])} € en {esc(bmin['nombre'])} a {gw.n(bmax['alquiler_mes'])} € en {esc(bmax['nombre'])}.</p>

<h2>En resumen</h2>
<p>El alquiler de los anuncios te dice cuánto piden hoy por los pisos libres. El del SERPAVI te dice cuánto paga de verdad la gente que vive de alquiler. Para la mitad de las {len(todas)} ciudades de esta web, ese alquiler mediano no llega a {gw.n(med)} € al mes. Las dos cifras son útiles, siempre que no se comparen como si midieran lo mismo.</p>
<p class="sub">Datos: SERPAVI (origen de los datos: Ministerio de Vivienda y Agenda Urbana), alquileres de {a}. Cómo calculamos cada cifra: <a href="{root}metodologia/">metodología</a>.</p>"""


ARTICULOS = [
    {"slug": "alquiler-real-frente-a-anuncios",
     "h1": "¿Por qué el alquiler «real» es más bajo que el de los anuncios?",
     "titulo": "Por qué el alquiler real es más bajo que el de los anuncios",
     "desc": "El alquiler de los contratos declarados (SERPAVI) suele ser más bajo que el de los portales. Explicamos por qué y qué cifra usar en cada caso.",
     "lead": "Contratos en vigor frente a pisos que se anuncian hoy: por qué no coinciden y para qué sirve cada cifra.",
     "fecha": "2026-12-11",
     "cuerpo": _alquiler_real,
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
