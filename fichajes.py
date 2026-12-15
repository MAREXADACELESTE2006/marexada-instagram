"""Marexada Celeste · FICHAJES, RENOVACIONES y SALIDAS del Celta y del Celta Fortuna desde rccelta.es (v107).

Mira las últimas noticias del club (primer equipo y Celta Fortuna), reconoce las de fichaje / renovación / cesión / salida, lee el nombre
del jugador y lo que cuenta la noticia (posición, edad, contrato, de dónde viene) y se baja la FOTO PRINCIPAL de la noticia (el club
sube siempre una imagen 16:9 del jugador). Escribe en la carpeta de salida:
    fichajes_<nombre-de-la-noticia>.json     (como mucho las 3 más recientes)  +  fichaje_foto_<jugador>.jpg
El programa diario saca una historia por cada noticia nueva (la clave es el nombre de la noticia).

Cómo lo reconoce (según las noticias reales del club):
  * Fichaje: el titular dice «apuesta por», «incorpora»… o la noticia habla de «acuerdo para el traspaso de X … nuevo jugador celeste» y
    termina con «Benvido, X!». Renovación: «X renueva con el Celta hasta 2028», termina con «Parabéns, X!». Salida: «X finaliza su etapa…».
  * El nombre sale del titular o de la primera frase, y se COMPRUEBA con el nombre de la despedida («Benvido, Driouech!»). Si no cuadra
    o no se sabe quién es, NO se publica (queda en control_fichajes.json): más vale perder una historia que sacar el nombre equivocado.

Uso:
    python fichajes.py --hoy 2026-12-14                  (lee internet)
    python fichajes.py --hoy 2026-12-14 --desde fixtures/fichajes_RECONSTRUIDO --salida carpeta   (prueba sin internet)
"""
import argparse
import datetime
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request

import entradas as E                                       # reutiliza la descarga, el lector de HTML y las fechas
import partemedico as pm

BASE = os.path.dirname(os.path.abspath(__file__))
RAIZ = E.RAIZ
LISTAS = [RAIZ + "/categorias-actualidad-equipo/primer-equipo/", RAIZ + "/categorias-actualidad-fundacion/celta-fortuna/",
          RAIZ + "/fundacion/actualidad/", RAIZ + "/club/actualidad/", RAIZ + "/equipos/primer-equipo/actualidad"]
ENLACE = re.compile(r"(?:https?://rccelta\.es)?/(?:(?:gl|en)/)?(club|equipo|fundacion)/actualidad/([a-z0-9][a-z0-9-]+)/?", re.I)
BUSCAR = ("traspaso", "renueva", "renovación", "incorpora", "nuevo jugador celeste", "finaliza su etapa", "cedido", "apuesta por")   # API de búsqueda
EXCLUIR = re.compile(r"as-?celtas|femenin|canteira|juvenil|cadete|infantil|alev[ií]n|benjam[ií]n|abono|abonad|entrada|convocatoria|cronica|previa|"
                     r"parte-?medico|alta-?medica|entrenamiento|rueda-?de-?prensa|declaraciones|entrenador|tecnico|director|patrocin|sponsor|"
                     r"tienda|camiseta|equipaci|homenaje|fundacion-celta|\d+-\d+", re.I)

RENOVACION = re.compile(r"renuev|renovaci[oó]n|ampl[ií]a|pr[oó]rroga|prorroga|continuar[aá] vinculado|seguir[aá] vinculado|extiende su|v[ií]nculo", re.I)
FICHAJE = re.compile(r"incorpor|ficha por|ficha el|ficha a|llega a vigo|llega al celta|nuevo jugador|refuerz|bienvenid|se une|firma con el celta|"
                     r"ya es del celta|fichaje|vuelve al celta|regresa al celta|apuesta por|se convierte en nuevo|acuerdo para el traspaso de", re.I)
CESION = re.compile(r"\bced(?:e|en|er[aá]|ido|ida|idos)\b|cesi[oó]n|pr[eé]stamo", re.I)
SALIDA = re.compile(r"finaliza su etapa|finaliza su v[ií]nculo|deja el celta|se marcha|rescis|se despide|despedida|adi[oó]s|abandona el celta|"
                    r"sale del celta|traspasa a|traspaso de .{3,40} al ", re.I)
CIERRE = re.compile(r"^(Benvid[oa]s?|Bienvenid[oa]s?|Parab[eé]ns|Enhorabuena|Grazas|Gracias|Moita sorte|Mucha suerte)[,.]?\s+(.{2,40}?)\s*[!.]*$", re.I)
CIERRE_ACCION = {"benvid": "fichaje", "bienve": "fichaje", "parab": "renovacion", "enhora": "renovacion", "grazas": "salida", "gracia": "salida", "moita ": "salida", "mucha ": "salida"}
POSICIONES = (("portero", "Porteiro"), ("guardameta", "Porteiro"), ("lateral", "Lateral"), ("central", "Central"), ("mediocentro", "Mediocentro"),
              ("pivote", "Pivote"), ("centrocampista", "Centrocampista"), ("mediapunta", "Mediapunta"), ("extremo", "Extremo"),
              ("delantero", "Dianteiro"), ("atacante", "Dianteiro"), ("punta", "Dianteiro"), ("defensa", "Defensa"))
NOMBRE = (r"([A-ZÁÉÍÓÚÑÇ][\wáéíóúñçüÁÉÍÓÚÑÇ'’.-]+(?:\s+(?:(?:de|da|do|del|la|van|von|dos|das)\s+)*[A-ZÁÉÍÓÚÑÇ][\wáéíóúñçüÁÉÍÓÚÑÇ'’.-]+){0,3})")
VERBOS = (r"(?i:incorpora|ficha|ficha a|ficha por|apuesta por|cede|cedido|traspasa|traspaso de|renueva a|ampl[ií]a el contrato de|acuerdo con|"
          r"acuerdo para el traspaso de|acuerdo para la renovaci[oó]n de|renovaci[oó]n de|llegada de|fichaje de|se despide de|despedida de|bienvenid[oa],?|"
          r"nuevo jugador,?|refuerzo,?|refuerza con)")
PATRONES = (
    rf"{VERBOS}\s+(?:a\s+|al\s+)?(?:el\s+|la\s+)?(?:[a-záéíóúñ]+\s+){{0,2}}?{NOMBRE}",
    rf"^{NOMBRE}\s*(?:,|\s)\s*(?:renueva|ampl[ií]a|seguir[aá]|continuar[aá]|finaliza|firma|nuevo jugador|ya es|llega|se une|se marcha|se despide|deja)",
    rf"^{NOMBRE}\s+(?:es|ser[aá])\s+(?:nuevo|cedido)",
)
BASURA_NOMBRE = re.compile(r"^(RC|Celta|El|La|Los|Las|Real|Club|Acuerdo|Fortuna|Vigo|Balaídos|Abanca|Primer|Equipo|Nuevo|Su)\b", re.I)


def _sin(t):
    return unicodedata.normalize("NFKD", (t or "").lower()).encode("ascii", "ignore").decode()


def descargar(url, desde=None):
    return E.descargar(url, desde)


def descubrir(desde, traza):
    """Devuelve ([(nombre, url)], nº de fuentes que respondieron). Más recientes primero cuando la fuente lo permite."""
    vistos, lista, respondieron = set(), [], 0

    def poner(url):
        m = ENLACE.search(url)
        if m and m.group(2).lower() not in vistos:
            vistos.add(m.group(2).lower())
            lista.append((m.group(2).lower(), f"{RAIZ}/{m.group(1).lower()}/actualidad/{m.group(2).lower()}/"))

    for pagina in (LISTAS if not desde else [RAIZ + "/club/actualidad/"]):  # 1) las listas de actualidad (primer equipo y Fortuna)
        try:
            html = descargar(pagina, desde)
            enlaces = [m.group(0) for m in ENLACE.finditer(html)]
            traza.append(f"lista {pagina}: {len(enlaces)} enlaces")
            if enlaces:
                respondieron += 1
            for e in enlaces:
                poner(e)
        except Exception as e:
            traza.append(f"lista {pagina}: {e}")
    if not desde:
        for termino in BUSCAR:                                               # 2) API de WordPress (busca también dentro del texto)
            try:
                url = f"{RAIZ}/wp-json/wp/v2/search?search={urllib.parse.quote(termino)}&per_page=30&_fields=id,title,url,subtype"
                filas = json.loads(descargar(url))
                respondieron += 1
                traza.append(f"API search '{termino}': {len(filas)} resultados")
                for f in sorted(filas, key=lambda f: -int(f.get("id", 0)))[:12]:
                    if ENLACE.search(f.get("url") or ""):
                        poner(f["url"])
            except Exception as e:
                traza.append(f"API search '{termino}': {e}")
        if len(lista) < 8:                                                   # 3) mapa del sitio, solo si lo anterior no dio casi nada
            for mapa in E.MAPAS:
                try:
                    xml = descargar(mapa)
                    respondieron += 1
                    hijos = [h for h in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml) if h.endswith(".xml")]
                    paginas = [xml] if not hijos else []
                    for h in hijos[:12]:
                        if re.search(r"actualidad|post|noticia|club|equipo", h, re.I):
                            try:
                                paginas.append(descargar(h))
                            except Exception as e:
                                traza.append(f"  {h}: {e}")
                    filas = []
                    for contenido in paginas:
                        for bloque in re.findall(r"<url>(.*?)</url>", contenido, re.S):
                            loc = re.search(r"<loc>\s*([^<\s]+)\s*</loc>", bloque)
                            mod = re.search(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", bloque)
                            if loc and ENLACE.search(loc.group(1)):
                                filas.append((mod.group(1) if mod else "", loc.group(1)))
                    traza.append(f"mapa {mapa}: {len(filas)} noticias")
                    for _, u in sorted(filas, reverse=True)[:60]:
                        poner(u)
                    if filas:
                        break
                except Exception as e:
                    traza.append(f"mapa {mapa}: {e}")
    return lista, respondieron


def _clasifica(t):
    if RENOVACION.search(t):
        return "renovacion"
    if FICHAJE.search(t):
        return "fichaje"
    if CESION.search(t):
        return "salida" if re.search(r"\bced(?:e|en|er[aá]|ido|ida)\b.{0,60}\b(?:al|a|a la|en)\s+[A-ZÁÉÍÓÚ]", t) else "cesion"
    if SALIDA.search(t):
        return "salida"
    return None


def _candidato_nombre(texto):
    t = re.sub(r"[\"“”«»]", "", texto).strip()
    for rx in PATRONES:
        m = re.search(rx, t)
        if m:
            n = m.group(1).strip(" .,;:-")
            n = re.split(r"\s+(?:hasta|con|por|del|de la|en|al|para)\s+(?:el\s+)?(?:celta|20|rc)\b", n, flags=re.I)[0].strip()
            if len(n) >= 4 and not BASURA_NOMBRE.match(n):
                return n
    return None


def _nombre(titulo, lead, cierre):
    """Nombre del jugador: del titular o de la primera frase, y comprobado con el nombre de la despedida. (nombre, motivo_si_no)."""
    t = re.sub(r"\s*[|·–—-]\s*(?:RC\s*)?Celta(?:\s*de\s*Vigo)?\s*$", "", titulo).strip()
    candidatos = [c for c in (_candidato_nombre(t), _candidato_nombre(lead)) if c]
    m = re.match(NOMBRE + r"\s*,\s+[a-záéíóúñ]", t)                         # «Sebastián Cáceres, experiencia y solidez para la zaga»
    if m and not BASURA_NOMBRE.match(m.group(1)):
        candidatos.append(m.group(1).strip())
    if not candidatos:
        return None, f"no pude identificar al jugador en el titular «{titulo[:80]}»"
    if cierre:                                                               # «Benvido, Driouech!» debe aparecer en el nombre
        toks = [x for x in re.split(r"[\s,]+", _sin(cierre)) if len(x) > 2]
        for c in candidatos:
            if any(tk in _sin(c).split() or tk in _sin(c) for tk in toks):
                return c, None
        return None, f"el nombre del titular («{candidatos[0]}») no coincide con la despedida de la noticia («{cierre}»)"
    return candidatos[0], None


def _datos(titulo, parrafos):
    texto = " ".join(parrafos)
    lead = " ".join(parrafos[:3])
    posicion, pos = None, 10 ** 9
    for k, v in POSICIONES:                                                  # la posición que aparece PRIMERO en el arranque de la noticia
        m = re.search(rf"\b{k}s?\b", lead, re.I)
        if m and m.start() < pos:
            posicion, pos = v, m.start()
    m = re.search(r"hasta\s+(?:el\s+)?(?:\d{1,2}\s+de\s+)?(?:junio|xuño)?\s*(?:de\s+)?(20\d\d)", titulo + ". " + texto, re.I)
    d = re.search(r"dorsal\s+(?:n[úu]mero\s+)?(\d{1,2})\b", texto, re.I)
    p = re.search(r"El Celta y (?:el |la |los |las )?([A-ZÁÉÍÓÚ][^,.]+?) han alcanzado", texto) or \
        re.search(r"procedente\s+d(?:el|e la|e)\s+([A-ZÁÉÍÓÚ][^.,;]+?)(?:[.,;]|\s+y\s|$)|llega\s+desde\s+(?:el\s+)?([A-ZÁÉÍÓÚ][^.,;]+?)(?:[.,;]|\s+y\s|$)", texto)
    edad = re.search(r"\bA sus (\d{2}) años", texto)
    dest = re.search(r"\b(?:al|a la|a el)\s+([A-ZÁÉÍÓÚ][^.,;|]+?)\s*(?:[.,;|]|$)", titulo)
    return {"posicion": posicion, "contrato_hasta": int(m.group(1)) if m else None, "dorsal": int(d.group(1)) if d else None,
            "edad": int(edad.group(1)) if edad else None,
            "procedencia": next((g.strip() for g in (p.groups() if p else ()) if g), None),
            "destino": dest.group(1).strip() if dest else None}


def articulo(html, slug, hoy):
    """Lee una noticia. Devuelve (datos, motivo_descarte): datos=None si no es un fichaje/renovación/cesión/salida claro."""
    titulo = E._meta(html, "og:title") or ""
    lineas = pm.lineas_de(html)
    if not titulo:
        titulo = next((l for l in lineas if len(l) > 15), "")
    titulo = re.sub(r"\s*\|\s*(?:RC\s*)?Celta\s*$", "", titulo).strip()
    if EXCLUIR.search(slug + " " + titulo):
        return None, "no es de fichajes (convocatoria, crónica, parte médico, otra categoría…)"
    bl = E.bloques_de(html)
    rx_fecha = r"RC\s*Celta\s*\d{1,2}[-/ ][A-Za-zñáéíóú]+[-/ ]\d{4}"
    ini = next((i for i, (_, t) in enumerate(bl) if re.search(rx_fecha, t)), None)
    cuerpo = []
    for etq, t in bl[(ini + 1) if ini is not None else 0:]:
        if E.FIN_TEXTO.match(t) or re.search(rx_fecha, t):
            break
        cuerpo.append((etq, t))
    parrafos = [E._limpia(t) for e, t in cuerpo if not e.startswith("h") and len(t) > 25]
    lead = " ".join(parrafos[:2])
    cierre_m = next((CIERRE.match(E._limpia(t)) for _, t in reversed(cuerpo[-3:]) if len(t) < 60 and CIERRE.match(E._limpia(t))), None)
    cierre = cierre_m.group(2) if cierre_m else None
    accion = _clasifica(titulo)
    if not accion and cierre_m:
        accion = next((a for k, a in CIERRE_ACCION.items() if cierre_m.group(1).lower().startswith(k)), None)
    if not accion:
        accion = _clasifica(lead[:350])
    if not accion:
        return None, "ni el titular ni el texto hablan de fichaje, renovación, cesión o salida"
    nombre, motivo = _nombre(titulo, lead[:350], cierre)
    if not nombre:
        return None, motivo
    publicada = None
    iso = E._meta(html, "article:published_time")
    if iso:
        try:
            publicada = datetime.date.fromisoformat(iso[:10])
        except ValueError:
            pass
    publicada = publicada or E._fecha_noticia(lineas)
    fortuna = bool(re.search(r"celta[\s-]+fortuna", titulo + " " + lead[:150] + " " + slug, re.I)) and not re.search(r"primer\s+equipo", titulo, re.I)
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚ¡¿0-9])", " ".join(parrafos)) if len(f.strip()) > 25]
    return {"tipo": "fichaje", "accion": accion, "nombre": nombre, "equipo": "fortuna" if fortuna else "celta", "titular": titulo,
            "noticia": slug, "publicada": publicada.isoformat() if publicada else None, "foto_url": E._meta(html, "og:image"),
            "resumen": E._corta(frases[0], 180) if frases else "", **_datos(titulo, parrafos)}, None


def bajar_foto(url, salida, nombre):
    """Descarga la foto principal de la noticia junto al JSON. Devuelve el nombre del archivo o None."""
    if not url or not url.startswith("http"):
        return None
    try:
        req = urllib.request.Request(url, headers={"user-agent": "Mozilla/5.0 (compatible; MarexadaCeleste/1.0)"})
        import red
        datos = red.abrir(req, timeout=25)
        if len(datos) < 5000:
            return None
        arch = f"fichaje_foto_{re.sub(r'[^a-z0-9]+', '-', _sin(nombre))[:50]}.jpg"
        from PIL import Image
        import io
        Image.open(io.BytesIO(datos)).convert("RGB").save(os.path.join(salida, arch), quality=92)
        return arch
    except Exception as e:
        print(f"aviso: no pude bajar la foto de {nombre}: {e}", file=sys.stderr)
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hoy", default=datetime.date.today().isoformat())
    ap.add_argument("--desde", default=None, help="carpeta con copias HTML (prueba sin internet)")
    ap.add_argument("--salida", default=os.path.join(BASE, "datos_reales"))
    ap.add_argument("--dias", type=int, default=2, help="solo noticias publicadas en los últimos N días")
    ap.add_argument("--max", type=int, default=3)
    a = ap.parse_args()
    hoy = datetime.date.fromisoformat(a.hoy)
    os.makedirs(a.salida, exist_ok=True)
    traza = []
    lista, respondieron = descubrir(a.desde, traza)
    candidatas = [(n, u) for n, u in lista if not EXCLUIR.search(n)]
    traza.append(f"candidatas por el nombre: {len(candidatas)} de {len(lista)} enlaces")
    noticias, control = [], []
    for slug, url in candidatas[:14]:                                        # las 14 más recientes que no son de otra cosa
        try:
            html = descargar(url, a.desde)
        except Exception as e:
            traza.append(f"noticia {slug}: {e}")
            continue
        d, motivo = articulo(html, slug, hoy)
        if not d:
            control.append({"noticia": slug, "decision": "DESCARTADA", "motivo": motivo})
            continue
        if not d["publicada"]:
            control.append({"noticia": slug, "nombre": d["nombre"], "decision": "DESCARTADA", "motivo": "no se sabe la fecha de la noticia"})
            continue
        dias = (hoy - datetime.date.fromisoformat(d["publicada"])).days
        if dias > a.dias:
            control.append({"noticia": slug, "nombre": d["nombre"], "decision": "DESCARTADA", "motivo": f"noticia de hace {dias} días (solo se avisa de las de los últimos {a.dias})"})
            continue
        control.append({"noticia": slug, "nombre": d["nombre"], "accion": d["accion"], "decision": "OK", "motivo": f"{d['accion']} de {d['nombre']} ({d['equipo']})"})
        noticias.append(d)
    if not respondieron and not noticias:
        with open(os.path.join(a.salida, "fichajes_DEBUG.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(traza) + "\n")
        sys.exit("ERROR fichajes: no consigo la lista de noticias del club (" + "; ".join(traza[-4:]) + ")")
    with open(os.path.join(a.salida, "control_fichajes.json"), "w", encoding="utf-8") as fh:
        json.dump(control, fh, ensure_ascii=False, indent=1)
    noticias.sort(key=lambda d: d["publicada"] or "", reverse=True)
    for viejo in os.listdir(a.salida):
        if re.fullmatch(r"fichajes_.+\.json", viejo) or re.fullmatch(r"fichaje_foto_.+\.jpg", viejo):
            os.remove(os.path.join(a.salida, viejo))
    for d in noticias[:a.max]:
        if not a.desde:
            d["foto"] = bajar_foto(d.get("foto_url"), a.salida, d["nombre"])
        with open(os.path.join(a.salida, f"fichajes_{d['noticia'][:60]}.json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
    print(f"fichajes: {len(noticias[:a.max])} noticia(s) ({'; '.join(traza[-3:])})")
    for d in noticias[:a.max]:
        print(f"  - {d['publicada']} {d['accion']}: {d['nombre']} ({d['noticia']})")


if __name__ == "__main__":
    main()
