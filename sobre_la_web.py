"""Páginas «Quiénes somos» y «Contacto» de ciudadesendatos (B-56, revisión de AdSense).

generar_web.py llama a generar(), enlaces_pie() y menu(); menu_lateral.py llama a menu().
Este módulo no toca nada más.

Reglas:
- Solo se afirma lo que es verdad hoy (fuentes, criterios, licencias). Si cambia algo
  (una fuente nueva, publicidad, analítica), revisa estos textos.
- Sin formulario: el contacto es solo por correo (la política de privacidad lo dice así).
- El correo sale de paginas_legales.TITULAR, para que haya un único sitio donde cambiarlo.
- Decisión de Juan (22/11/2026): su nombre se ve lo menos posible. Por eso «Quiénes somos»
  no lo repite y enlaza al aviso legal, donde está como titular. Para mostrarlo aquí,
  rellena QUIEN.
"""
import html

import paginas_legales

ACTUALIZADO = "03/12/2026"   # cámbialo cada vez que cambie el texto de estas páginas
PUBLICADA_DESDE = "noviembre de 2026"

# Texto opcional sobre la persona que hace la web (vacío = no se muestra nombre).
QUIEN = ""

PAGINAS = {   # carpeta -> texto del enlace
    "quienes-somos": "Quiénes somos",
    "contacto": "Contacto",
}


def esc(s):
    return html.escape(str(s), quote=True)


def _email():
    e = esc(paginas_legales.TITULAR["email"].strip())
    return f'<a href="mailto:{e}">{e}</a>'


def completo():
    return bool(paginas_legales.TITULAR.get("email", "").strip())


def enlaces(root):
    """<li> para el pie (van antes de los enlaces legales)."""
    if not completo():
        return ""
    return "".join(f'<li><a href="{root}{c}/">{esc(t)}</a></li>' for c, t in PAGINAS.items())


def menu():
    """Enlaces para el menú lateral: [(ruta, texto)]."""
    return [(f"{c}/", t) for c, t in PAGINAS.items()] if completo() else []


# ------------------------------------------------------------------ textos
def _quienes(gw, root, todas):
    n = len(todas)
    quien = (f"<p>{esc(QUIEN)}</p>" if QUIEN.strip() else
             "<p>Es un proyecto personal e independiente: no depende de ninguna empresa, inmobiliaria, "
             "partido ni administración. Los datos del titular están en el "
             f'<a href="{root}aviso-legal/">aviso legal</a>.</p>')
    return f"""
<section id="que-es"><h2>Qué es ciudadesendatos</h2>
<p>ciudadesendatos reúne en un solo sitio los datos oficiales que responden a preguntas prácticas sobre las ciudades de España: cuánto cuesta alquilar un piso, cuánto ganan los hogares, cuánto cuesta comprar, cuánta gente está en paro y cómo ha cambiado todo eso con los años. Hoy tiene una ficha para cada una de las {n} ciudades de más de 50.000 habitantes con datos de alquiler fiables, con el detalle por distritos donde existe, además de rankings, un mapa de precios, un comparador de ciudades y una calculadora de dónde vivir según el sueldo.</p>
<p>La web está en línea desde {PUBLICADA_DESDE}, es gratuita y no pide registro.</p></section>
<section id="quien"><h2>Quién está detrás</h2>
{quien}
<p>No estamos vinculados al INE, a los ministerios ni a los organismos cuyos datos usamos, y ninguno de ellos patrocina esta web.</p></section>
<section id="datos"><h2>De dónde salen los datos</h2>
<ul>
<li><strong>Alquiler:</strong> Sistema Estatal de Referencia del Precio del Alquiler de Vivienda (SERPAVI), del Ministerio de Vivienda y Agenda Urbana. Son los alquileres de vivienda habitual declarados en el IRPF, no precios de anuncios; por eso suelen ser más bajos que los de los portales inmobiliarios.</li>
<li><strong>Renta y población:</strong> Atlas de Distribución de Renta de los Hogares del Instituto Nacional de Estadística (INE).</li>
<li><strong>Paro registrado:</strong> Servicio Público de Empleo Estatal (SEPE).</li>
<li><strong>Precio de compra:</strong> valor tasado de la vivienda libre, del Ministerio de Transportes y Movilidad Sostenible.</li>
</ul>
<p>Cada página indica la fuente y la fecha de actualización de sus datos. Si quieres usarlos tú, están todos en <a href="{root}descargar-datos/">Descargar datos</a>.</p></section>
<section id="criterios"><h2>Cómo trabajamos</h2>
<ul>
<li><strong>Solo datos oficiales y abiertos.</strong> No copiamos datos de portales inmobiliarios ni de otras webs. Si no hay un dato oficial, la web dice «no disponible»; nunca se inventa ni se rellena.</li>
<li><strong>Avisamos cuando hay pocos datos.</strong> El alquiler de una zona solo se muestra si hay al menos 30 viviendas declaradas, y con un aviso si son menos de 100.</li>
<li><strong>Las estimaciones propias se dicen.</strong> Indicadores como el peso del alquiler sobre la renta los calculamos nosotros y se presentan como aproximaciones, explicando cómo se obtienen.</li>
<li><strong>Revisión periódica.</strong> Cada mes comprobamos si las fuentes han publicado datos nuevos, y la web se rehace entera con ellos de forma automática, para que no queden cifras mezcladas de años distintos.</li>
<li><strong>Corregimos los errores.</strong> Si ves un dato que no cuadra con la fuente oficial, <a href="{root}contacto/">escríbenos</a> y lo revisamos.</li>
</ul></section>
<section id="reutilizar"><h2>Puedes reutilizar los datos</h2>
<p>Los datos elaborados y los textos de ciudadesendatos se publican con licencia <a href="https://creativecommons.org/licenses/by/4.0/deed.es" rel="license">Creative Commons Atribución 4.0</a>: puedes usarlos en trabajos, artículos o proyectos, también comerciales, citando ciudadesendatos con un enlace a la página de origen. Los datos de origen mantienen la licencia de sus fuentes.</p>
<p>La información de esta web es orientativa y no constituye asesoramiento inmobiliario ni financiero. Más detalles en el <a href="{root}aviso-legal/">aviso legal</a>.</p></section>"""


def _contacto(gw, root, todas):
    return f"""
<section id="correo"><h2>Escríbenos</h2>
<p class="contacto-correo">{_email()}</p>
<p>Leemos todos los mensajes. Esta web no tiene formulario de contacto: así no recoge ningún dato tuyo salvo los que nos envíes en el propio correo.</p></section>
<section id="motivos"><h2>Para qué puedes escribirnos</h2>
<ul>
<li><strong>Un dato que parece erróneo.</strong> Indícanos la página (la dirección web), el dato y, si puedes, dónde has visto la cifra oficial. Lo comprobamos con la fuente y, si hay un error nuestro, lo corregimos.</li>
<li><strong>Un dato o una ciudad que echas de menos.</strong> Solo añadimos datos de fuentes oficiales con licencia abierta; si conoces una, dinos cuál.</li>
<li><strong>Un problema con la web.</strong> Dinos qué página falla, qué ocurre y con qué dispositivo y navegador.</li>
<li><strong>Prensa, estudios y trabajos académicos.</strong> No hace falta pedir permiso para usar los datos: basta con citar ciudadesendatos con un enlace (licencia CC BY 4.0). Los ficheros completos están en <a href="{root}descargar-datos/">Descargar datos</a>.</li>
</ul></section>
<section id="no"><h2>Lo que no podemos hacer</h2>
<ul>
<li>No anunciamos pisos ni ponemos en contacto con propietarios o inmobiliarias.</li>
<li>No damos asesoramiento inmobiliario, fiscal ni financiero personalizado.</li>
<li>No somos el INE, el SEPE ni ningún ministerio: para preguntas sobre cómo elaboran sus estadísticas, lo mejor es dirigirse a ellos.</li>
</ul></section>
<section id="privacidad"><h2>Qué hacemos con tu correo</h2>
<p>Usaremos tu dirección y tu mensaje solo para responderte, y no los cedemos a nadie. Lo explica con detalle la <a href="{root}privacidad/">política de privacidad</a>.</p></section>"""


CONTENIDO = {
    "quienes-somos": (_quienes, "AboutPage", "Quiénes somos: qué es ciudadesendatos y de dónde salen sus datos",
                      "Qué es ciudadesendatos, de dónde salen sus datos oficiales (Ministerio de Vivienda, INE, SEPE y Ministerio de Transportes) y cómo trabajamos.",
                      "Un portal independiente con datos oficiales sobre las ciudades de España, explicados y con su fuente."),
    "contacto": (_contacto, "ContactPage", "Contacto de ciudadesendatos",
                 "Cómo contactar con ciudadesendatos: avisar de un dato erróneo, proponer datos nuevos, problemas con la web o reutilizar los datos.",
                 "¿Has visto un dato que no cuadra, echas algo de menos o quieres usar nuestros datos? Escríbenos."),
}


def generar(gw, todas):
    """Escribe web/quienes-somos/ y web/contacto/; devuelve sus URL para el sitemap."""
    if not completo():
        return []
    root = "../"
    urls = []
    for carpeta, (cuerpo, tipo, titulo, desc, lead) in CONTENIDO.items():
        ruta = f"{carpeta}/"
        h1 = PAGINAS[carpeta]
        ld = {"@context": "https://schema.org", "@type": tipo, "name": h1, "description": desc, "inLanguage": "es",
              **({"url": gw.url_abs(ruta)} if gw.BASE_URL else {})}
        if tipo == "ContactPage":
            ld["mainEntity"] = {"@type": "Organization", "name": gw.SITIO,
                                "email": paginas_legales.TITULAR["email"].strip(),
                                **({"url": gw.url_abs("")} if gw.BASE_URL else {})}
        texto = (gw.head(titulo, desc, root, ruta, [ld, gw.migas([("Inicio", ""), (h1, ruta)])])
                 + gw.cabecera(root, [])
                 + f'<div class="hero"><div>{gw.migas_html(root, [("Inicio", "")], h1)}<h1>{esc(h1)}</h1>'
                 + f'<p class="lead">{esc(lead)}</p></div></div>'
                 + f'<main class="sobre">{cuerpo(gw, root, todas)}'
                 + f'<p class="actualizado">Última actualización: {ACTUALIZADO}.</p>{gw.pie(root)}</main>'
                 + gw.fin(root))
        gw.escribir(gw.WEB / carpeta / "index.html", texto)
        urls.append(ruta)
    return urls
