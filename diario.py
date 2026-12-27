"""Marexada Celeste · programa diario de historias de Instagram (v63) — MODO REVISIÓN.

Cada día (lo ejecuta GitHub Actions, ver INSTALAR.md) este programa:
  1. lee las fuentes: noticias de rccelta.es (convocatorias y crónicas), calendario y resultados del Celta/Fortuna (ESPN/TheSportsDB), clasificaciones y AS Celtas Fem (besoccer);
  2. decide qué historias tocan hoy según el calendario semanal;
  3. genera las imágenes (1080x1920) en  salida/AAAA-MM-DD/  con un  resumen.md  (hora sugerida y texto para cada una);
  4. apunta lo generado en  estado/publicado.json  para no repetir nada;
  5. si hay Telegram configurado, te manda las historias al móvil para revisarlas y subirlas.
NO publica en Instagram: las subes tú tras revisarlas.

Uso:
    python diario.py                       (hoy, leyendo internet)
    python diario.py --offline --hoy 2026-11-08      (prueba sin internet con los datos de ejemplo de fixtures/)
Opciones: --forzar (ignora lo ya generado), --sin-estado (no actualiza estado/publicado.json), --sin-telegram.
"""
import caras
from entradas import PENA_DIAS_DESPUES              # v96: la peña cierra un día DESPUÉS que el club (se cambia en entradas.py)
import argparse
import hashlib
import datetime
import json
import os
import re
import shutil
import unicodedata
import subprocess
import sys
import urllib.parse
import urllib.request
import uuid
from zoneinfo import ZoneInfo

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
MADRID = ZoneInfo("Europe/Madrid")
ESTADO = os.path.join(BASE, "estado", "publicado.json")
CONSULTAS_WEB = os.path.join(BASE, "estado", "consultas_web.json")
# v68: freno por web. En modo RÁPIDO (que puede lanzarse cada 5 min) cada web «delicada» solo se consulta si pasaron N minutos desde la última vez.
# Las ejecuciones COMPLETAS (3 al día) consultan siempre. ESPN / TheSportsDB (APIs abiertas de datos) no llevan freno: son las que dan los goles.
FUENTE_HOST = {"noticias.py": "rccelta.es", "partemedico.py": "rccelta.es", "entradas.py": "rccelta.es", "fichajes.py": "rccelta.es", "besoccer.py": "besoccer.com", "futboleras.py": "futboleras.io", "baloncesto.py": "betexplorer.com"}
MIN_RAPIDO = {"rccelta.es": float(os.environ.get("MIN_RCCELTA", "60")),         # el club: como mucho 1 vez por hora
              "besoccer.com": float(os.environ.get("MIN_BESOCCER", "10")),      # webs que se leen como página (HTML): sin prisas
              "futboleras.io": float(os.environ.get("MIN_FUTBOLERAS", "60")),
              "betexplorer.com": float(os.environ.get("MIN_BETEXPLORER", "10"))}
AGENDA = os.path.join(BASE, "estado", "agenda.json")           # fechas de los partidos cercanos (la usa el modo rápido para saber si hay algo que vigilar)
RAPIDAS = {"calendario.py", "noticias.py", "resultados.py", "futboleras.py", "baloncesto.py", "besoccer.py", "directo.py", "alineacion.py"}     # fuentes del modo rápido: convocatorias y resultados
CLAVES_RAPIDAS = ("convocatoria-", "cronica-", "resultado-", "inicio-", "descanso-", "gol-", "alineacion-", "tarjeta-", "penalti-parado-")
HASHTAGS = "#RCCelta #Celta #MarexadaCeleste"
HIST_TEL = "623 785 395"        # WhatsApp de la peña (el mismo que CONTACTO_PENA en generar_historia.py)
DIAS_GL = ["luns", "martes", "mércores", "xoves", "venres", "sábado", "domingo"]


def dia_gl(f):
    """«mércores 25/11»"""
    return f"{DIAS_GL[f.weekday()]} {f.day:02d}/{f.month:02d}"


def cierre_pena(en):
    """Fecha en la que la peña cierra la gestión de la entrada de visitante (el cierre del club más PENA_DIAS_DESPUES días: es para quien no resulta
    seleccionado por el club), o None si el club no da plazo."""
    try:
        return datetime.datetime.fromisoformat(en["plazo_fin"]).date() + datetime.timedelta(days=PENA_DIAS_DESPUES) if en.get("plazo_fin") else None
    except (ValueError, TypeError):
        return None

RECORDATORIOS = {
    0: ["Noticia do día (mañá, de rccelta.es)"],
    1: ["Noticia do día (mañá, de rccelta.es)", "Celta Fortuna / cantera (tarde, de rccelta.es)"],
    2: ["Noticia do día (mañá, de rccelta.es)"],                  # Tesouros Celestes (as 3 historias do mércores, 19:00) saen soas
    3: ["Noticia do día (mañá, de rccelta.es)"],
    4: ["Convocatoria (tarde, cando a publique o club)"],
    5: ["Aniversarios ou goleadores (mañá)", "Contido de peña: viaxe, merchandising, socios (tarde)"],
    6: ["Entradas / abonos ou peña (mañá)", "Resumo da semana (tarde)"],
}


# ---------------------------------------------------------------- utilidades
def web_toca(rapido, ahora, ultima_iso, minutos):
    """True si toca consultar esa web. Completo: siempre. Rápido: solo si pasaron `minutos` desde la última consulta."""
    if not rapido or not ultima_iso:
        return True
    try:
        ultima = datetime.datetime.fromisoformat(ultima_iso)
    except ValueError:
        return True
    return (ahora - ultima) >= datetime.timedelta(minutes=minutos)


def cargar(ruta):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except (OSError, ValueError):
        return None


CREDITO_FOTOS = "📸 Fotos: Web oficial do RC Celta (@rccelta)"


def retocar_tras_generar(h):
    """v80: justo después de dibujar la imagen de una historia: si lleva caras de jugadores, el texto lleva el crédito de la web del club;
    y la mención a un jugador se coloca donde la imagen indica (si no indica nada, Instagram usa el sitio por defecto)."""
    import generar_historia as HIST
    if HIST.USO_FOTOS and CREDITO_FOTOS not in h["texto"]:
        h["texto"] += " " + CREDITO_FOTOS
    if h.get("etiquetas"):
        xy = HIST.ULTIMA_ETIQUETA
        h["etiquetas"] = [{"username": u, "x": xy[0], "y": xy[1]} if (xy and isinstance(u, str)) else u for u in h["etiquetas"]]


def fecha_de(d):
    try:
        return datetime.date.fromisoformat(d["_fecha"])
    except (KeyError, ValueError, TypeError):
        return None


# v62: fallos PASAJEROS de una web (502, 503, 504, tiempo agotado, «no responde»): no son un error del programa. Van aparte (LEVES),
# se muestran en el resumen pero no disparan por sí solos un mensaje de Telegram, y se reintentan solos en la siguiente ejecución.
TEMPORAL = re.compile(r"HTTP Error (?:408|429|5\d\d)|Bad Gateway|Service Unavailable|Gateway Time-?out|no responde|timed out|Temporary failure", re.I)
LEVES = []
RESULTADO_FUENTES = {}          # v103: etiqueta -> (ok, motivo) de esta ejecución, para vigilar las fuentes caídas
def correr(script, args, etiqueta, avisos):
    try:
        r = subprocess.run([sys.executable, os.path.join(BASE, script), *args], capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        avisos.append(f"{etiqueta}: tardó demasiado y se cortó")
        RESULTADO_FUENTES[etiqueta] = (False, "tardó demasiado y se cortó")
        return False
    if r.returncode != 0:
        ultima = ((r.stderr or r.stdout).strip().splitlines() or ["sin detalle"])[-1]
        if re.search(r"HTTP Error 403|bloquea las peticiones", ultima):
            web = FUENTE_HOST.get(script, "la web")          # v112: se nombra la web que de verdad ha rechazado la petición
            avisos.append(f"{etiqueta}: {web} ha rechazado la petición (HTTP 403 Forbidden); si se repite, está bloqueando al programa")
        elif TEMPORAL.search(ultima):
            codigo = re.search(r"HTTP Error (\d{3})", ultima)
            LEVES.append(f"{etiqueta}: la web no respondía ({'HTTP ' + codigo.group(1) if codigo else 'sin respuesta'}); se reintenta sola en la próxima ejecución")
        else:
            avisos.append(f"{etiqueta}: {ultima}")
    RESULTADO_FUENTES[etiqueta] = (r.returncode == 0, "" if r.returncode == 0 else ultima[:200])
    return r.returncode == 0


# ---------------------------------------------------------------- v103: aviso de fuente caída
# Cada fuente (rccelta.es, besoccer, futbolme, BetExplorer, FEB, ESPN...) puede fallar de vez en cuando: eso ya sale en el resumen como
# «fallo pasajero». Lo que interesa es enterarse cuando una fuente lleva un buen rato caída, porque sus historias dejan de salir.
# Regla: si una fuente falla FUENTE_FALLOS veces SEGUIDAS y lleva al menos FUENTE_MINUTOS caída, llega UN solo aviso por Telegram.
# Cuando vuelve a funcionar, llega otro: «✅ vuelve a funcionar». Entre medias, silencio (no un aviso en cada ejecución).
VIGILANCIA_FUENTES = os.path.join(BASE, "estado", "fuentes.json")
FUENTE_FALLOS = int(os.environ.get("FUENTE_FALLOS") or "3")
FUENTE_MINUTOS = int(os.environ.get("FUENTE_MINUTOS") or "60")


def _duracion(minutos):
    h, m = divmod(int(minutos), 60)
    if h >= 24:
        return f"{h // 24} d {h % 24} h"
    return f"{h} h {m:02d} min" if h else f"{m} min"


def vigilar_fuentes(resultados, ahora=None):
    """Actualiza estado/fuentes.json con el resultado de esta ejecución y devuelve los mensajes que hay que mandar por Telegram."""
    ahora = ahora or datetime.datetime.now(MADRID)
    reg = cargar(VIGILANCIA_FUENTES) or {}
    mensajes = []
    for etq, (ok, motivo) in resultados.items():
        r = reg.get(etq) or {}
        if ok:
            if r.get("avisado"):
                desde = datetime.datetime.fromisoformat(r["desde"])
                mensajes.append(f"✅ Vuelve a funcionar: {etq} (estuvo caída {_duracion((ahora - desde).total_seconds() / 60)}). "
                                f"Sus historias vuelven a salir solas.")
            reg.pop(etq, None)
            continue
        if not r:
            r = {"desde": ahora.isoformat(timespec="minutes"), "fallos": 0, "avisado": False}
        r["fallos"] += 1
        r["motivo"] = motivo
        minutos = (ahora - datetime.datetime.fromisoformat(r["desde"])).total_seconds() / 60
        if not r["avisado"] and r["fallos"] >= FUENTE_FALLOS and minutos >= FUENTE_MINUTOS:
            desde = datetime.datetime.fromisoformat(r["desde"])
            mensajes.append(f"⚠️ Fuente caída: {etq}. Lleva {r['fallos']} revisiones seguidas fallando "
                            f"(desde el {desde.strftime('%d/%m a las %H:%M')}). Mientras siga así, sus historias no saldrán.\n"
                            f"Último error: {motivo or 'sin detalle'}\nTe aviso cuando vuelva a funcionar.")
            r["avisado"] = True
        reg[etq] = r
    os.makedirs(os.path.dirname(VIGILANCIA_FUENTES), exist_ok=True)
    json.dump(reg, open(VIGILANCIA_FUENTES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return mensajes


def telegram_texto(texto):
    """Mensaje de texto suelto al chat de siempre. Devuelve True si salió."""
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return False
    try:
        datos = urllib.parse.urlencode({"chat_id": chat, "text": texto[:4000]}).encode()
        urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=datos), timeout=30).read()
        return True
    except Exception as e:
        print(f"aviso: Telegram: {e}", file=sys.stderr)
        return False


# ---------------------------------------------------------------- v108: aviso «Faite socio» cada 15 días (5 estilos que rotan)
FAITE_SOCIO_ESTADO = os.path.join(BASE, "estado", "faite_socio.json")
FAITE_SOCIO_DIAS = int(os.environ.get("FAITE_SOCIO_DIAS") or "15")


def preparar_faite_socio(datos, d_datos, hoy, sin_estado):
    """Si toca (han pasado FAITE_SOCIO_DIAS días desde el último aviso, o es el primero), crea faite_socio.json en la carpeta de datos con el
    estilo que corresponde (rota entre los 5). El motor lo guarda en estado/faite_socio.json cuando sale. FAITE_SOCIO_DIAS=0 lo apaga."""
    if FAITE_SOCIO_DIAS <= 0:
        return None
    st = {} if sin_estado else (cargar(FAITE_SOCIO_ESTADO) or {})
    ultima = None
    try:
        ultima = datetime.date.fromisoformat(st.get("ultima", ""))
    except ValueError:
        pass
    if ultima is not None and (hoy - ultima).days < FAITE_SOCIO_DIAS:
        return None
    n = int(st.get("n") or 0)
    dato = {"tipo": "faitesocio", "estilo": n, "hoy": hoy.isoformat(), "n": n}
    os.makedirs(d_datos, exist_ok=True)
    json.dump(dato, open(os.path.join(d_datos, "faite_socio.json"), "w", encoding="utf-8"), ensure_ascii=False)
    datos["faite_socio.json"] = dato
    return dato


def hay_partido_cerca(hoy):
    """Modo rápido: ¿hay un partido del Celta, del Fortuna o del AS Celtas ayer, hoy o en los próximos 2 días? Sin agenda guardada, sí."""
    ag = cargar(AGENDA)
    if not ag or not ag.get("partidos"):
        return True
    for p in ag["partidos"]:
        try:
            if -1 <= (datetime.date.fromisoformat(p["fecha"]) - hoy).days <= 2:
                return True
        except (KeyError, ValueError):
            continue
    return False


def guardar_agenda(datos, hoy):
    """Recuerda las fechas de los próximos partidos y de los últimos resultados (3 días atrás) para que el modo rápido sepa cuándo vigilar."""
    viejas = (cargar(AGENDA) or {}).get("partidos", [])
    nuevas = {(p["equipo"], p["fecha"]): p.get("hora") for p in viejas if p.get("fecha") and (hoy - datetime.date.fromisoformat(p["fecha"])).days <= 3}
    for nombre in ("celta", "fortuna", "as_celtas_fem", "baloncesto_fem"):
        for pref in ("proximo", "resultado"):
            d = datos.get(f"{pref}_{nombre}.json")
            f = fecha_de(d)
            if f:
                h = re.search(r"(\d{1,2}:\d{2})", (d or {}).get("fecha_hora") or "") if pref == "proximo" else None
                clave = (nombre, f.isoformat())
                nuevas[clave] = h.group(1) if h else nuevas.get(clave)          # v50: se recuerda la hora de inicio para no dar «final» antes de tiempo
    os.makedirs(os.path.dirname(AGENDA), exist_ok=True)
    json.dump({"actualizada": hoy.isoformat(), "partidos": [{"equipo": e, "fecha": f, "hora": h} for (e, f), h in sorted(nuevas.items())]},
              open(AGENDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def partido_acabado(nombre, f):
    """v50: ¿puede haber terminado ya el partido? Si es de hoy y conocemos la hora de inicio, no se da por terminado hasta 115 min después
    (así un marcador en directo, p. ej. 0-0 al empezar, nunca sale como «RESULTADO FINAL»). Sin hora conocida, se asume que sí."""
    ahora = datetime.datetime.now(MADRID)
    if f != ahora.date():
        return True
    for p in (cargar(AGENDA) or {}).get("partidos", []):
        if p.get("equipo") == nombre.replace("-", "_") and p.get("fecha") == f.isoformat() and p.get("hora"):
            hh, mm = (int(x) for x in p["hora"].split(":"))
            return ahora >= ahora.replace(hour=hh, minute=mm, second=0, microsecond=0) + datetime.timedelta(minutes=115)
    return True


def fecha_partido(c, hoy):
    """Fecha del partido de una convocatoria a partir de su texto «Ven 13/11 · 21:00» (el año se deduce: el más cercano a hoy)."""
    m = re.search(r"(\d{1,2})/(\d{1,2})", (c or {}).get("fecha_hora") or "")
    if not m:
        return None
    for anio in (hoy.year, hoy.year + 1, hoy.year - 1):
        try:
            f = datetime.date(anio, int(m.group(2)), int(m.group(1)))
        except ValueError:
            continue
        if abs((f - hoy).days) <= 40:
            return f
    return None


def hora_madrid():
    return datetime.datetime.now(MADRID).hour


def nombre_lado(d, lado):
    import generar_historia as H
    return H.nombre(d, lado)


def hora_previa(d):
    m = re.search(r"(\d{1,2}):(\d{2})", d.get("fecha_hora", ""))
    if not m:
        return None
    return f"{(int(m.group(1)) - d.get('horas_antes', 2)) % 24:02d}:{m.group(2)}"


def etiquetas(nombre):
    if nombre == "baloncesto-fem":
        return "#CeltaBaloncesto #CeltaFemxaZorka #MarexadaCeleste"
    return "#ASCeltas #MarexadaCeleste" if nombre == "as-celtas-fem" else HASHTAGS


# ---------------------------------------------------------------- qué toca hoy

# ---------------------------------------------------------------- control de actualidad (obligatorio antes de generar una imagen)
MAX_DIAS_NOTICIA = 2
CONTROLADOS = {"entradas", "partemedico", "cumpleanos", "pronostico"}                 # historias basadas en noticias o datos que pueden quedarse viejos
RELATIVOS = re.compile(r"\b(hoy|hoxe|ma[ñn][aá]n?a|ma[ñn]á|ayer|onte|ahora mismo|[uú]ltimas? horas?|esta (?:tarde|noche|semana)|este fin de semana|"
                       r"en breve|dende hoxe|desde hoy)\b", re.I)


def control_actualidad(h, jd, datos, hoy):
    """Comprueba antes de generar la imagen: 1) fecha de la noticia, 2) fecha del acontecimiento (partido), 3) que se haya vuelto a
    consultar la fuente oficial en esta misma ejecución, 4) que el texto no use «hoy», «mañana»... sin corresponder.
    Devuelve (ok, resumen_para_el_control)."""
    pub = jd.get("publicada")
    evento = (jd.get("partido_fecha_hora") or "")[:10] or None
    info = (f"noticia {pub[8:10] + '/' + pub[5:7] if pub else '—'} · partido {evento[8:10] + '/' + evento[5:7] if evento else '—'}"
            if (pub or evento) else "dato de estado (sin fecha de noticia)")
    plazo_vigente = bool(jd.get("plazo_fin")) and datetime.date.fromisoformat(jd["plazo_fin"][:10]) >= hoy                 # v88: pre-reserva de entradas de visitante todavía abierta
    if pub and (hoy - datetime.date.fromisoformat(pub)).days > MAX_DIAS_NOTICIA and not plazo_vigente:
        return False, f"{info} → DESCARTADA: noticia de hace {(hoy - datetime.date.fromisoformat(pub)).days} días"
    if jd.get("tipo") == "entradas":
        if not evento:                                           # sin fecha en la noticia: se contrasta con el calendario oficial
            rival = {jd.get("local"), jd.get("visitante")} - {"celta-vigo", None}
            for f in ("proximo_celta.json", "proximo_fortuna.json"):
                p = datos.get(f)
                if p and rival and rival & {p.get("local"), p.get("visitante")}:
                    evento = p.get("_fecha")
                    jd["partido_fecha_hora"] = jd.get("partido_fecha_hora") or None
        if not evento:
            return False, f"{info} → DESCARTADA: no puedo confirmar la fecha del partido"
        if datetime.date.fromisoformat(evento) < hoy:
            return False, f"{info} → DESCARTADA: el partido ya se jugó ({evento})"
        try:                                                     # (la ejecución corre en hora UTC y «hoy» es la fecha de Madrid: se admite 1 día)
            ok_ver = abs((hoy - datetime.date.fromisoformat((jd.get("verificada") or "")[:10])).days) <= 1
        except ValueError:
            ok_ver = False
        if not ok_ver:
            return False, f"{info} → DESCARTADA: la fuente oficial no se ha vuelto a consultar hoy"
    textos = [h["texto"]] + [str(x) for x in jd.get("puntos", [])] + [jd.get("intro", "")]
    for t in textos:
        m = RELATIVOS.search(t or "")
        if m and not (pub == hoy.isoformat()):
            return False, f"{info} → DESCARTADA: lenguaje temporal sin fecha real («{m.group(0)}»)"
    return True, f"{info} → OK" + (f" (verificada {jd['verificada'][11:16]})" if jd.get("verificada") else "")


def crear_aviso_pena(datos, hoy, d_datos):
    """v98: una sola imagen de entradas de VISITANTE (la del club, con sus datos y escudos). Si la noticia da plazo, se apunta en ella la fecha hasta la que la peña
    gestiona la entrada de quien no resulta seleccionado por el club (cierre del club + PENA_DIAS_DESPUES días) y sale el bloque «Se non che toca polo club,
    ponte en contacto connosco». v94: el día que remata la pre-reserva del club, el recordatorio lleva el bloque «ÚLTIMAS HORAS» con la hora de cierre."""
    for fichero in sorted(f for f in list(datos) if re.fullmatch(r"entradas_.+\.json", f)):
        en = datos[fichero]
        if not en or not en.get("nombre") or not en.get("visitantes"):
            continue
        fp = cierre_pena(en)
        if fp is not None and fp >= hoy:
            en["plazo_pena"] = fp.isoformat()
            with open(os.path.join(d_datos, fichero), "w", encoding="utf-8") as fh:
                json.dump(en, fh, ensure_ascii=False, indent=1)
        if en.get("plazo_fin"):
            try:
                if datetime.datetime.fromisoformat(en["plazo_fin"]).date() == hoy:
                    cu = "ultimas_" + fichero[len("entradas_"):]
                    u = {**en, "ultimas": True}
                    with open(os.path.join(d_datos, cu), "w", encoding="utf-8") as fh:
                        json.dump(u, fh, ensure_ascii=False, indent=1)
                    datos[cu] = u
            except ValueError:
                pass


def crear_pronostico(datos, hoy, d_datos):
    """Pronóstico da peña: los viernes, del próximo partido del Celta si se juega de viernes a lunes. Crea pronostico_celta.json a partir del
    calendario oficial (así la fecha del partido es la del calendario, nunca una frase suelta)."""
    p = datos.get("proximo_celta.json")
    f = fecha_de(p) if p else None
    if hoy.weekday() != 4 or not p or not f or not (0 <= (f - hoy).days <= 3):
        return
    hora = re.search(r"(\d{1,2}:\d{2})", p.get("fecha_hora") or "")
    pr = {**p, "tipo": "pronostico", "partido_fecha_hora": f"{f.isoformat()}T{hora.group(1) if hora else '00:00'}"}
    with open(os.path.join(d_datos, "pronostico_celta.json"), "w", encoding="utf-8") as fh:
        json.dump(pr, fh, ensure_ascii=False, indent=1)
    datos["pronostico_celta.json"] = pr


def crear_historia(datos, hoy, d_datos, avisos, offline=False, rapido=False):
    """v63: «ESTA SEMANA NA HISTORIA CELESTE». Los miércoles: portada + una historia por cada partido histórico del Celta que cumple años esta
    semana (lo busca solo historia.py en ESPN, más las de efemerides.json marcadas como revisadas). El resto de días, y solo en las ejecuciones
    completas, va descargando y guardando en caché las temporadas pasadas para que el miércoles ya esté todo listo."""
    if rapido:
        return
    import almanaque                                               # v67: las historias de los miércoles vienen del Excel (assets/almanaque.json)
    try:
        todas = almanaque.cargar()
    except Exception as e:
        todas = []
        avisos.append(f"Tesouros Celestes: no se pudo leer assets/almanaque.json ({e})")
    if hoy.weekday() == 2:
        e = almanaque.entrada(hoy, todas)
        if e:
            for h in almanaque.historias(e):
                nombre_f = f"almanaque_{h['pantalla']}.json"
                with open(os.path.join(d_datos, nombre_f), "w", encoding="utf-8") as fh:
                    json.dump(h, fh, ensure_ascii=False, indent=1)
                datos[nombre_f] = h
            return
    else:
        proximo = hoy + datetime.timedelta(days=(2 - hoy.weekday()) % 7)
        if almanaque.entrada(proximo, todas):
            return                                                 # el próximo miércoles ya está en el almanaque: no hace falta calentar la caché de ESPN
    import historia
    desde = os.path.join(BASE, "fixtures", "espn_historia_EJEMPLO.json") if offline else None
    if hoy.weekday() != 2:
        if not offline:
            try:
                historia.partidos(hoy, None, [])
            except Exception as e:
                print(f"aviso: historia (calentar caché): {e}", file=sys.stderr)
        return
    try:
        ps, cov = historia.elegir(hoy, desde, avisos)
    except Exception as e:
        avisos.append(f"Historia: {e}")
        return
    if not ps:
        return
    for nombre_f, d in [("historia_portada_hoy.json", cov)] + [(f"historia_partido_{i}.json", x) for i, x in enumerate(ps, 1)]:
        with open(os.path.join(d_datos, nombre_f), "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
        datos[nombre_f] = d


def plan(hoy, datos, avisos):
    """Devuelve una lista de historias: clave (para no repetir), fichero de datos, momento, hora sugerida y texto."""
    wd = hoy.weekday()
    out = []

    def add(clave, fichero, momento, hora, texto):
        out.append({"clave": clave, "fichero": fichero, "momento": momento, "hora": hora, "texto": texto})
        return out[-1]

    previa = datos.get("previa_hoy.json")
    if previa:
        hp = hora_previa(previa)
        add(f"previa-{previa['fecha_hora']}", "previa_hoy.json", "previa", "primeira hora da mañá",
            f"Hoxe hai previa na nosa sede, a Cafetería Kiev, ás {hp} h! Veña tomar algo antes do "
            f"{nombre_lado(previa, 'local')} - {nombre_lado(previa, 'visitante')} 🍻 {HASHTAGS}")

    for nombre, fichero in (("celta", "proximo_celta.json"), ("fortuna", "proximo_fortuna.json"), ("as-celtas-fem", "proximo_as_celtas_fem.json"), ("baloncesto-fem", "proximo_baloncesto_fem.json")):
        d = datos.get(fichero)
        f = fecha_de(d)
        if not d or not f or not (0 <= (f - hoy).days <= 1):
            continue
        if nombre == "celta" and previa and f == hoy:
            continue                                   # el día del partido en casa ya sale la previa
        cuando = "Hoxe" if f == hoy else "Mañá"
        clave_prox = f"proximo-{nombre}-{d['fecha_hora']}"
        if f == hoy:
            # v55: el aviso del día del partido es una publicación propia (antes compartía clave con el de «Mañá» y, si ya había salido el día anterior, hoy no salía nada)
            clave_prox = f"proximo-{nombre}-hoxe-{d['fecha_hora']}"
            hh = re.search(r"(\d{1,2}):(\d{2})", d["fecha_hora"] or "")
            ahora_m = datetime.datetime.now(MADRID)
            if hh and ahora_m.date() == hoy and ahora_m >= ahora_m.replace(hour=int(hh.group(1)), minute=int(hh.group(2)), second=0, microsecond=0):
                continue                               # el partido ya ha empezado: ya no tiene sentido «Hoxe xogamos»
        add(clave_prox, fichero, "mañana", "10:00",
            f"{cuando} xogamos! {nombre_lado(d, 'local')} - {nombre_lado(d, 'visitante')}, {d['fecha_hora']}. Forza! 💙 {etiquetas(nombre)}")

    pr = datos.get("pronostico_celta.json")                       # viernes: pronóstico da peña (el resultado lo pone la gente con la enquisa)
    if pr and pr.get("_fecha"):
        loc, vis = nombre_lado(pr, "local"), nombre_lado(pr, "visitante")
        add(f"pronostico-{pr['_fecha']}", "pronostico_celta.json", "mañana", "10:00",
            f"🔮 PRONÓSTICO DA PEÑA: {loc} - {vis} ({pr['fecha_hora']}). Cal será o resultado? Vota na enquisa (pegatina de ligazón no oco de abaixo): "
            f"1 ({loc}) · X (empate) · 2 ({vis}) 💙 {etiquetas('celta')}")

    for i in (1, 2, 3):                                           # v67: miércoles, Almanaque Celta: gancho, datos y cierre (a las 19:00, 19:02 y 19:04)
        ah = datos.get(f"almanaque_{i}.json")
        if not ah:
            break
        add(f"almanaque-{ah['_fecha']}-{i}", f"almanaque_{i}.json", "tarde", f"19:{(i - 1) * 2:02d}",
            f"TESOUROS CELESTES ({i}/3): {ah['titular']} 💙 {HASHTAGS}")

    cov = datos.get("historia_portada_hoy.json")                  # v63: miércoles, «Esta semana na historia celeste»: portada y después un partido por historia
    if cov:
        add(f"historia-portada-{hoy.isoformat()}", "historia_portada_hoy.json", "tarde", "19:00",
            f"ESTA SEMANA NA HISTORIA CELESTE: {cov['tema'].capitalize()}. Desliza para ver os partidos 💙 {HASHTAGS}")
        for i in range(1, 6):
            hp = datos.get(f"historia_partido_{i}.json")
            if not hp:
                break
            nl, nv = nombre_lado(hp, "local"), nombre_lado(hp, "visitante")
            n = hp["titulo"].split()[1]
            add(f"historia-{hp['_fecha']}-{re.sub(r'[^a-z0-9]+', '-', (nl + '-' + nv).lower()).strip('-')}", f"historia_partido_{i}.json", "tarde", f"19:{i * 2:02d}",
                f"Hai {n} {'ano' if hp['titulo'].endswith('ANO') else 'anos'}: {nl} {hp['goles_local']} - {hp['goles_visitante']} {nv} ({hp.get('competicion_texto', '')}). 💙 {HASHTAGS}")

    def corto(d):
        return re.sub(r"[^a-z0-9]+", "-", (d.get("_url") or "").rstrip("/").split("/")[-1].lower())[:60]

    con_cronica = set()
    for nombre in ("celta", "fortuna"):
        c = datos.get(f"convocatoria_{nombre}.json")
        f = fecha_de(c)
        fp = fecha_partido(c, hoy)
        # vale si la noticia es de hoy o ayer; si no se sabe su fecha, si el partido es hoy, mañana o pasado mañana
        vigente = (f is not None and 0 <= (hoy - f).days <= 1) or (f is None and fp is not None and 0 <= (fp - hoy).days <= 2)
        if c and f is None and fp is None:
            avisos.append(f"Convocatoria {nombre}: sin fecha de noticia ni de partido; no se publica")
        if c and vigente:
            add(f"convocatoria-{nombre}-{corto(c)}", f"convocatoria_{nombre}.json", "tarde", "cando a publica o club (ou a tarde)",
                f"Convocatoria: {nombre_lado(c, 'local')} - {nombre_lado(c, 'visitante')}, {c['fecha_hora']}. Estes son os convocados! 💙 {etiquetas(nombre)}")
        k = datos.get(f"cronica_{nombre}.json")
        f = fecha_de(k)
        if k and f is None:
            avisos.append(f"Crónica {nombre}: no se conoce su fecha; no se publica (el resultado sale igual por el calendario)")
        if k and f and 0 <= (hoy - f).days <= 1:
            con_cronica.add(nombre)
            add(f"cronica-{nombre}-{corto(k)}", f"cronica_{nombre}.json", "resultado", "xusto ao rematar o partido",
                f"Final: {nombre_lado(k, 'local')} {k['goles_local']} - {k['goles_visitante']} {nombre_lado(k, 'visitante')}. 💙 {etiquetas(nombre)}"
                " (Versión con goleadores: se xa subiches a do marcador, substitúea.)")

    for nombre, fichero in (("celta", "resultado_celta.json"), ("fortuna", "resultado_fortuna.json"), ("as-celtas-fem", "resultado_as_celtas_fem.json"), ("baloncesto-fem", "resultado_baloncesto_fem.json")):
        r = datos.get(fichero)
        f = fecha_de(r)
        if not r or not f or not (0 <= (hoy - f).days <= 1) or nombre in con_cronica:
            continue
        if nombre in ("as-celtas-fem", "baloncesto-fem") and not partido_acabado(nombre, f):
            continue                                   # marcador en directo, todavía no es el final                                   # si ya hay crónica (con goleadores) no se saca la del marcador
        cierre = {"as-celtas-fem": "Orgullosas do AS Celtas!", "baloncesto-fem": "Forza Celta Femxa Zorka! 🏀"}.get(nombre, "Forza Celta!")
        con_gol = bool(r.get("goleadores_local") or r.get("goleadores_visitante"))     # v42: si más tarde aparecen los goleadores, sale otra historia (clave distinta) para sustituir la primera
        aviso_gol = " (Versión con goleadores: se xa subiches a do marcador, substitúea.)" if con_gol else ""
        add(f"resultado-{nombre}-{r['fecha_hora']}-{r['goles_local']}-{r['goles_visitante']}" + ("-g" if con_gol else ""), fichero, "resultado", "xusto ao rematar o partido",
            f"Final: {nombre_lado(r, 'local')} {r['goles_local']} - {r['goles_visitante']} {nombre_lado(r, 'visitante')}. {cierre} 💙 {etiquetas(nombre)}{aviso_gol}")

    for eq_al, quien_al in (("celta", "Celta"), ("fortuna", "Celta Fortuna")):        # v85/v86: once antes del partido (ESPN), por posiciones y con caras
        al = datos.get(f"alineacion_{eq_al}.json")
        if al and al.get("grupos") and al.get("_fecha") == hoy.isoformat():
            add(f"alineacion-{eq_al}-{al['_fecha']}-{al['_id']}", f"alineacion_{eq_al}.json", "resultado", "xusto agora (antes do partido)",
                f"Aliñación! 📋 O once do {quien_al} para o partido: {nombre_lado(al, 'local')} - {nombre_lado(al, 'visitante')}. Forza {quien_al}! 💙 {HASHTAGS}")
    for nombre, quien in (("celta", "Celta"), ("fortuna", "Celta Fortuna")):          # v53: directo del Celta y del Celta Fortuna: inicio y descanso
        dv = datos.get(f"directo_{nombre}_inicio.json")
        if dv:
            add(f"inicio-{nombre}-{dv['_fecha']}-{dv['_id']}", f"directo_{nombre}_inicio.json", "resultado", "xusto ao comezar o partido",
                f"Comeza o partido! {nombre_lado(dv, 'local')} - {nombre_lado(dv, 'visitante')}. Forza {quien}! 💙 {HASHTAGS}")
        dd = datos.get(f"directo_{nombre}_descanso.json")
        if dd:
            add(f"descanso-{nombre}-{dd['_fecha']}-{dd['_id']}", f"directo_{nombre}_descanso.json", "resultado", "no descanso",
                f"Descanso! {nombre_lado(dd, 'local')} {dd['goles_local']} - {dd['goles_visitante']} {nombre_lado(dd, 'visitante')}. Forza {quien}! 💙 {HASHTAGS}")
    for eq, equipo_txt in (("celta", "Celta"), ("fortuna", "Celta Fortuna")):        # v86: goles, expulsiones y penaltis parados en directo, del Celta y del Celta Fortuna
        tags = HASHTAGS if eq == "celta" else etiquetas(eq)
        for fichero in sorted(f for f in datos if re.fullmatch(rf"directo_{eq}_gol_\d+\.json", f)):         # un «GOOOOOOL!» por cada gol del equipo (los del rival no se publican)
            g = datos[fichero]
            if not g or not g.get("goleador"):
                continue
            quien = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", g["goleador"]).encode("ascii", "ignore").decode().lower()).strip("-")
            extra = {"penalti": " (de penalti)", "propia": " (en propia porta)"}.get(g.get("modo"), "")
            add(f"gol-{eq}-{g['_fecha']}-{g['_id']}-{g['_n']}-{g['goles_local']}-{g['goles_visitante']}-{quien}", fichero, "resultado", "xusto agora (en directo)",
                f"GOOOOOOL! ⚽ {g['goleador']}{extra} ({g['minuto']}). {nombre_lado(g, 'local')} {g['goles_local']} - {g['goles_visitante']} {nombre_lado(g, 'visitante')}. Forza {equipo_txt}! 💙 {tags}")
        # v84: expulsiones (roja directa / doble amarilla, de cualquier equipo) y penaltis que para el equipo, en directo
        for fichero in sorted(f for f in datos if re.fullmatch(rf"directo_{eq}_tarjeta_\d+\.json", f)):
            t = datos[fichero]
            if not t or not t.get("goleador"):
                continue
            quien = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t["goleador"]).encode("ascii", "ignore").decode().lower()).strip("-")
            marcador = f"{nombre_lado(t, 'local')} {t['goles_local']} - {t['goles_visitante']} {nombre_lado(t, 'visitante')}"
            donde = f" ({t['equipo']})" if t.get("equipo") else ""
            if t.get("clase") == "doble":
                texto = f"🟨🟥 Dobre amarela e expulsión de {t['goleador']}{donde} no minuto {t['minuto'].rstrip(chr(39))}. {marcador}. {tags}"
            else:
                texto = f"🟥 Tarxeta vermella directa para {t['goleador']}{donde} no minuto {t['minuto'].rstrip(chr(39))}. {marcador}. {tags}"
            add(f"tarjeta-{eq}-{t['_fecha']}-{t['_id']}-{quien}-{t.get('clase', 'roja')}", fichero, "resultado", "xusto agora (en directo)", texto)
        for fichero in sorted(f for f in datos if re.fullmatch(rf"directo_{eq}_penalti_\d+\.json", f)):
            t = datos[fichero]
            if not t or not t.get("minuto"):
                continue
            marcador = f"{nombre_lado(t, 'local')} {t['goles_local']} - {t['goles_visitante']} {nombre_lado(t, 'visitante')}"
            quien_para = f"{t['portero']} detén" if t.get("portero") else f"O {equipo_txt} detén"
            de_quen = f" o penalti de {t['lanzador']} ({t['rival']})" if t.get("lanzador") else " un penalti"
            add(f"penalti-parado-{eq}-{t['_fecha']}-{t['_id']}-{re.sub(r'[^0-9]+', '', t['minuto'])}", fichero, "resultado", "xusto agora (en directo)",
                f"🧤 PENALTI PARADO! {quien_para}{de_quen} no minuto {t['minuto'].rstrip(chr(39))}. {marcador}. Forza {equipo_txt}! 💙 {tags}")

    tabla = {0: ("clasificacion_celta_laliga.json", "laliga", "LaLiga"), 1: ("clasificacion_celta_fortuna.json", "fortuna", "LaLiga Hypermotion (Celta Fortuna)"),
             3: ("clasificacion_as_celtas_fem.json", "as-celtas-fem", "Segunda Federación Femenina (AS Celtas)")}.get(wd)
    if tabla:
        d = datos.get(tabla[0])
        if d:
            add(f"clasificacion-{tabla[1]}-{d['jornada']}", tabla[0], "tarde", "19:00",
                f"Así está a clasificación de {tabla[2]} tras a {d['jornada'].lower()}. 💙 {etiquetas(tabla[1])}")
    # v87: clasificación de la Liga Femenina Endesa (Celta Femxa Zorka), de la web de la Federación: los LUNES a las 13:00 (hora que no usa ninguna otra historia),
    # cuando ya ha terminado la jornada del fin de semana. Una sola vez por jornada (la clave lleva la jornada).
    cb = datos.get("clasificacion_baloncesto_fem.json")
    fecha_cb = fecha_de(cb) if cb else None
    if cb and fecha_cb and wd == 0 and 0 <= (hoy - fecha_cb).days <= 6 and cb.get("filas"):
        mio = next((f for f in cb["filas"] if f.get("nombre") == cb.get("destacado")), None)
        donde = f" O Celta Femxa Zorka é {mio['pos']}º con {mio['pts']} puntos." if mio else ""
        add(f"clasificacion-baloncesto-fem-{cb['jornada']}", "clasificacion_baloncesto_fem.json", "mañana", "13:00",
            f"Así está a clasificación da Liga Femenina Endesa tras a {cb['jornada'].lower()}.{donde} 🏀 💙 {etiquetas('baloncesto-fem')}")
    # Parte médico: sale una historia cuando el parte cambia (entra o sale alguien, o cambia un diagnóstico).
    if datos.get("faite_socio.json"):                                                              # v108: aviso «Faite socio» (cada 15 días)
        fs = datos["faite_socio.json"]
        add(f"faite-socio-{fs.get('hoy')}", "faite_socio.json", "tarde", "19:00",
            "💙 Aínda non es da peña? Faite socio da Marexada Celeste: escríbenos por MD ou mira como facelo na nosa web, marexadaceleste.com " + HASHTAGS)
    for fichero in sorted(f for f in datos if re.fullmatch(r"fichajes_.+\.json", f)):          # v107: fichajes, renovaciones, cesiones y salidas
        d = datos[fichero] or {}
        if d.get("tipo") != "fichaje" or not d.get("nombre"):
            continue
        club = "Celta Fortuna" if d.get("equipo") == "fortuna" else "Celta"
        nom, pila = d["nombre"], d["nombre"].split()[0]
        acc, dest = d.get("accion"), d.get("destino")
        if acc == "fichaje":
            txt = f"🔵 {nom} é novo xogador do {club}! Benvido, {pila}! 💙" + (f" Chega procedente do {d['procedencia']}." if d.get("procedencia") else "")
        elif acc == "renovacion":
            txt = f"✍️ {nom} renova co {club}" + (f" ata {d['contrato_hasta']}" if d.get("contrato_hasta") else "") + "! 💪 Seguimos contigo, " + pila + " 💙"
        elif acc == "cesion":
            txt = f"🔁 {nom} xogará cedido" + (f" no {dest}" if dest else "") + ". Moita sorte, " + pila + "! 💙"
        else:
            txt = f"👋 Grazas, {nom}!" + (f" Moita sorte no {dest}." if dest else " Moita sorte na túa nova etapa.") + " Sempre serás celeste 💙"
        add(f"fichaje-{d.get('noticia')}-{acc}", fichero, "tarde", "cando o publique o club (ou a tarde)", f"{txt} {etiquetas(d.get('equipo') or 'celta')}")
        if not caras.buscar(nom, plantilla=True):
            avisos.append(f"Fichaxe {nom}: falta a cara recortada (subir assets/caras/{caras._slug(nom)}.webp); a historia sae con "
                          f"{'a foto da noticia' if d.get('foto') else 'o escudo'}")

    for nombre in ("celta", "fortuna"):
        dec = None if DECISIONES_PARTE is None else DECISIONES_PARTE.get(nombre, {"modo": None})
        if dec is not None and dec["modo"] is None:
            continue                                                  # v105: el club solo lo volvió a publicar, sin novedades
        if dec is not None and dec["modo"] == "altas":                # v105: lo único nuevo son altas -> una historia por jugador
            quien = "do Celta Fortuna" if nombre == "fortuna" else "do Celta"
            for fa in dec["altas"]:
                al = datos.get(fa) or {}
                add(f"alta-{nombre}-{fa[:-5].split('_', 2)[-1]}-{al.get('hoy')}", fa, "tarde", "cando o publique o club (ou a tarde)",
                    f"✅ {al.get('nombre')} recibe a alta médica {quien}! De volta! 💪 Que ganas de velo de novo no campo 💙 {etiquetas(nombre)}")
            continue
        for fichero in sorted(f for f in datos if re.fullmatch(rf"partemedico_{nombre}(_\d+)?\.json", f)):
            pm = datos[fichero]
            if not pm or not pm.get("firma"):
                continue
            pag = pm.get("pagina") or "1/1"
            quien = "do Celta Fortuna" if nombre == "fortuna" else "do Celta"
            n = pm.get("n_total", len(pm.get("lesionados", []))) - pm.get("n_alta", 0)          # v101: los que ya tienen el alta no cuentan como baixas
            nombres = ", ".join(x["nombre"] for x in pm["lesionados"] if not x.get("alta"))
            altas = [x["nombre"] for x in pm["lesionados"] if x.get("alta")]
            if n:
                txt = f"Parte médico {quien}: {n} {'xogador' if n == 1 else 'xogadores'} en baixa." + (f" {nombres}." if nombres else "")
            else:
                txt = f"Parte médico {quien}: sen baixas por lesión!"
            if altas:
                txt += f" ✅ {'Recibe a alta' if len(altas) == 1 else 'Reciben a alta'}: {', '.join(altas)}."
            txt += (" Moito ánimo e pronta recuperación! 💙 " if n else " 💙 ") + etiquetas(nombre)
            add(f"partemedico-{nombre}-{pm['firma']}-{pag.split('/')[0]}", fichero, "tarde", "cando o publique o club (ou a tarde)", txt)
    # Entradas: una historia por cada noticia nueva de entradas del Celta o del Celta Fortuna en rccelta.es.
    for fichero in sorted(f for f in datos if re.fullmatch(r"entradas_.+\.json", f)):
        en = datos[fichero]
        if not en or not en.get("nombre"):
            continue
        partido = en.get("partido") or "o próximo partido"
        primero = (" " + en["puntos"][0] + ".") if en.get("puntos") else ""
        que = "Entradas para afeccionados visitantes" if en.get("visitantes") else "Entradas dispoñibles"
        fp = cierre_pena(en) if en.get("visitantes") else None
        extra_pena = f" Se non che toca polo club, ponte en contacto connosco ata o {dia_gl(fp)}: WhatsApp {HIST_TEL}." if (fp and fp >= hoy) else ""
        add(f"entradas-{en['nombre']}", fichero, "mañana", "canto antes (para avisar aos peñistas)",
            f"🎟️ {que}: {partido}.{primero}{extra_pena} Todos os detalles: {en.get('url', 'rccelta.es')} {etiquetas('celta')}")
        if en.get("visitantes") and en.get("plazo_fin"):  # v88: recordatorio el día que remata o prazo da pre-reserva (sen «hoxe», polo control de actualidade)
            fin = datetime.datetime.fromisoformat(en["plazo_fin"])
            ahora_m = datetime.datetime.now(MADRID)
            if fin.date() == hoy and (hoy != ahora_m.date() or ahora_m.replace(tzinfo=None) < fin):
                fu = "ultimas_" + fichero[len("entradas_"):]
                u = add(f"entradas-ultimas-{en['nombre']}", fu if fu in datos else fichero, "mañana", "10:00",
                        f"⏰ Non o deixes para o final! A pre-reserva de entradas para {partido} remata ás {fin.strftime('%H:%M')} h do {fin.strftime('%d/%m')} no Portal do Celtista.{extra_pena} {en.get('url', 'rccelta.es')} {etiquetas('celta')}")
                u["cierre"] = en["plazo_fin"]

    # Cumpleaños: una historia por cada jugador o miembro del cuerpo técnico que cumple años hoy (datos en cumpleanos.json).
    for fichero in sorted(f for f in datos if re.fullmatch(r"cumpleanos_.+\.json", f)):
        c = datos[fichero]
        if not c or not c.get("nombre"):
            continue
        mencion = f" @{c['instagram'].lstrip('@')}" if c.get("instagram") else ""                  # v76: se menciona al jugador en el texto
        quien = f"o noso adestrador {c['nombre']}" if "adestrador" in (c.get("posicion") or "").lower() else c["nombre"]
        add(f"cumple-{fichero[10:-5]}-{c.get('año', hoy.year)}", fichero, "mañana", "09:00",
            f"🎂 O {c['fecha']} cumpre {c['edad']} anos {quien}! Moitas felicidades e que cumpra moitos máis co celeste no peito 💙{mencion} {etiquetas(c.get('equipo', 'celta'))}"
            + (" 📸 Fotos: Web oficial do RC Celta (@rccelta)" if c.get("foto") else ""))      # v72: crédito obligatorio cuando se usa la foto del club
    return out


# ---------------------------------------------------------------- Telegram (opcional)
# v100: chat de Telegram APARTE para X (TELEGRAM_CHAT_ID_X, opcional). Llega todo menos el directo (goles, tarjetas, penaltis parados) y los
# pronósticos (enquisas). Cada aviso lleva la imagen, el texto ya pensado para X y un botón «Publicar en X» que abre X con el texto escrito
# (la imagen se adjunta a mano: X no deja adjuntarla por enlace). No usa la API de X (de pago): no cuesta nada.
SIN_X = ("gol-", "tarjeta-", "penalti-parado-", "pronostico-")
LIMITE_X = 280


def grupo_final(clave):
    """v99/v100: el marcador y la crónica del mismo equipo son UN solo final (grupo `final-<equipo>`), o None si no es un final."""
    m = re.match(r"(?:resultado|cronica)-(celta|fortuna|as-celtas-fem|baloncesto-fem)-", clave)
    return f"final-{m.group(1)}" if m else None


def grupo_alineacion(clave):
    """v111: una sola alineación por equipo y día en Instagram (si el club la publica dos veces con otro identificador, solo sale la primera)."""
    m = re.match(r"alineacion-(.+?)-(\d{4}-\d{2}-\d{2})", clave)
    return f"alineacion-{m.group(1)}-{m.group(2)}" if m else None


def _largo_x(t):
    return sum(2 if ord(c) > 0xFFFF or 0x2190 <= ord(c) <= 0x2BFF else 1 for c in t)          # los emojis cuentan doble en X


def texto_x(texto):
    """El texto de la historia, listo para X: sin las menciones de Instagram (@jugador: en X sería otra cuenta; se deja @rccelta, que es
    la misma) y recortado a 280 caracteres sin perder los hashtags del final."""
    t = re.sub(r"(?<![\w@])@(?!rccelta\b)[\w.]+", "", texto, flags=re.I)
    t = re.sub(r"[ \t]{2,}", " ", t).strip()
    if _largo_x(t) <= LIMITE_X:
        return t
    i = t.find("#")
    cuerpo, cola = (t[:i].rstrip(), " " + t[i:]) if i > 0 else (t, "")
    while cuerpo and _largo_x(cuerpo + "…" + cola) > LIMITE_X:
        corte = cuerpo.rfind(" ")
        cuerpo = cuerpo[:corte].rstrip() if corte > 0 else cuerpo[:-1]
    return (cuerpo + "…" + cola).strip()


def telegram(historias, resumen, avisos, rapido=False, historias_x=None, enviadas_x=None):
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return False

    def llamar(metodo, campos, archivo=None):
        b = uuid.uuid4().hex
        cuerpo = b""
        for k, v in campos.items():
            cuerpo += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8")
        if archivo:
            cuerpo += (f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="{os.path.basename(archivo)}"\r\n'
                       f'Content-Type: image/jpeg\r\n\r\n').encode() + open(archivo, "rb").read() + b"\r\n"
        cuerpo += f"--{b}--\r\n".encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{metodo}", data=cuerpo,
                                     headers={"Content-Type": f"multipart/form-data; boundary={b}"})
        urllib.request.urlopen(req, timeout=60).read()

    try:
        if not rapido:                                             # en modo rápido no se manda el resumen: solo la foto, con su texto, al momento
            llamar("sendMessage", {"chat_id": chat, "text": resumen[:4000]})
        for h in historias:
            cab = "⚡ " if rapido else f"{h['hora']} · "
            llamar("sendPhoto", {"chat_id": chat, "caption": f"{cab}{h['texto']}"[:1000]}, h["imagen"])
    except Exception as e:
        avisos.append(f"Telegram: {e}")
        return False
    # v100: chat de X. Va DESPUÉS de que el chat de siempre haya salido bien, y un fallo aquí nunca hace que el chat de siempre se repita.
    chat_x = os.environ.get("TELEGRAM_CHAT_ID_X")
    if chat_x:
        fallos = []
        try:
            if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch" and not rapido:        # al lanzarlo a mano, confirma que el chat de X está conectado
                llamar("sendMessage", {"chat_id": chat_x, "text": "✅ Chat de X conectado. Aquí llegan las historias con el texto listo para X "
                                                                  "(sin goles en directo ni pronósticos). Pulsa «Publicar en X», adjunta la imagen y publica."})
        except Exception as e:
            fallos.append(str(e)[:150])
        for h in (historias_x or []):
            try:
                t = texto_x(h["texto"])
                boton = json.dumps({"inline_keyboard": [[{"text": "🐦 Publicar en X", "url": "https://x.com/intent/post?text=" + urllib.parse.quote(t, safe="")}]]})
                llamar("sendPhoto", {"chat_id": chat_x, "caption": t[:1000], "reply_markup": boton}, h["imagen"])
                if enviadas_x is not None:
                    enviadas_x.append(h)
            except Exception as e:
                fallos.append(f"{h['clave']}: {str(e)[:150]}")
        if fallos:
            avisos.append("Telegram (chat de X): " + "; ".join(fallos))
            try:
                llamar("sendMessage", {"chat_id": chat, "text": "⚠️ No se pudo enviar al chat de X: " + "; ".join(fallos)[:600]})
            except Exception:
                pass
    return True


# ---------------------------------------------------------------- v104: publicaciones en el FEED de Instagram
# Además de la historia, el resultado final, la convocatoria y el parte médico del PRIMER EQUIPO salen en el feed (la cuadrícula del
# perfil), con un diseño 4:5 propio (feed.py) y un pie en galego con hashtags. El feed está paralizado salvo que la variable de GitHub FEED_INSTAGRAM valga 1.
# Parte médico en el feed:
#   * se compara con el último parte que vio el motor (estado/partemedico_feed.json);
#   * si no hay novedades (el club solo lo volvió a publicar) -> no sale nada;
#   * si entra un jugador o cambia un diagnóstico -> sale el parte completo;
#   * si la ÚNICA novedad son altas -> sale solo la imagen de cada jugador que vuelve («DE VOLTA!»), sin el parte entero.
FEED_EQUIPOS = ("celta",)
# v105: por ahora en el feed SOLO el resultado final. Convocatoria y parte médico/altas están aparcados (el diseño nuevo del parte
# y de las altas se usa en las HISTORIAS). Para reactivarlos: variable de GitHub FEED_TIPOS = resultado,convocatoria,partemedico
FEED_TIPOS = {t.strip() for t in (os.environ.get("FEED_TIPOS") or "resultado").split(",") if t.strip()}
DECISIONES_PARTE = None          # {equipo: {"modo": "completo"|"altas"|None, "altas": [ficheros alta_*.json]}}; None = sin comparar (modo prueba)
PARTE_FEED = os.path.join(BASE, "estado", "partemedico_feed.json")


def _jugadores_parte(datos, equipo):
    out = []
    for f in sorted(x for x in datos if re.fullmatch(rf"partemedico_{equipo}(_\d+)?\.json", x)):
        out += (datos[f] or {}).get("lesionados") or []
    return out


def _foto_parte(lesionados):
    import partemedico
    return {partemedico.normalizar(x["nombre"]): {"nombre": x["nombre"], "diag": partemedico.normalizar(x.get("diagnostico")), "alta": bool(x.get("alta"))}
            for x in lesionados}


def migrar_parte(datos, estado, hoy):
    """Primera vez con la v104: la firma del parte cambió de fórmula. Se apunta el parte actual como ya publicado para que no
    vuelva a salir solo por haber actualizado el motor, y se guarda la foto del parte para comparar a partir de ahora."""
    snap = cargar(PARTE_FEED)
    if snap is not None:
        return snap
    snap = {}
    for equipo in ("celta", "fortuna"):
        for f in sorted(x for x in datos if re.fullmatch(rf"partemedico_{equipo}(_\d+)?\.json", x)):
            pm = datos[f] or {}
            if pm.get("firma"):
                estado[f"partemedico-{equipo}-{pm['firma']}-{(pm.get('pagina') or '1/1').split('/')[0]}"] = hoy.isoformat()
        les = _jugadores_parte(datos, equipo)
        if les:
            snap[equipo] = _foto_parte(les)
    snap["_migrado"] = hoy.isoformat()
    return snap


def novedades_parte(datos, snap, d_datos, hoy):
    """v105: compara el parte de hoy con el último que vio el motor (celta y fortuna). Devuelve (nueva foto, decisiones):
    modo None = sin novedades (el club solo lo volvió a publicar) -> no sale nada; «completo» = entra alguien o cambia un diagnóstico;
    «altas» = lo único nuevo son altas -> una imagen por jugador (se escriben como alta_<equipo>_<jugador>.json)."""
    nuevo, decis = dict(snap), {}
    for equipo in ("celta", "fortuna"):
        les = _jugadores_parte(datos, equipo)
        if not les:
            continue                                                # hoy no se leyó el parte (modo rápido o web caída)
        antes, ahora_p = snap.get(equipo), _foto_parte(les)
        nuevo[equipo] = ahora_p
        if antes is None:
            decis[equipo] = {"modo": None}                          # primera vez: solo se guarda para comparar
            continue
        entran = [n for n, p in ahora_p.items() if not p["alta"] and (n not in antes or antes[n]["alta"] or antes[n]["diag"] != p["diag"])]
        altas = [n for n, p in antes.items() if not p["alta"] and (n not in ahora_p or ahora_p[n]["alta"])]
        modo, ficheros = ("completo" if entran else "altas" if altas else None), []
        if modo == "altas":
            for n in altas[:3]:
                x = next((y for y in les if _foto_parte([y]).get(n)), None)          # sigue en la lista, marcado de alta
                dato = {"tipo": "alta", "equipo": equipo, "hoy": hoy.isoformat(), "nombre": (x or {}).get("nombre") or antes[n]["nombre"],
                        "diagnostico": (x or {}).get("diagnostico") or snap.get("_diag", {}).get(n) or "",
                        "fecha_alta": (x or {}).get("fecha_alta") or hoy.isoformat()}
                fichero = f"alta_{equipo}_{n.replace(' ', '-')}.json"
                os.makedirs(d_datos, exist_ok=True)
                json.dump(dato, open(os.path.join(d_datos, fichero), "w", encoding="utf-8"), ensure_ascii=False)
                datos[fichero] = dato
                ficheros.append(fichero)
        nuevo.setdefault("_diag", {}).update({_foto_parte([y]).popitem()[0]: y.get("diagnostico") or "" for y in les if not y.get("alta")})
        decis[equipo] = {"modo": modo, "altas": ficheros}
    return nuevo, decis


def planificar_feed(historias, datos, d_datos, hoy, estado, decis, avisos):
    """Devuelve [(clave, ruta_json, ventana)] de lo que sale hoy en el feed (según FEED_TIPOS)."""
    if os.environ.get("FEED_INSTAGRAM", "0") != "1":              # v106: el feed está PARALIZADO por defecto; se activa con FEED_INSTAGRAM = 1
        return []
    plan_feed, vistos = [], set()
    for h in historias:
        c = h["clave"]
        if c.startswith("convocatoria-celta-") and "convocatoria" in FEED_TIPOS:
            clave = "feed-" + c
        elif grupo_final(c) == "final-celta" and "resultado" in FEED_TIPOS:
            clave = f"feed-final-celta-{(datos.get(h['fichero']) or {}).get('_fecha') or hoy.isoformat()}"
        else:
            continue
        if clave in estado or clave in vistos:
            continue
        vistos.add(clave)
        desde, hasta = ventana_instagram(h)
        plan_feed.append((clave, os.path.join(d_datos, h["fichero"]), (desde, max(hasta, desde + datetime.timedelta(hours=12)))))
    if "partemedico" in FEED_TIPOS and decis:                                # aparcado: ver FEED_TIPOS
        ahora = datetime.datetime.now(MADRID)
        for equipo in FEED_EQUIPOS:
            dec = decis.get(equipo) or {}
            ventana = (ahora, ahora + datetime.timedelta(hours=12))
            if dec.get("modo") == "completo":
                pm = datos.get(f"partemedico_{equipo}.json") or {}
                clave = f"feed-partemedico-{equipo}-{pm.get('firma')}"
                if clave not in estado:
                    ruta = os.path.join(d_datos, f"feed_partemedico_{equipo}.json")
                    json.dump(dict(pm, lesionados=_jugadores_parte(datos, equipo), pagina=None), open(ruta, "w", encoding="utf-8"), ensure_ascii=False)
                    plan_feed.append((clave, ruta, ventana))
            elif dec.get("modo") == "altas":
                for fa in dec.get("altas") or []:
                    clave = f"feed-{fa[:-5]}-{hoy.isoformat()}"
                    if clave not in estado:
                        plan_feed.append((clave, os.path.join(d_datos, fa), ventana))
    return plan_feed


def generar_feed(plan_feed, carpeta, avisos):
    """Genera las imágenes 4:5 y sus pies. Devuelve [(clave, imagen, pie, ventana)]."""
    import feed
    out = []
    for i, (clave, ruta, ventana) in enumerate(plan_feed, 1):
        try:
            d = json.load(open(ruta, encoding="utf-8"))
            if d.get("tipo") == "partemedico":
                import parte_gl
                parte_gl.traducir_parte(d)
            elif d.get("tipo") == "alta" and d.get("diagnostico"):
                import parte_gl
                d["diagnostico"] = parte_gl.traducir(d["diagnostico"])
            imagen = os.path.join(carpeta, f"feed_{i:02d}_{re.sub(r'[^a-z0-9]+', '-', clave.lower())[:50]}.jpg")
            feed.RENDER[d["tipo"]](d).convert("RGB").save(imagen, quality=90, optimize=True, subsampling=0)
            out.append((clave, imagen, feed.pie_feed(d), ventana))
        except Exception as e:
            avisos.append(f"Feed ({clave}): {e}")
    return out


# ---------------------------------------------------------------- principal
def ventana_instagram(h, t=None):
    """(desde, hasta) para publicar la historia en Instagram: la hora sugerida si es una hora concreta (10:00, 19:00...), si no, ya;
    y hasta cuándo sigue valiendo (en directo, poco; resultados y convocatorias, unas horas; el resto, hasta final del día)."""
    t = t or datetime.datetime.now(MADRID)
    desde = t
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", h.get("hora") or "")
    if m:
        previsto = t.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
        desde = max(t, previsto)
    c = h["clave"]
    if c.startswith(("gol-", "inicio-", "descanso-", "tarjeta-", "penalti-parado-")):
        hasta = desde + datetime.timedelta(minutes=45)
    elif c.startswith("alineacion-"):
        hasta = desde + datetime.timedelta(minutes=90)             # v85: la alineación solo vale justo antes del partido
    elif c.startswith("entradas-ultimas-"):
        hasta = desde + datetime.timedelta(hours=2)                # v88: el recordatorio del último día solo vale a primera hora
        if h.get("cierre"):                                        # v94: y nunca después de la hora de cierre de la pre-reserva
            hasta = min(hasta, datetime.datetime.fromisoformat(h["cierre"]).replace(tzinfo=MADRID))
    elif c.startswith(("resultado-", "cronica-")):
        hasta = desde + datetime.timedelta(hours=8)
    elif c.startswith("convocatoria-"):
        hasta = desde + datetime.timedelta(hours=10)
    else:
        hasta = t.replace(hour=23, minute=59, second=0, microsecond=0)
    return desde, max(hasta, desde + datetime.timedelta(minutes=30))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hoy", default=None, help="AAAA-MM-DD (por defecto, hoy en Madrid)")
    ap.add_argument("--offline", action="store_true", help="usa los datos de ejemplo de fixtures/ en vez de internet")
    ap.add_argument("--forzar", action="store_true")
    ap.add_argument("--sin-estado", action="store_true")
    ap.add_argument("--sin-telegram", action="store_true")
    ap.add_argument("--sin-instagram", action="store_true", help="no sube las imágenes ni las apunta para publicar en Instagram")
    ap.add_argument("--salida", default=os.path.join(BASE, "salida"))
    ap.add_argument("--modo", choices=("completo", "rapido"), default="completo",
                    help="rapido: solo convocatorias y resultados (se ejecuta cada 15-20 minutos; si no hay partido cerca, termina enseguida)")
    a = ap.parse_args()
    hoy = datetime.date.fromisoformat(a.hoy) if a.hoy else datetime.datetime.now(MADRID).date()
    rapido = a.modo == "rapido"
    if rapido and not a.offline and not hay_partido_cerca(hoy):
        print("Modo rápido: no hay partidos del Celta, del Fortuna ni del AS Celtas cerca. No hay nada que vigilar.")
        return
    carpeta = os.path.join(a.salida, hoy.isoformat())
    d_datos = os.path.join(carpeta, "datos")
    shutil.rmtree(carpeta, ignore_errors=True)
    os.makedirs(d_datos)
    avisos = []

    fx = lambda n: os.path.join(BASE, "fixtures", n)
    if a.offline:
        fuentes = [
            ("calendario.py", ["--desde", fx("partidos_api_EJEMPLO.json"), "--ahora", f"{hoy.isoformat()}T06:00:00", "--salida", d_datos], "Calendario"),
            ("clasificaciones.py", ["--desde", fx("web_respaldo_jornada8_LL_EL_HM.json"), "--salida", d_datos], "Clasificaciones"),
            ("noticias.py", ["--desde", fx("rccelta_web_RECONSTRUIDO"), "--salida", d_datos], "Noticias rccelta.es"),
            ("resultados.py", ["--desde", fx("espn_resultados_EJEMPLO.json"), "--ahora", f"{hoy.isoformat()}T06:00:00", "--salida", d_datos], "Resultados Celta/Fortuna"),
            ("besoccer.py", ["--clasif", fx("besoccer_clasificacion_RECONSTRUIDO.html"), "--partidos", fx("besoccer_partidos_RECONSTRUIDO.html"),
                             "--hoy", hoy.isoformat(), "--salida", d_datos], "AS Celtas Fem (besoccer)"),
            ("partemedico.py", ["--hoy", hoy.isoformat(), "--desde", fx("partemedico_REAL"), "--salida", d_datos], "Parte médico (rccelta.es)"),
            ("entradas.py", ["--hoy", hoy.isoformat(), "--desde", fx("entradas_RECONSTRUIDO"), "--salida", d_datos], "Entradas (rccelta.es)"),
            ("fichajes.py", ["--hoy", hoy.isoformat(), "--desde", fx("fichajes_RECONSTRUIDO"), "--salida", d_datos], "Fichajes (rccelta.es)"),
            ("cumpleanos.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "Cumpleaños"),
            ("clasificacion_baloncesto.py", ["--desde", fx("feb_clasificacion_RECONSTRUIDO.html"), "--salida", d_datos], "Clasificación LF Endesa (Federación)"),
            ("baloncesto.py", ["--feb", fx("feb_resultados_RECONSTRUIDO.html"), "--calendario-feb", fx("feb_calendario_RECONSTRUIDO.html"), "--calendario", fx("betexplorer_baloncesto_calendario_RECONSTRUIDO.html"), "--resultados", fx("betexplorer_baloncesto_resultados_RECONSTRUIDO.html"), "--hoy", hoy.isoformat(), "--salida", d_datos], "Celta Femxa Zorka (prueba)"),
        ]
    else:
        ahora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        fuentes = [
            ("calendario.py", ["--ahora", ahora, "--salida", d_datos], "Calendario"),
            ("clasificaciones.py", ["--salida", d_datos], "Clasificaciones"),
            ("noticias.py", ["--salida", d_datos], "Noticias rccelta.es"),
            ("resultados.py", ["--ahora", ahora, "--salida", d_datos], "Resultados Celta/Fortuna"),
            ("directo.py", ["--salida", d_datos], "Celta y Celta Fortuna en directo"),
            ("alineacion.py", ["--ahora", ahora, "--salida", d_datos], "Alineación del Celta (ESPN)"),     # v85
            ("futboleras.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "AS Celtas Fem (futboleras)"),
            ("baloncesto.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "Celta Femxa Zorka (BetExplorer)"),        # v87
            ("clasificacion_baloncesto.py", ["--salida", d_datos], "Clasificación LF Endesa (Federación)"),               # v87
            ("partemedico.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "Parte médico (rccelta.es)"),
            ("entradas.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "Entradas (rccelta.es)"),
            ("fichajes.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "Fichajes (rccelta.es)"),
            ("cumpleanos.py", ["--hoy", hoy.isoformat(), "--salida", d_datos], "Cumpleaños"),
        ]
    if rapido:
        fuentes = [f for f in fuentes if f[0] in RAPIDAS]
    ahora_utc = datetime.datetime.now(datetime.timezone.utc)
    control = {} if (a.offline or a.sin_estado) else (cargar(CONSULTAS_WEB) or {})
    if rapido and not a.offline:
        quedan = []
        for f in fuentes:
            host = FUENTE_HOST.get(f[0])
            if host and not web_toca(True, ahora_utc, control.get(host), MIN_RAPIDO[host]):
                print(f"{f[0]}: {host} consultada hace poco (mínimo {MIN_RAPIDO[host]:g} min en modo rápido); se salta.")
                continue
            quedan.append(f)
        fuentes = quedan
    ok = [correr(s, args, etq, avisos) for s, args, etq in fuentes]
    if not a.offline and not a.sin_estado:                         # v103: aviso de fuente caída (y de vuelta a la normalidad)
        try:
            for m in vigilar_fuentes(RESULTADO_FUENTES):
                if not a.sin_telegram:
                    telegram_texto(m)
                print(m)
        except Exception as e:                                     # la vigilancia es una ayuda: si falla, no se para nada
            avisos.append(f"Vigilancia de fuentes: {e}")
    if not a.offline and not a.sin_estado:
        usados = {FUENTE_HOST[f[0]] for f in fuentes if f[0] in FUENTE_HOST}
        if usados:                                                  # se anota aunque falle (403, 502): así no se insiste antes de tiempo
            for h in usados:
                control[h] = ahora_utc.strftime("%Y-%m-%dT%H:%M:%S+00:00")
            os.makedirs(os.path.dirname(CONSULTAS_WEB), exist_ok=True)
            json.dump(control, open(CONSULTAS_WEB, "w", encoding="utf-8"))

    datos = {f: cargar(os.path.join(d_datos, f)) for f in os.listdir(d_datos) if f.endswith(".json")}
    crear_pronostico(datos, hoy, d_datos)
    crear_aviso_pena(datos, hoy, d_datos)                                  # v91
    crear_historia(datos, hoy, d_datos, avisos, offline=a.offline, rapido=rapido)
    if not a.offline and not a.sin_estado:
        try:
            guardar_agenda(datos, hoy)
        except Exception as e:                                     # la agenda es una ayuda: si falla, no se para nada
            avisos.append(f"Agenda: {e}")
    estado = cargar(ESTADO) or {}
    global DECISIONES_PARTE
    snap_parte = {} if (a.offline or a.sin_estado) else migrar_parte(datos, estado, hoy)      # v104
    preparar_faite_socio(datos, d_datos, hoy, a.offline or a.sin_estado)                            # v108
    snap_nuevo, DECISIONES_PARTE = (snap_parte, None) if (a.offline or a.sin_estado) else novedades_parte(datos, snap_parte, d_datos, hoy)   # v105
    historias = []
    controles = []
    for h in plan(hoy, datos, avisos):
        if h["clave"] in estado and not a.forzar:
            continue
        if rapido and not h["clave"].startswith(CLAVES_RAPIDAS):
            continue                                              # el modo rápido solo saca convocatorias y resultados
        jd = datos.get(h["fichero"]) or {}
        if jd.get("tipo") in CONTROLADOS:
            ok_c, msg = control_actualidad(h, jd, datos, hoy)
            controles.append(f"{h['clave']}: {msg}")
            if not ok_c:
                continue
        historias.append(h)
    for c in (datos.get("control_entradas.json") or []):              # noticias de entradas que ya descartó el lector
        if c.get("decision") == "DESCARTADA":
            controles.append(f"{c['noticia']}: noticia {(c['publicada'] or '—')[8:10]}/{(c['publicada'] or '—')[5:7]} → DESCARTADA: {c['motivo']}")

    import generar
    for i, h in enumerate(historias, 1):
        limpio = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", h["clave"]).encode("ascii", "ignore").decode().lower()).strip("-")[:50]
        h["imagen"] = os.path.join(carpeta, f"{i:02d}_{limpio}.jpg")
        try:
            generar.generar(os.path.join(d_datos, h["fichero"]), h["imagen"])
            retocar_tras_generar(h)
        except Exception as e:
            avisos.append(f"No se pudo generar {h['clave']}: {e}")
            h["imagen"] = None
    historias = [h for h in historias if h["imagen"]]
    imagenes_vistas, repetidas = set(), []                                  # v111: la MISMA imagen dos veces el mismo día es una historia repetida
    unicas = []
    for h in historias:
        try:
            from huella import huella_imagen
            huella = f"imgsha-{hoy.isoformat()}-" + huella_imagen(h["imagen"])[:16]
        except OSError:
            unicas.append(h)
            continue
        if not a.forzar and (huella in estado or huella in imagenes_vistas):
            repetidas.append(h["clave"])
            continue
        imagenes_vistas.add(huella)
        h["_huella"] = huella
        unicas.append(h)
    if repetidas:
        avisos.append("Historia repetida (misma imagen que otra de hoy), no se vuelve a enviar: " + ", ".join(repetidas))
    historias = unicas
    plan_feed = planificar_feed(historias, datos, d_datos, hoy, estado, DECISIONES_PARTE, avisos)       # v104: feed
    feeds = generar_feed(plan_feed, carpeta, avisos)
    if not a.offline and not a.sin_instagram:                          # v57: las historias nuevas se suben y se apuntan para publicarlas en Instagram (lo hace instagram.py)
        import instagram
        if instagram.activo():
            for h in historias:
                if h["clave"].startswith("pronostico-"):                  # v85: el pronóstico lleva la pegatina de la encuesta, que pones tú a mano: solo va a Telegram
                    continue
                if h["clave"].startswith("fichaje-") and os.environ.get("FICHAJES_INSTAGRAM") != "1":      # v107: de momento los fichajes van SOLO a Telegram, para revisarlos
                    continue
                try:
                    grupo = grupo_final(h["clave"]) or grupo_alineacion(h["clave"])          # v99: el marcador y la crónica del mismo equipo son UN solo final: a Instagram solo sale el primero (a Telegram siguen llegando los dos)
                    instagram.encolar(h["clave"], h["imagen"], h["texto"], *ventana_instagram(h), grupo=grupo)        # v86: sin etiquetas a jugadores
                except Exception as e:
                    avisos.append(f"Instagram (preparar {h['clave']}): {e}")
            for clave, imagen, pie, (desde, hasta) in feeds:            # v104: publicaciones en el feed
                try:
                    instagram.encolar(clave, imagen, pie, desde, hasta, destino="feed")
                except Exception as e:
                    avisos.append(f"Instagram (preparar {clave}): {e}")

    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    L = [f"# Historias de {dias[hoy.weekday()]} {hoy.strftime('%d/%m/%Y')}", ""]
    if historias:
        L += ["| Hora sugerida | Imagen | Texto sugerido |", "|---|---|---|"]
        L += [f"| {h['hora']} | {os.path.basename(h['imagen'])} | {h['texto']} |" for h in historias]
    else:
        L.append("Hoy no hay historias automáticas nuevas.")
    if feeds:
        L += ["", "## Feed de Instagram"] + [f"- {os.path.basename(im)}: {pie.splitlines()[0]}" for _c, im, pie, _v in feeds]
    L += ["", "## Contido propio que toca hoxe (aínda sen automatizar)"] + [f"- {r}" for r in RECORDATORIOS[hoy.weekday()]]
    L += ["- Aliñación do Celta e do Celta Fortuna: saen soas (ESPN) cando se coñece o once."]
    L_tg = list(L)                                             # lo que llega a Telegram: sin el control de actualidad (ocupa mucho; sigue en resumen.md)
    if controles:
        L += ["", "## Control de actualidad"] + [f"- {x}" for x in controles]
    if avisos:
        L += ["", "## Avisos"] + [f"- {x}" for x in avisos]
        L_tg += ["", "## Avisos"] + [f"- {x}" for x in avisos]
    if LEVES:
        L += ["", "## Fallos pasajeros de la web (no hay que hacer nada)"] + [f"- {x}" for x in LEVES]
        L_tg += ["", "## Fallos pasajeros de la web (no hay que hacer nada)"] + [f"- {x}" for x in LEVES]
    resumen = "\n".join(L) + "\n"
    resumen_tg = "\n".join(L_tg) + "\n"
    open(os.path.join(carpeta, "resumen.md"), "w", encoding="utf-8").write(resumen)

    # Telegram: avisa cuando hay historias nuevas o algún aviso (error). Además, el resumen del día (con el contenido propio que
    # toca hoy) llega UNA vez al día, en la primera ejecución de la mañana (o siempre que lances el trabajo a mano).
    clave_resumen = f"resumen-{hoy.isoformat()}"
    manual = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
    resumen_dia = not a.offline and not rapido and (manual or (5 <= hora_madrid() < 13 and clave_resumen not in estado))
    enviado = False
    configurado = bool(os.environ.get("TELEGRAM_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))
    quiere_envio = bool(historias or feeds) if rapido else bool(historias or feeds or avisos or resumen_dia)     # modo rápido: solo avisa si hay historias (los avisos van en las ejecuciones completas)
    historias_x, enviadas_x, vistos_x = [], [], set()
    if os.environ.get("TELEGRAM_CHAT_ID_X"):                       # v100: lo que va al chat de X (todo menos goles/tarjetas/penaltis y pronósticos; un solo final por equipo y día)
        for h in historias:
            if h["clave"].startswith(SIN_X):
                continue
            g = grupo_final(h["clave"])
            if g:
                if g in vistos_x or (not a.forzar and estado.get(f"x-{g}") == hoy.isoformat()):
                    continue
                vistos_x.add(g)
            historias_x.append(h)
    if not a.sin_telegram and not a.offline and quiere_envio:
        en_feed = [{"clave": c, "hora": "FEED", "texto": pie, "imagen": im} for c, im, pie, _v in feeds]     # v104: tamén se ven en Telegram
        enviado = telegram(historias + en_feed, resumen_tg, avisos, rapido, historias_x, enviadas_x)
    # Si Telegram está configurado y el envío falla, no se anota nada: las historias y el resumen se reintentan en la siguiente ejecución.
    fallo_envio = configurado and quiere_envio and not enviado and not a.sin_telegram and not a.offline
    if not a.sin_estado and not a.offline and not fallo_envio:
        if resumen_dia and not manual:
            estado[clave_resumen] = hoy.isoformat()
        for h in historias:
            estado[h["clave"]] = hoy.isoformat()
            if h.get("_huella"):
                estado[h["_huella"]] = hoy.isoformat()
        for c_rep in repetidas:                                    # v111: las repetidas se anotan para no volver a generarlas cada vez
            estado[c_rep] = hoy.isoformat()
        for h in historias:                                        # v108: cuándo salió el último «Faite socio» y cuál toca después
            if h["clave"].startswith("faite-socio-"):
                os.makedirs(os.path.dirname(FAITE_SOCIO_ESTADO), exist_ok=True)
                n_ = int((datos.get("faite_socio.json") or {}).get("n") or 0)
                json.dump({"ultima": hoy.isoformat(), "n": n_ + 1}, open(FAITE_SOCIO_ESTADO, "w", encoding="utf-8"))
        for clave, *_ in feeds:                                    # v104: feed
            estado[clave] = hoy.isoformat()
        os.makedirs(os.path.dirname(PARTE_FEED), exist_ok=True)
        json.dump(snap_nuevo, open(PARTE_FEED, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for h in enviadas_x:                                       # v100: un solo final por equipo y día también en el chat de X
            if grupo_final(h["clave"]):
                estado[f"x-{grupo_final(h['clave'])}"] = hoy.isoformat()
        os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
        json.dump(dict(sorted(estado.items(), key=lambda kv: (kv[1], kv[0]))[-800:]), open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)      # v93: se conservan las 800 claves MÁS NUEVAS (antes: las 400 últimas por orden alfabético, que perdía claves recientes y las historias podían repetirse)

    print(resumen)
    if not any(ok):
        sys.exit("ERROR: fallaron las tres fuentes de datos (revisa los avisos).")


if __name__ == "__main__":
    main()
