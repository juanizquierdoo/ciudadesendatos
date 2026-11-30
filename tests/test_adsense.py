"""Comprobaciones de AdSense (30/11/2026).

- Todas las páginas llevan en el <head> la etiqueta meta google-adsense-account.
- web/ads.txt existe con la línea de la cuenta.
- El script de anuncios (adsbygoogle.js) solo aparece si paginas_legales.ANUNCIOS = True
  (antes hay que reescribir privacidad y cookies y poner el aviso de consentimiento).

Uso: python tests/test_adsense.py
"""
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import generar_web as gw  # noqa: E402
import paginas_legales  # noqa: E402

WEB = BASE / "web"
fallos = 0


def ok(cond, texto):
    global fallos
    print(("OK    " if cond else "FALLA ") + texto)
    if not cond:
        fallos += 1


paginas = sorted(WEB.rglob("*.html"))
meta = f'<meta name="google-adsense-account" content="{gw.ADSENSE_CLIENTE}">'
sin_meta = []
con_script = []
for p in paginas:
    html = p.read_text(encoding="utf-8")
    cabeza = html.split("</head>", 1)[0]
    if meta not in cabeza:
        sin_meta.append(str(p.relative_to(WEB)))
    if "adsbygoogle.js" in html:
        con_script.append(str(p.relative_to(WEB)))
ok(paginas and not sin_meta, f"Etiqueta meta de AdSense en el <head> de las {len(paginas)} páginas" + (f" (faltan: {sin_meta[:5]})" if sin_meta else ""))
if paginas_legales.ANUNCIOS:
    ok(len(con_script) == len(paginas), "Script de anuncios en todas las páginas (ANUNCIOS = True)")
else:
    ok(not con_script, "Sin script de anuncios mientras ANUNCIOS = False" + (f" (aparece en: {con_script[:5]})" if con_script else ""))
ads = WEB / "ads.txt"
ok(ads.exists() and ads.read_text(encoding="utf-8").strip() == gw.ADSENSE_ADS_TXT, "web/ads.txt con la línea de la cuenta")
ok(bool(re.fullmatch(r"ca-pub-\d{16}", gw.ADSENSE_CLIENTE)) and gw.ADSENSE_CLIENTE[3:] in gw.ADSENSE_ADS_TXT,
   "El identificador de la meta y el de ads.txt coinciden")
sys.exit(1 if fallos else 0)
