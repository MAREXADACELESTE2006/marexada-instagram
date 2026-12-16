"""Marexada Celeste · VIGILANTE del motor (v108).

El motor ya avisa por Telegram de cosas concretas (token de Instagram que deja de valer, una fuente caída varias horas, una ejecución
completa que falla). Pero si el motor directamente NO ARRANCA (GitHub no lanza el horario, cron-job.org deja de avisar, el flujo se
desactiva…) nadie podría avisar desde dentro. Este vigilante corre aparte, cada 3 horas, mira el historial de ejecuciones de
«Historias diarias (revisión)» en GitHub y manda un mensaje por Telegram si:
  * lleva más de UMBRAL_HORAS (9 por defecto) sin ninguna ejecución correcta, o
  * las últimas FALLOS_SEGUIDOS (6 por defecto) ejecuciones han fallado.
Además, cada lunes (o a mano con «informe») manda un «✅ todo en orden» para saber que el propio vigilante está vivo.
Sin mensaje = todo bien.
"""
import datetime
import json
import os
import sys
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

MADRID = ZoneInfo("Europe/Madrid")
UMBRAL_HORAS = float(os.environ.get("UMBRAL_HORAS") or "9")          # la noche más larga sin ejecuciones programadas dura ~6 h
FALLOS_SEGUIDOS = int(os.environ.get("FALLOS_SEGUIDOS") or "6")


def _hora(iso):
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(MADRID)


def evaluar(runs, ahora, informe=False, repo="", umbral=UMBRAL_HORAS, seguidos=FALLOS_SEGUIDOS):
    """runs: lista de ejecuciones (la API de GitHub, más recientes primero). Devuelve la lista de mensajes que hay que mandar."""
    url = f"https://github.com/{repo}/actions/workflows/diario.yml" if repo else ""
    hechas = [r for r in runs if r.get("conclusion") in ("success", "failure", "timed_out")]      # se ignoran canceladas, en curso y saltadas
    if not hechas:
        return [f"🛑 Vigilante: no veo ninguna ejecución terminada del motor de historias. ¿Está desactivado el flujo «Historias diarias» en GitHub? {url}"]
    mensajes = []
    ok = next((r for r in hechas if r["conclusion"] == "success"), None)
    if ok is None:
        mensajes.append(f"🛑 Vigilante: ninguna de las últimas {len(hechas)} ejecuciones del motor ha salido bien. Revisa: {url}")
    else:
        horas = (ahora - _hora(ok["created_at"])).total_seconds() / 3600
        if horas > umbral:
            mensajes.append(f"🛑 Vigilante: el motor lleva {horas:.0f} horas sin ninguna ejecución correcta (la última fue el "
                            f"{_hora(ok['created_at']).strftime('%d/%m a las %H:%M')}). Puede que GitHub no esté lanzando el horario "
                            f"o que cron-job.org haya dejado de avisar. Revisa: {url}\n(Te aviso cada 3 horas mientras siga así.)")
    racha = 0
    for r in hechas:
        if r["conclusion"] == "success":
            break
        racha += 1
    if racha >= seguidos and ok is not None:
        mensajes.append(f"⚠️ Vigilante: las últimas {racha} ejecuciones del motor han fallado seguidas. La última: {hechas[0].get('html_url', url)}")
    if informe and not mensajes:
        h24 = [r for r in hechas if (ahora - _hora(r["created_at"])).total_seconds() < 24 * 3600]
        buenas = sum(1 for r in h24 if r["conclusion"] == "success")
        mensajes.append(f"✅ Vigilante: el motor funciona. Última ejecución correcta: {_hora(ok['created_at']).strftime('%d/%m a las %H:%M')}. "
                        f"En las últimas 24 horas: {buenas} correctas de {len(h24)}.")
    return mensajes


def descargar_runs(repo, token):
    q = urllib.parse.urlencode({"per_page": 40})
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/workflows/diario.yml/runs?{q}",
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "marexada-vigilante"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("workflow_runs", [])


def telegram(texto):
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("(sin Telegram configurado) " + texto)
        return
    datos = urllib.parse.urlencode({"chat_id": chat, "text": texto[:4000], "disable_web_page_preview": "true"}).encode()
    urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=datos), timeout=30).read()


def main():
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GITHUB_TOKEN", "")
    informe = os.environ.get("INFORME", "").lower() == "true"
    try:
        runs = descargar_runs(repo, token)
    except Exception as e:                                           # GitHub caído un momento: no es el motor, se mira en la siguiente
        print(f"aviso: no pude leer el historial de ejecuciones ({e})", file=sys.stderr)
        return
    mensajes = evaluar(runs, datetime.datetime.now(MADRID), informe, repo)
    for m in mensajes:
        print(m)
        telegram(m)
    if not mensajes:
        print("vigilante: sin novedades")


if __name__ == "__main__":
    main()
