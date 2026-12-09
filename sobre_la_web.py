"""Páginas «Quiénes somos», «Metodología» y «Contacto» de ciudadesendatos (B-56 y B-04, revisión de AdSense).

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
import paro
import precio_vivienda

ACTUALIZADO = "09/12/2026"   # cámbialo cada vez que cambie el texto de estas páginas
PUBLICADA_DESDE = "noviembre de 2026"

# Texto opcional sobre la persona que hace la web (vacío = no se muestra nombre).
QUIEN = ""

PAGINAS = {   # carpeta -> texto del enlace
    "quienes-somos": "Quiénes somos",
    "metodologia": "Metodología",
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


def _metodologia(gw, root, todas):
    n = len(todas)
    a = gw.ANIO
    con_distritos = sum(1 for c in todas if c.get("distritos"))
    return f"""
<section id="resumen"><h2>En pocas palabras</h2>
<p>Todas las cifras de ciudadesendatos salen de estadísticas oficiales y abiertas. No hacemos encuestas ni copiamos precios de portales inmobiliarios. Lo que sí hacemos es juntar fuentes que normalmente están separadas (alquiler, renta, paro, precio de compra y población), ponerlas en la misma página y calcular algunos indicadores propios para compararlas. Esta página explica qué mide cada cifra, cómo calculamos lo que es nuestro y qué límites tiene. Si algo no está claro, <a href="{root}contacto/">escríbenos</a>.</p></section>

<section id="ciudades"><h2>Qué ciudades aparecen</h2>
<p>Hay una ficha para cada municipio de más de 50.000 habitantes que tenga un dato de alquiler fiable: hoy son {n}. Los municipios más pequeños no tienen ficha propia porque en muchos de ellos hay muy pocos alquileres declarados para dar una cifra fiable, aunque sí aparecen en el <a href="{root}mapa/">mapa de precios</a> cuando tienen dato. De esas {n} ciudades, {con_distritos} tienen además el desglose por distritos.</p></section>

<section id="alquiler"><h2>Precio del alquiler</h2>
<p><strong>Qué es:</strong> la mediana de los alquileres de vivienda habitual que los propietarios declararon en el IRPF de {a}. La publica el Ministerio de Vivienda y Agenda Urbana en el Sistema Estatal de Referencia del Precio del Alquiler de Vivienda (SERPAVI). Usamos solo pisos (vivienda colectiva), no casas unifamiliares, y el SERPAVI ya excluye los alquileres entre familiares.</p>
<p><strong>Por qué es más baja que en los portales:</strong> son contratos reales, también los firmados hace años, y no precios de anuncios de pisos que se ofrecen hoy. Un portal refleja lo que pide quien anuncia un piso ahora; el SERPAVI, lo que paga de verdad quien ya vive de alquiler. Las dos cifras son útiles, pero responden a preguntas distintas.</p>
<p><strong>Mediana:</strong> es el alquiler que deja la mitad de los pisos por debajo y la otra mitad por encima. La usamos en lugar de la media porque unos pocos pisos muy caros no la mueven. También damos el rango en el que está la mitad central de los pisos (del percentil 25 al 75) y el precio por metro cuadrado, que permite comparar ciudades con pisos de distinto tamaño.</p>
<p><strong>Cambio de un año a otro:</strong> lo calculamos con el precio por metro cuadrado, porque el alquiler mensual también cambia si un año se declaran pisos más grandes o más pequeños. La serie empieza en 2011.</p></section>

<section id="fiabilidad"><h2>Cuándo no mostramos una cifra</h2>
<p>Una mediana calculada con pocos pisos puede cambiar mucho por unos pocos contratos. Por eso seguimos siempre la misma regla, según el número de pisos alquilados declarados:</p>
<ul>
<li><strong>100 o más:</strong> se muestra el alquiler.</li>
<li><strong>De 30 a 99:</strong> se muestra con un aviso de que hay pocos datos.</li>
<li><strong>Menos de 30:</strong> no se muestra; la tabla pone una raya. Preferimos no dar un número antes que dar uno poco fiable.</li>
</ul>
<p>Si un dato no existe en la fuente oficial, la web dice que no está disponible. Nunca se estima ni se rellena.</p></section>

<section id="renta"><h2>Renta de los hogares</h2>
<p>Es la renta neta media por hogar del Atlas de Distribución de Renta de los Hogares del INE, que se calcula con datos tributarios (Agencia Tributaria y haciendas forales). «Neta» quiere decir después de impuestos y cotizaciones. La serie de renta empieza en 2015. El mismo Atlas nos da la población, la edad media, el tamaño medio del hogar y el porcentaje de hogares de una persona.</p></section>

<section id="peso"><h2>Peso del alquiler sobre la renta (estimación propia)</h2>
<p>Es el indicador con el que ordenamos las ciudades por lo que cuesta vivir de alquiler en ellas:</p>
<p class="formula"><strong>Peso del alquiler = alquiler mediano mensual × 12 ÷ renta neta media del hogar</strong></p>
<p>Por ejemplo, un alquiler mediano de 600 € al mes son 7.200 € al año; si la renta media de los hogares de la ciudad es de 40.000 €, el peso es del 18 %.</p>
<p><strong>Límites:</strong> es una aproximación. Compara la mediana de lo que pagan los inquilinos con la media de todos los hogares, también los que tienen la casa en propiedad, que suelen tener más ingresos. Por eso no es el porcentaje que paga un inquilino concreto, sino una forma de comparar ciudades entre sí. En zonas turísticas (costa e islas) puede quedarse corto, porque la renta es la de quien ya vive allí y no la de quien llega de fuera a buscar piso.</p>
<p>El <a href="{root}rankings/sueldo-para-vivir-de-alquiler/">sueldo necesario para alquilar</a> y la <a href="{root}donde-vivir-con-mi-sueldo/">calculadora de dónde vivir con tu sueldo</a> usan la regla habitual de no dedicar más del 30 % de los ingresos al alquiler. Es una referencia orientativa, no un requisito legal ni bancario.</p></section>

<section id="distritos"><h2>Distritos y barrios</h2>
<p>Los distritos de la web son los <strong>distritos censales</strong> del INE, los mismos para los que hay datos oficiales de alquiler y de renta. No siempre coinciden con los distritos que usa cada ayuntamiento, y el INE solo los identifica con un número. Para que se sepa qué zona es cada uno:</p>
<ul>
<li><strong>Nombre oficial:</strong> solo lo ponemos si el ayuntamiento publica un fichero con licencia abierta y comprobamos que sus secciones censales coinciden una a una con las del INE (por ejemplo, Barcelona y Bilbao).</li>
<li><strong>Barrios:</strong> cuando el ayuntamiento publica sus barrios, o si no los hay en OpenStreetMap, indicamos qué barrios forman cada distrito, cruzando sus calles con el callejero del INE. La ficha dice de dónde sale cada lista.</li>
<li><strong>Calles principales:</strong> si no hay barrios, describimos el distrito por sus núcleos de población o por las calles que pasan por más secciones censales, según el callejero del censo electoral del INE.</li>
</ul>
<p>El mapa de distritos de las fichas es <strong>esquemático</strong>: cada casilla es un distrito en su posición aproximada, no su forma real. El <a href="{root}mapa/">mapa de España</a> sí usa los límites oficiales de las secciones censales del INE.</p></section>

<section id="paro"><h2>Paro registrado</h2>
<p>Son las personas inscritas como paradas en las oficinas públicas de empleo el último día del mes, según el Servicio Público de Empleo Estatal (SEPE). Comparamos siempre el mismo mes de cada año (octubre) para que no influya la temporada.</p>
<p>No es la tasa de paro de la Encuesta de Población Activa, que el INE no publica por municipios. Para comparar ciudades calculamos los <strong>parados por cada 100 habitantes de 18 a 64 años</strong> (paro registrado ÷ población de esa edad según el INE × 100). Es una estimación propia y no una tasa oficial. Datos descargados el {paro.DESCARGA}.</p></section>

<section id="compra"><h2>Precio de compra y rentabilidad del alquiler</h2>
<p>El precio de compra es el <strong>valor tasado medio por metro cuadrado</strong> de la vivienda libre que publica el Ministerio de Transportes y Movilidad Sostenible cada trimestre, para municipios de más de 25.000 habitantes. Sale de las tasaciones que se hacen sobre todo para conceder hipotecas: no es el precio final de venta ni el de los anuncios. Última actualización de la fuente: {precio_vivienda.PUBLICADO}.</p>
<p>Con él calculamos dos estimaciones propias, siempre con datos del mismo año ({a}) para no mezclar periodos:</p>
<ul>
<li><strong>Rentabilidad bruta del alquiler</strong> = alquiler mediano por m² × 12 ÷ valor tasado medio por m² del año. No descuenta gastos, impuestos ni meses sin inquilino.</li>
<li><strong>Veces la renta</strong> = valor tasado medio × superficie mediana de los pisos alquilados ÷ renta neta media del hogar. Indica cuántos años de ingresos de un hogar medio cuesta un piso tipo.</li>
</ul></section>

<section id="textos"><h2>Cómo se escriben los textos de las fichas</h2>
<p>Los párrafos de cada ficha («Qué dicen los datos», la evolución de precios, el paro…) se escriben con reglas fijas a partir de las cifras de la propia ficha: comparan la ciudad con la mediana de las {n} ciudades, con su provincia y con años anteriores. No contienen opiniones ni datos que no estén en la página. Así, cuando llegan datos nuevos, todos los textos se rehacen a la vez y ninguno se queda desfasado.</p></section>

<section id="control"><h2>Cómo comprobamos que no hay errores</h2>
<ul>
<li>Cada vez que se rehace la web, unas comprobaciones automáticas verifican que las cifras de Madrid, Valencia y Valladolid coinciden exactamente con las calculadas a mano a partir de la fuente oficial.</li>
<li>También comprueban que ninguna página muestra un hueco en lugar de un dato, que todos los enlaces internos funcionan y que cada página cita su fuente y su fecha.</li>
<li>Los datos que extraemos de ficheros oficiales se cotejan con el fichero original, y los desgloses (por sexo, edad o sector) tienen que sumar el total.</li>
<li>Si encuentras un error, <a href="{root}contacto/">avísanos</a>: lo comprobamos con la fuente y lo corregimos.</li>
</ul></section>

<section id="actualizacion"><h2>Cada cuánto se actualiza</h2>
<p>Cada mes revisamos si las fuentes han publicado datos nuevos. Como referencia, el alquiler del SERPAVI y la renta del INE se publican una vez al año (con datos de dos años antes, porque salen de las declaraciones de la renta), el valor tasado cada trimestre, el paro registrado cada mes y el callejero del INE dos veces al año. Cada página indica la fecha de sus datos.</p></section>

<section id="descargar"><h2>Usa los datos</h2>
<p>Todos los datos elaborados se pueden <a href="{root}descargar-datos/">descargar en CSV y JSON</a> con licencia CC BY 4.0. Las fuentes originales, sus licencias y sus enlaces están en <a href="{root}quienes-somos/#datos">Quiénes somos</a> y al pie de cada página.</p></section>"""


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
    "metodologia": (_metodologia, "WebPage", "Metodología: cómo calculamos los datos de cada ciudad",
                    "Qué mide cada cifra (alquiler del SERPAVI, renta del INE, paro del SEPE, valor tasado), cómo calculamos el peso del alquiler sobre la renta y sus límites.",
                    "Qué mide cada cifra, cómo calculamos los indicadores propios y cuándo preferimos no dar un dato."),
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
