"""Marexada Celeste · AS Celtas Fem desde futboleras.io (v113; sustituye a futbolme, que bloquea con HTTP 403).

Clasificación y próximo partido: página del Grupo 1. Resultados: página del equipo.
La web no pone fecha en los resultados: se anota la de cada partido mientras está en «Próximos partidos»
(estado/futboleras_fem.json). Si de un resultado no se conoce la fecha, no se publica.
"""
import argparse
import datetime
import json
import os
import re
import sys
from html.parser import HTMLParser

from futbolme import ErrorLector, datos_clasificacion, datos_partido, equipo, leer, limpio

BASE = os.path.dirname(os.path.abspath(__file__))
URL_GRUPO = "https://futboleras.io/segunda-federacion/grupo-1"
URL_EQUIPO = "https://futboleras.io/equipos/celta-w"
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


class Filas(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.filas, self.fila, self.celda = [], None, False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.fila = []
        elif tag in ("td", "th") and self.fila is not None:
            self.fila.append("")
            self.celda = True

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self.celda = False
        elif tag == "tr" and self.fila is not None:
            self.filas.append([limpio(c) for c in self.fila])
            self.fila = None

    def handle_data(self, d):
        if self.celda and self.fila:
            self.fila[-1] += d


def clasificacion(filas):
    out = []
    for f in filas:
        if len(f) == 9 and all(x.isdigit() for x in [f[0]] + f[2:]):
            nombre, escudo = equipo(f[1])
            out.append({"pos": int(f[0]), "nombre": nombre, "escudo": escudo, "pts": int(f[8]),
                        "pj": int(f[2]), "dg": int(f[6]) - int(f[7])})
    if len(out) != 14:
        raise ErrorLector(f"futboleras: esperaba 14 equipos en la clasificación y leo {len(out)} (¿ha cambiado la página?).")
    return sorted(out, key=lambda x: x["pos"])


def partidos(filas, hoy):
    """(próximos, resultados) del AS Celtas."""
    prox, res = [], []
    for f in filas:
        if len(f) != 3 or "celta" not in (f[0] + f[2]).lower():
            continue
        m = re.fullmatch(r"(\d{1,2}) ([a-z]{3})[a-z]*\.?(?: (\d{1,2}:\d{2}))?", f[1].lower())
        g = re.fullmatch(r"(\d{1,2}) ?[-–] ?(\d{1,2})", f[1])
        p = {"local": f[0], "visitante": f[2], "jornada": None, "hora": None, "goles": None, "fecha": None}
        if m and m.group(2) in MESES:
            # la web no pone año: el que deje la fecha más cerca de hoy
            opciones = [datetime.date(a, MESES.index(m.group(2)) + 1, int(m.group(1))) for a in (hoy.year - 1, hoy.year, hoy.year + 1)]
            p.update(fecha=min(opciones, key=lambda d: abs((d - hoy).days)), hora=m.group(3))
            prox.append(p)
        elif g:
            p["goles"] = (int(g.group(1)), int(g.group(2)))
            res.append(p)
    return prox, res


def clave(p):
    return f"{equipo(p['local'])[0]} - {equipo(p['visitante'])[0]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grupo", default=URL_GRUPO)
    ap.add_argument("--equipo", default=URL_EQUIPO)
    ap.add_argument("--hoy", default=None)
    ap.add_argument("--salida", default=os.path.join(BASE, "datos_reales"))
    ap.add_argument("--memoria", default=os.path.join(BASE, "estado", "futboleras_fem.json"))
    a = ap.parse_args()
    hoy = datetime.date.fromisoformat(a.hoy) if a.hoy else datetime.date.today()
    os.makedirs(a.salida, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.memoria)), exist_ok=True)

    def guardar(ruta, datos):
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)

    grupo = Filas(leer(a.grupo)).filas
    tabla = clasificacion(grupo)
    liga = {f["nombre"] for f in tabla}
    ficha = Filas(leer(a.equipo)).filas
    prox_g, _ = partidos(grupo, hoy)
    prox_e, res = partidos(ficha, hoy)
    de_liga = lambda p: {equipo(p["local"])[0], equipo(p["visitante"])[0]} <= liga

    try:
        with open(a.memoria, encoding="utf-8") as f:
            fechas = json.load(f)
    except (OSError, ValueError):
        fechas = {}
    for p in filter(de_liga, prox_e + prox_g):          # la del grupo manda (va después)
        fechas[clave(p)] = p["fecha"].isoformat()
    guardar(a.memoria, fechas)

    guardar(os.path.join(a.salida, "clasificacion_as_celtas_fem.json"), datos_clasificacion(tabla))
    futuros = sorted((p for p in prox_g + prox_e if de_liga(p) and p["fecha"] >= hoy), key=lambda p: p["fecha"])
    if futuros:
        guardar(os.path.join(a.salida, "proximo_as_celtas_fem.json"), datos_partido(futuros[0], "proximo"))
    jugados = []
    for p in filter(de_liga, res):
        if clave(p) in fechas:
            p["fecha"] = datetime.date.fromisoformat(fechas[clave(p)])
            if p["fecha"] <= hoy:
                jugados.append(p)
    if jugados:
        guardar(os.path.join(a.salida, "resultado_as_celtas_fem.json"), datos_partido(max(jugados, key=lambda p: p["fecha"]), "resultado"))
    print(f"futboleras: {len(tabla)} equipos, {len(futuros)} próximos, {len(jugados)} resultados con fecha")


if __name__ == "__main__":
    try:
        main()
    except ErrorLector as e:
        sys.exit(f"ERROR: {e}")
