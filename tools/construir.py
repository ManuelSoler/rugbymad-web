#!/usr/bin/env python3
"""Genera las páginas HTML de public/ a partir de src/.

Cada src/<pagina>.html contiene solo el cuerpo de la página, precedido de una
línea de metadatos:   <!-- titulo: ... | desc: ... | menu: clave -->
La cabecera, el menú, la cinta de patrocinadores y el pie se añaden aquí, de
modo que se cambian en un único sitio.

Uso:  python3 tools/construir.py
"""
import html
import json
import pathlib
import re

# Mientras la web sea un borrador en revisión, se pide a los buscadores que no la indexen.
# Poner a False al publicarla en el dominio definitivo (y borrar public/robots.txt).
BORRADOR = True

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SRC, PUB = RAIZ / "src", RAIZ / "public"

MENU = [
    ("club", "El Club", "club.html", [
        ("Historia", "#historia"), ("Misión, visión y valores", "#valores"),
        ("Junta Directiva", "#junta"), ("Estatutos y documentos", "#documentos"),
        ("Instalaciones y cómo llegar", "#instalaciones")]),
    ("senior", "Sénior", "senior.html", [
        ("Próximo partido", "#proximo"), ("Calendario y resultados", "#calendario"),
        ("Clasificación", "#clasificacion"), ("Plantilla", "#plantilla"),
        ("Cuerpo técnico", "#tecnicos"), ("Entrenamientos", "#entrenamientos")]),
    ("escuela", "Escuela", "escuela.html", [
        ("Categorías", "#categorias"), ("Horarios y lugar", "#horarios"),
        ("Inscripción y cuotas", "#inscripcion"), ("Escuela de padres", "#padres"),
        ("Rugby en tu colegio", "#colegios"), ("Protección del menor", "#proteccion")]),
    ("social", "Rugby Social", "rugby-social.html", [
        ("Nadie se queda fuera", "#nadie"), ("Tercer Tiempo contra el Acoso", "#tercer-tiempo"),
        ("Escuela MAD Kikaya (Uganda)", "#kikaya")]),
    ("business", "MAD Business Club", "business-club.html", [
        ("Qué es", "#que-es"), ("Modalidades", "#modalidades"),
        ("Directorio de empresas", "#directorio"), ("Hazte colaborador", "#unete")]),
    ("contacto", "Contacto", "contacto.html", []),
]

REDES = [
    ("Instagram", "https://www.instagram.com/madrugbyboadilla/"),
    ("Facebook", "https://www.facebook.com/MADRugbyBoadilla"),
    ("X", "https://x.com/madrugbyboad"),
    ("YouTube", "https://www.youtube.com/channel/UChaeQarIHyX-dPCHaGYsblg"),
]


def menu_html(activa):
    out = []
    for clave, nombre, url, subs in MENU:
        actual = ' aria-current="page"' if clave == activa else ""
        sub = ""
        if subs:
            sub = '<ul class="sub">' + "".join(
                f'<li><a href="{url}{ancla}">{html.escape(t)}</a></li>' for t, ancla in subs) + "</ul>"
        out.append(f'<li><a href="{url}"{actual}>{html.escape(nombre)}</a>{sub}</li>')
    return "\n        ".join(out)


def patros_html():
    patros = json.loads((SRC / "patrocinadores.json").read_text(encoding="utf-8"))

    resto = [p for p in patros if not p.get("principal")]
    ppal = next((p for p in patros if p.get("principal")), None)
    bloque = ""
    if ppal:
        bloque = (f'<a class="principal" href="{ppal.get("url") or "business-club.html#directorio"}">'
                  f'<span>Patrocinador principal</span>'
                  f'<img src="assets/img/patrocinadores/{ppal["logo"]}" alt="{html.escape(ppal["nombre"])}" loading="lazy"></a>')

    def lista(oculta):
        items = []
        for p in resto:
            img = f'<img src="assets/img/patrocinadores/{p["logo"]}" alt="{html.escape("" if oculta else p["nombre"])}" loading="lazy">'
            destino = p.get("url") or "business-club.html#directorio"
            extra = ' target="_blank" rel="noopener sponsored"' if p.get("url") else ""
            tab = ' tabindex="-1"' if oculta else ""
            items.append(f'<li><a href="{destino}"{extra}{tab}>{img}</a></li>')
        return f'<ul{" aria-hidden=\"true\"" if oculta else ""}>' + "".join(items) + "</ul>"

    # La lista se repite (la copia va oculta a lectores de pantalla) para que el giro sea continuo
    return bloque, lista(False) + lista(True) * 3, patros


def directorio_html(patros):
    return "".join(
        f'<a{" class=\"principal\"" if p.get("principal") else ""} href="{p.get("url") or "#"}">{"<span class=\"etiqueta\">Patrocinador principal</span>" if p.get("principal") else ""}<img src="assets/img/patrocinadores/{p["logo"]}" alt="" loading="lazy">{html.escape(p["nombre"])}</a>'
        for p in patros)


PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{desc}">
{robots}
<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="stylesheet" href="assets/css/estilos.css">
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="cabecera">
  <div class="contenedor">
    <a class="marca" href="index.html"><img src="assets/img/logo-10.png" alt="MAD Rugby Boadilla, inicio"></a>
    <button class="menu-btn" aria-controls="nav" aria-expanded="false" aria-label="Abrir menú"><span></span><span></span><span></span></button>
    <nav class="nav" id="nav" aria-label="Principal">
      <ul>
        {menu}
      </ul>
    </nav>
    <a class="boton" href="contacto.html#probar">Ven a probar</a>
  </div>
</header>
<main id="contenido">
{cuerpo}
</main>
<section class="patros" aria-label="Patrocinadores">
  <h2>Empresas que hacen club · <a href="business-club.html">MAD Business Club</a></h2>
  <div class="contenedor patros-fila">{principal}<div class="rueda"><div class="cinta">{cinta}</div></div></div>
</section>
<footer class="pie">
  <div class="contenedor">
    <div class="cols">
      <div>
        <img class="logo-pie" src="assets/img/logo-10.png" alt="" loading="lazy">
        <p>MAD Rugby Boadilla<br>El rugby como forma de vida. Desde 2016.</p>
      </div>
      <div>
        <h2>El club</h2>
        <ul>{enlaces}</ul>
      </div>
      <div>
        <h2>Contacto</h2>
        <ul>
          <li><a href="mailto:info@madrugbyboadilla.com">info@madrugbyboadilla.com</a></li>
          <li><a href="mailto:escuela@madrugbyboadilla.com">escuela@madrugbyboadilla.com</a></li>
          <li>Javier: <a href="tel:+34627925600">627 925 600</a></li>
          <li>Juan Carlos: <a href="tel:+34616611632">616 611 632</a></li>
          <li>Complejo Deportivo Ángel Nieto, Boadilla del Monte</li>
        </ul>
      </div>
      <div>
        <h2>Síguenos</h2>
        <ul>{redes}</ul>
      </div>
    </div>
    <div class="legal">
      <span>© 2026 C.D.E. Madrid Boadilla Club de Rugby · CIF G87574539 · Av. Isabel de Farnesio 20, local 4, 28660 Boadilla del Monte (Madrid)</span>
      <a href="aviso-legal.html">Aviso legal y privacidad</a>
    </div>
  </div>
</footer>
<script src="assets/js/sitio.js" defer></script>
</body>
</html>
"""


def main():
    principal, cinta, patros = patros_html()
    enlaces = "".join(f'<li><a href="{u}">{html.escape(n)}</a></li>' for _, n, u, _ in MENU)
    redes = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in REDES)
    n = 0
    for f in sorted(SRC.glob("*.html")):
        bruto = f.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->", bruto, flags=re.S)
        meta = dict(p.split(":", 1) for p in m.group(1).split("|")) if m else {}
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        cuerpo = bruto[m.end():].strip() if m else bruto
        cuerpo = cuerpo.replace("{{directorio}}", directorio_html(patros))
        pagina = PLANTILLA.format(
            titulo=html.escape(meta.get("titulo", "MAD Rugby Boadilla")),
            desc=html.escape(meta.get("desc", "")),
            menu=menu_html(meta.get("menu", "")),
            cuerpo=cuerpo, cinta=cinta, principal=principal,
            robots='<meta name="robots" content="noindex, nofollow">' if BORRADOR else "", enlaces=enlaces, redes=redes)
        (PUB / f.name).write_text(pagina, encoding="utf-8")
        n += 1
    print(f"{n} páginas generadas en {PUB}")


if __name__ == "__main__":
    main()
