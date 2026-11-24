"""Catálogo de plantillas Excel RD: genera docs/ desde productos.json (una página por plantilla + portada + sitemap).
Para añadir una plantilla: agrega su entrada a productos.json (desde = fecha en que sale en Gumroad) y su portada en img/.
Uso: python build.py"""
import datetime, html, json, pathlib, shutil

SITIO = "https://bsser.github.io/plantillas-excel-rd"
GUM = "https://jontastic64.gumroad.com/l/"
RAIZ = pathlib.Path(__file__).parent
SALIDA = RAIZ / "docs"
e = html.escape

PLANTILLA = """<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<link rel="canonical" href="{url}">
<meta name="google-site-verification" content="4F6GvPItG1MgDsxIkhHlMnWlIL_Nr4-tKKIEYM5F8QM">
<meta property="og:title" content="{titulo}"><meta property="og:description" content="{descripcion}">{og}
<link rel="stylesheet" href="{base}estilo.css">{ld}
</head><body>
<header><a class="marca" href="{base}">Plantillas Excel RD</a><span>Plantillas Excel en RD$ para negocios y familias dominicanas</span></header>
<main>{cuerpo}</main>
<footer>Plantillas orientativas: no sustituyen a un contador, abogado o asesor financiero, y no son sistemas de facturación ni comprobantes fiscales. Pago y descarga segura por Gumroad.
Guías y calculadoras gratis: <a href="https://bsser.github.io/calculadoras-rd/">Calculadoras RD</a> · <a href="https://bsser.github.io/terreno-seguro-rd/">Terreno Seguro RD</a> · <a href="https://bsser.github.io/tramites-rd-exterior/">Trámites RD Exterior</a></footer>
</body></html>"""

GUIAS = [("Terreno Seguro RD: cómo comprar un terreno sin que te estafen (guía PDF)", "terreno-seguro-rd", "9"),
         ("Trámites RD desde el Exterior: cédula, pasaporte, actas y poderes (guía PDF)", "tramites-rd-exterior", "12"),
         ("Pack Dominicano: las 2 guías juntas", "pack-dominicano", "17"),
         ("GRATIS: 15 banderas rojas al comprar un terreno en RD", "banderas-rojas-gratis", "0"),
         ("GRATIS: 10 errores que te hacen perder el viaje a tus trámites", "errores-tramites-gratis", "0")]


def pagina(ruta, base, titulo, descripcion, url, cuerpo, imagen="", ld=""):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    og = f'\n<meta property="og:image" content="{SITIO}/{imagen}">' if imagen else ""
    ld = f'\n<script type="application/ld+json">{ld}</script>' if ld else ""
    ruta.write_text(PLANTILLA.format(base=base, titulo=e(titulo), descripcion=e(descripcion), url=url, og=og, ld=ld, cuerpo=cuerpo), encoding="utf-8")


def tarjeta(p, base):
    img = f"<img src='{base}{p['imagen']}' alt='' loading='lazy' width='1280' height='720'>" if p["imagen"] else ""
    return (f"<li><a href='{base}{p['slug']}/'>{img}<b>{e(p['nombre'])}</b></a>"
            f"<p>{e(p['resumen'])} <span class='precio'>US${p['precio']}</span></p></li>")


def construir():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    shutil.copytree(RAIZ / "img", SALIDA / "img")
    shutil.copy(RAIZ / "estilo.css", SALIDA / "estilo.css")
    hoy = datetime.date.today().isoformat()
    prods = [p for p in json.loads((RAIZ / "productos.json").read_text(encoding="utf-8")) if p["desde"] <= hoy]

    for p in prods:
        compra = GUM + p["slug"]
        otras = "".join(tarjeta(o, "../") for o in prods if o is not p and o["categoria"] == p["categoria"])
        img = f"<img class='portada' src='../{p['imagen']}' alt='Vista de la {e(p['nombre'])}' width='1280' height='720'>" if p["imagen"] else ""
        cuerpo = (f"<article><h1>{e(p['nombre'])}</h1>{img}<p class='intro'>{e(p['intro'])}</p>"
                  f"<a class='boton' href='{compra}'>Comprar y descargar · US${p['precio']}</a>"
                  "<h2>Qué incluye</h2><ul class='check'>" + "".join(f"<li>{e(x)}</li>" for x in p["puntos"]) + "</ul>"
                  "<h2>Cómo funciona</h2><ol><li>Pagas en Gumroad con tarjeta o PayPal.</li>"
                  "<li>Descargas el archivo .xlsx al momento (también te llega por correo).</li>"
                  "<li>Lo abres en Microsoft Excel o lo subes a Google Sheets para usarlo en el celular.</li></ol>"
                  + (f"<p class='aviso'>{e(p['aviso'])}</p>" if p["aviso"] else "")
                  + f"<a class='boton' href='{compra}'>Comprar y descargar · US${p['precio']}</a></article>"
                  + (f"<h2>Otras plantillas que te pueden servir</h2><ul class='grilla'>{otras}</ul>" if otras else ""))
        ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "description": p["intro"],
                         **({"image": f"{SITIO}/{p['imagen']}"} if p["imagen"] else {}), "brand": {"@type": "Brand", "name": "Plantillas Excel RD"},
                         "offers": {"@type": "Offer", "price": p["precio"], "priceCurrency": "USD", "url": compra,
                                    "availability": "https://schema.org/InStock"}}, ensure_ascii=False)
        pagina(SALIDA / p["slug"] / "index.html", "../", f"{p['nombre']} | Plantillas Excel RD", f"{p['resumen']} {p['intro']}"[:300],
               f"{SITIO}/{p['slug']}/", cuerpo, p["imagen"], ld)

    secc = lambda cat: "".join(tarjeta(p, "") for p in prods if p["categoria"] == cat)
    guias = "".join(f"<li><a href='{GUM}{s}'>{e(n)}</a> <span class='precio'>{'Gratis' if pr == '0' else 'US$' + pr}</span></li>" for n, s, pr in GUIAS)
    portada = ("<section class='hero'><h1>Plantillas Excel para República Dominicana</h1>"
               "<p>Hechas para cómo se trabaja aquí: en RD$, con ITBIS donde aplica, fiado, san, alquileres y nómina. "
               "Las abres en Excel o en Google Sheets desde el celular. Pago único, sin suscripción.</p></section>"
               f"<h2>Para tu negocio o colmado</h2><ul class='grilla'>{secc('negocio')}</ul>"
               f"<h2>Para tu casa y tu familia</h2><ul class='grilla'>{secc('familia')}</ul>"
               f"<h2>Guías prácticas</h2><ul class='simple'>{guias}</ul>")
    pagina(SALIDA / "index.html", "", "Plantillas Excel RD — nómina, inventario, fiado, alquileres y presupuesto en RD$",
           "Plantillas de Excel para negocios y familias en República Dominicana: nómina 2026, inventario con ITBIS, cuaderno de fiado, "
           "control de alquileres, cotizaciones, presupuesto familiar, san y préstamos.", f"{SITIO}/", portada)

    urls = [f"{SITIO}/"] + [f"{SITIO}/{p['slug']}/" for p in prods]
    (SALIDA / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                        + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
    (SALIDA / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITIO}/sitemap.xml\n", encoding="utf-8")
    (SALIDA / ".nojekyll").write_text("")
    return prods


if __name__ == "__main__":
    prods = construir()
    for p in prods:  # autocomprobación: cada página tiene su enlace de compra, su imagen existe y está en el sitemap
        assert GUM + p["slug"] in (SALIDA / p["slug"] / "index.html").read_text(encoding="utf-8"), p["slug"]
        assert not p["imagen"] or (SALIDA / p["imagen"]).exists(), p["imagen"]
        assert f"/{p['slug']}/" in (SALIDA / "sitemap.xml").read_text(encoding="utf-8"), p["slug"]
    print(f"OK: {len(prods)} plantillas en docs/")
