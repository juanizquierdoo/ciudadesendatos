"""Menú lateral de navegación (botón de tres rayas arriba a la izquierda), petición de Juan del 28/11/2026.

Da acceso desde cualquier página a todas las secciones y herramientas de la web.

- SEO: el menú son enlaces <a href> normales que ya están en el HTML de cada página; no se cargan
  con JavaScript. El JavaScript solo abre y cierra el panel. Sin JavaScript los mismos enlaces
  siguen en la portada y en el pie.
- Accesibilidad: botón con aria-expanded y aria-controls, la tecla Esc cierra, el foco vuelve al
  botón, el Tabulador no se sale del panel mientras está abierto y la página actual se marca con
  aria-current="page".
- Uso desde generar_web.py: import menu_lateral; menu_lateral.preparar(gw, todas) en main() antes
  de escribir páginas; menu_lateral.boton() y menu_lateral.panel(root) en cabecera(); CSS y JS se
  añaden al final de las constantes CSS y JS.
- Para añadir un enlace: una línea en _grupos(). Si es un ranking nuevo, sale solo (se lee de
  gw.RANKINGS y rankings_temas.TEMAS); su nombre corto se pone en CORTOS.
"""
import html

import alquiler_barato
import analisis
import comparador_ciudades
import descarga_datos
import herramienta_sueldo
import mapa_precios
import rankings_temas
import sobre_la_web

# Nombres cortos para el menú (los títulos completos son largos para un panel estrecho).
# Si un ranking no está aquí, se usa su título completo.
CORTOS = {
    "alquiler-mediano": "Alquiler más caro y más barato",
    "alquiler-por-m2": "Alquiler por metro cuadrado",
    "peso-del-alquiler": "Peso del alquiler sobre la renta",
    "renta-del-hogar": "Renta por hogar",
    "donde-mas-sube-el-alquiler": "Dónde más sube el alquiler",
    "sueldo-para-vivir-de-alquiler": "Sueldo necesario para alquilar",
    "barrios-con-mas-renta": "Barrios con más renta",
    "barrios-con-el-alquiler-mas-caro": "Barrios con el alquiler más caro",
    "ciudades-mas-jovenes": "Ciudades más jóvenes",
    alquiler_barato.SLUG_CCAA: "Ciudad más barata de cada comunidad",
}

_GRUPOS = None   # [(título del grupo, [(ruta relativa a la raíz, texto)], plegado)], lo rellena preparar()


def _esc(s):
    return html.escape(str(s), quote=True)


def _grupos(gw, todas):
    rankings = [(s, t) for s, _, t, _ in gw.RANKINGS] + [(s, t) for s, t, _ in rankings_temas.TEMAS]
    if gw.COMUNIDADES:
        rankings.append((alquiler_barato.SLUG_CCAA, alquiler_barato.TITULO_CCAA))
    explora = [("", "Inicio"), ("#ciudades", "Todas las ciudades")]
    if gw.COMUNIDADES:
        explora.append(("comunidades/", "Comunidades autónomas"))
    return [
        ("Explora", explora, False),
        ("Herramientas", [
            (f"{mapa_precios.SLUG}/", "Mapa de precios de España"),
            (f"{comparador_ciudades.SLUG}/", "Comparar ciudades"),
            (f"{herramienta_sueldo.SLUG}/", herramienta_sueldo.TITULO),
            (f"{descarga_datos.SLUG}/", "Descargar datos (CSV y JSON)"),
        ], False),
        ("Rankings", [(f"rankings/{s}/", CORTOS.get(s, t)) for s, t in rankings], False),
        ("Dónde alquilar más barato", [(f"{alquiler_barato.CARPETA}/{cap['slug']}/", gw.nombre_comun(cap))
                                       for cap, _ in alquiler_barato.provincias(todas)], True),
        ("Análisis", analisis.menu(), False),
        ("Sobre la web", sobre_la_web.menu(), False),
    ]


def preparar(gw, todas):
    """Calcula los enlaces una sola vez (necesita las ciudades para saber qué páginas existen)."""
    global _GRUPOS
    _GRUPOS = [(t, enl, pleg) for t, enl, pleg in _grupos(gw, todas) if enl]


def boton():
    return ('<button type="button" class="menu-btn" aria-controls="menu" aria-expanded="false" aria-label="Abrir menú">'
            '<span aria-hidden="true"></span></button>')


def panel(root):
    """Panel lateral. Sin preparar() (por ejemplo, en una prueba aislada) no se pinta nada."""
    if not _GRUPOS:
        return ""
    partes = []
    for titulo, enlaces, plegado in _GRUPOS:
        lis = "".join(f'<li><a href="{root}{r}">{_esc(t)}</a></li>' for r, t in enlaces)
        if plegado:
            partes.append(f'<details class="menu-grupo"><summary>{_esc(titulo)}</summary><ul>{lis}</ul></details>')
        else:
            partes.append(f'<div class="menu-grupo"><p class="menu-tit">{_esc(titulo)}</p><ul>{lis}</ul></div>')
    return ('<div class="menu-fondo" data-menu-cerrar></div>'
            '<nav id="menu" class="menu" aria-label="Menú">'
            f'<div class="menu-cab"><a class="brand" href="{root}">ciudades<b>en</b>datos</a>'
            '<button type="button" class="menu-x" data-menu-cerrar aria-label="Cerrar menú">×</button></div>'
            + "".join(partes) + '</nav>')


CSS = r"""
.menu-btn{flex:none;width:40px;height:40px;margin-left:-8px;margin-right:-12px;padding:0;border:0;border-radius:6px;background:transparent;color:var(--nav-fg);cursor:pointer;display:grid;place-items:center}
.menu-btn span,.menu-btn span::before,.menu-btn span::after{display:block;width:22px;height:2px;border-radius:1px;background:currentColor;position:relative;content:""}
.menu-btn span::before{position:absolute;top:-7px}.menu-btn span::after{position:absolute;top:7px}
.menu-btn:hover{background:rgba(255,255,255,.1)}
.menu-btn:focus-visible{outline:3px solid var(--nav-hi);outline-offset:0}
@media (max-width:480px){.menu-btn{margin-left:-6px;margin-right:-6px}.top nav a[href$="comunidades/"]{display:none}}
/* en móvil «Comunidades» no cabe en la barra: sigue en el menú y en el pie */
.menu{position:fixed;top:0;bottom:0;left:0;z-index:50;width:min(340px,86vw);overflow-y:auto;overscroll-behavior:contain;background:var(--bg);color:var(--ink);box-shadow:2px 0 24px rgba(0,0,0,.25);padding:0 0 calc(24px + env(safe-area-inset-bottom,0px));visibility:hidden;transform:translateX(-102%);transition:transform .2s ease,visibility 0s linear .2s;font-size:16px;line-height:1.4}
.menu.abierto{visibility:visible;transform:none;transition:transform .2s ease}
@media (prefers-reduced-motion:reduce){.menu,.menu.abierto{transition:none}}
.menu-cab{position:sticky;top:0;display:flex;align-items:center;justify-content:space-between;gap:12px;height:56px;padding:env(safe-area-inset-top,0px) 12px 0 20px;box-sizing:content-box;background:var(--navy);color:var(--nav-fg)}
.menu-cab .brand{color:var(--nav-fg);margin:0}
.menu-x{width:40px;height:40px;border:0;border-radius:6px;background:transparent;color:var(--nav-fg);font:400 30px/1 system-ui,sans-serif;cursor:pointer}
.menu-x:hover{background:rgba(255,255,255,.1)}
.menu-x:focus-visible{outline:3px solid var(--nav-hi);outline-offset:0}
.menu-grupo{padding:14px 20px 4px;border-bottom:1px solid var(--line)}
.menu-tit,.menu-grupo summary{margin:0 0 4px;color:var(--muted);font-size:12.5px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.menu-grupo summary{cursor:pointer;padding:4px 0 10px;list-style-position:inside}
.menu-grupo summary:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.menu ul{list-style:none;margin:0 0 8px;padding:0}
.menu li a{display:block;padding:9px 10px;margin:0 -10px;border-radius:6px;color:var(--ink)}
.menu li a:hover{background:var(--tint);color:var(--acc)}
.menu li a[aria-current="page"]{background:var(--tint);color:var(--acc);font-weight:600;box-shadow:inset 3px 0 0 var(--acc)}
.menu-fondo{position:fixed;inset:0;z-index:45;background:rgba(12,34,64,.45);opacity:0;visibility:hidden;transition:opacity .2s,visibility 0s linear .2s}
.menu-fondo.abierto{opacity:1;visibility:visible;transition:opacity .2s}
html.menu-abierto,html.menu-abierto body{overflow:hidden}
"""

JS = r"""
// menú lateral (menu_lateral.py): abre y cierra el panel; los enlaces ya están en el HTML
(function(){
var b=document.querySelector(".menu-btn"),m=document.getElementById("menu");
if(!b||!m)return;
var f=document.querySelector(".menu-fondo"),h=document.documentElement;
var aqui=location.pathname.replace(/index\.html$/,"");
m.querySelectorAll("a[href]").forEach(function(a){
  var u=new URL(a.getAttribute("href"),location.href);
  if(!u.hash&&u.pathname.replace(/index\.html$/,"")===aqui){a.setAttribute("aria-current","page");var d=a.closest("details");if(d)d.open=true}
});
function abierto(){return b.getAttribute("aria-expanded")==="true"}
function poner(si,foco){
  b.setAttribute("aria-expanded",String(si));b.setAttribute("aria-label",si?"Cerrar menú":"Abrir menú");
  m.classList.toggle("abierto",si);if(f)f.classList.toggle("abierto",si);h.classList.toggle("menu-abierto",si);
  if(si){var a=m.querySelector('[aria-current="page"]')||m.querySelector("a[href]");setTimeout(function(){a.focus()},30)}
  else if(foco!==false)b.focus();
}
b.addEventListener("click",function(){poner(!abierto())});
document.querySelectorAll("[data-menu-cerrar]").forEach(function(x){x.addEventListener("click",function(){poner(false)})});
// los enlaces a la misma página (#ciudades en la portada) cierran el menú
m.addEventListener("click",function(e){var a=e.target.closest("a[href]");if(a)poner(false,false)});
document.addEventListener("keydown",function(e){
  if(!abierto())return;
  if(e.key==="Escape"){e.preventDefault();poner(false);return}
  if(e.key!=="Tab")return;
  var fs=Array.prototype.filter.call(m.querySelectorAll("a[href],button,summary"),function(x){var d=x.closest("details");return x.tagName==="SUMMARY"||!d||d.open});
  if(!fs.length)return;
  var p=fs[0],u=fs[fs.length-1];
  if(e.shiftKey&&document.activeElement===p){e.preventDefault();u.focus()}
  else if(!e.shiftKey&&document.activeElement===u){e.preventDefault();p.focus()}
});
// volver a una página con el menú abierto (botón Atrás): cerrado
addEventListener("pageshow",function(){if(abierto())poner(false,false)});
})();
"""
