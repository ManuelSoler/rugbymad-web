#!/usr/bin/env python3
"""Actualiza public/data/frm.json con la clasificación y el calendario del sénior.

Fuente: la vista pública de Matchready que usa la Federación de Rugby de Madrid.
Uso:
    python3 tools/actualizar_frm.py                 # descarga de la FRM
    python3 tools/actualizar_frm.py --archivo x.html  # usa una copia local

Si la descarga o la lectura fallan, el JSON anterior se conserva intacto.
Solo usa la biblioteca estándar de Python.
"""
import argparse
import datetime as dt
import html
import json
import pathlib
import re
import sys
import urllib.request

# --- Configuración: revisar al inicio de cada temporada o fase ---------------
ID_COMPETICION = 67          # Liga Autonómica 2026/2027
ID_GRUPO = 3                 # 3ª Regional, Grupo A
COMPETICION = "3ª Regional · Grupo A"
TEMPORADA = "2026/2027"
EQUIPO = "MAD Boadilla"      # subcadena con la que se reconoce a nuestro equipo
BASE = "https://rugbymadrid.matchready.es"
URL = f"{BASE}/es/public/calendar/{ID_COMPETICION}/{ID_GRUPO}/combined/"
URL_FRM = "https://rugbymadrid.com/3a-regional-grupo-a/"
# -----------------------------------------------------------------------------

SALIDA = pathlib.Path(__file__).resolve().parent.parent / "public" / "data" / "frm.json"


def texto(fragmento):
    """Quita etiquetas y espacios sobrantes."""
    sin = re.sub(r"<[^>]+>", " ", fragmento)
    return re.sub(r"\s+", " ", html.unescape(sin)).strip()


def celdas(fila):
    return re.findall(r"<td[^>]*>(.*?)</td>", fila, flags=re.S)


def leer_clasificacion(doc):
    m = re.search(r"<h\d[^>]*>\s*Clasificaci", doc)
    if not m:
        raise ValueError("no se encuentra la clasificación")
    ini = doc.find("<tbody", m.start())
    cuerpo = doc[ini:doc.find("</tbody>", ini)]
    tabla = []
    for fila in re.findall(r"<tr[^>]*>(.*?)</tr>", cuerpo, flags=re.S):
        c = [texto(x) for x in celdas(fila)]
        if len(c) < 14:
            continue
        n = lambda v: int(v) if re.fullmatch(r"-?\d+", v) else 0
        tabla.append({
            "pos": n(c[0]), "equipo": c[1],
            "j": n(c[2]), "g": n(c[3]), "e": n(c[4]), "p": n(c[5]),
            "tf": n(c[6]), "tc": n(c[7]), "dt": n(c[8]),
            "bo": n(c[11]), "bd": n(c[12]), "puntos": n(c[13]),
            "nuestro": EQUIPO.lower() in c[1].lower(),
        })
    if not tabla:
        raise ValueError("clasificación vacía")
    return tabla


def leer_partidos(doc):
    """Recorre el documento en orden: cabeceras 'Jornada N' y filas de partido."""
    patron = re.compile(
        r"<h\d[^>]*>\s*Jornada\s*(\d+)\s*</h\d>|(<tr class=\"eventRow[^\"]*\".*?</tr>)",
        flags=re.S)
    jornada, partidos = None, []
    for m in patron.finditer(doc):
        if m.group(1):
            jornada = int(m.group(1))
            continue
        c = celdas(m.group(2))
        if len(c) < 6:
            continue
        cuando = texto(c[0])
        f = re.search(r"(\d{2})/(\d{2})/(\d{4})", cuando)
        h = re.search(r"(\d{2}:\d{2})", cuando)
        nombre = lambda x: texto(re.search(r"<font[^>]*>(.*?)</font>", x, flags=re.S).group(1)) \
            if re.search(r"<font", x) else ""
        local, visitante = nombre(c[1]), nombre(c[5])
        campo = re.search(r"Campo:.*?<small[^>]*>(.*?)</small>", c[5], flags=re.S)
        res = re.search(r"(\d+)\s*-\s*(\d+)", texto(c[3]))
        hora = h.group(1) if h else None
        partidos.append({
            "jornada": jornada,
            "fecha": f"{f.group(3)}-{f.group(2)}-{f.group(1)}" if f else None,
            "hora": None if hora in (None, "00:00") else hora,   # 00:00 = por confirmar
            "local": local, "visitante": visitante,
            "campo": texto(campo.group(1)) if campo else "",
            "resultado": [int(res.group(1)), int(res.group(2))] if res else None,
            "descanso": "descanso" in (local + visitante).lower(),
        })
    return partidos


def construir(doc):
    tabla = leer_clasificacion(doc)
    todos = leer_partidos(doc)
    mios = [p for p in todos if EQUIPO.lower() in (p["local"] + "|" + p["visitante"]).lower()]
    if not mios:
        raise ValueError(f"ningún partido de «{EQUIPO}»")
    for p in mios:
        p["en_casa"] = EQUIPO.lower() in p["local"].lower()
    hoy = dt.date.today().isoformat()
    jugados = [p for p in mios if p["resultado"]]
    futuros = [p for p in mios if not p["resultado"] and not p["descanso"]
               and p["fecha"] and p["fecha"] >= hoy]
    return {
        "actualizado": dt.datetime.now().strftime("%Y-%m-%dT%H:%M"),
        "temporada": TEMPORADA,
        "competicion": COMPETICION,
        "equipo": next((f["equipo"] for f in tabla if f["nuestro"]), EQUIPO),
        "fuente": URL_FRM,
        "clasificacion": tabla,
        "partidos": mios,
        "proximo": futuros[0] if futuros else None,
        "ultimo": jugados[-1] if jugados else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archivo", help="HTML ya descargado, en lugar de pedirlo a la FRM")
    a = ap.parse_args()
    try:
        if a.archivo:
            doc = pathlib.Path(a.archivo).read_text(encoding="utf-8", errors="replace")
        else:
            pet = urllib.request.Request(URL, headers={"User-Agent": "club-web-updater/1.0"})
            with urllib.request.urlopen(pet, timeout=60) as r:
                doc = r.read().decode("utf-8", errors="replace")
        datos = construir(doc)
    except Exception as e:  # cualquier fallo: se conserva el JSON anterior
        print(f"No se ha actualizado ({e}). Se mantiene el fichero anterior.", file=sys.stderr)
        return 1
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK: {len(datos['clasificacion'])} equipos, {len(datos['partidos'])} partidos → {SALIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
