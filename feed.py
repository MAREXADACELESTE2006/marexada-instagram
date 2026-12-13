"""Marexada Celeste · imágenes para el FEED de Instagram (v104, MUESTRA).

Formato 4:5 (1080x1350), el que Instagram enseña completo en el perfil y en el inicio. Tres diseños:
  resultado    marcador gigante, escudos, VITORIA/EMPATE/DERROTA y goleadores
  convocatoria dorsales tipo camiseta en tres columnas, partido arriba y bajas abajo
  partemedico  fichas con la cara del jugador, la lesión y los días de baja en grande
Uso:  python feed.py datos.json salida.jpg
"""
import datetime
import glob
import re
import json
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import caras

BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")
W, H = 1080, 1350
NAVY = (8, 22, 46)
CELESTE = (138, 198, 240)
CEL_OSC = (60, 140, 210)
BLANCO = (255, 255, 255)
SUAVE = (196, 214, 236)
ROJO = (214, 48, 58)
EQUIPOS = json.load(open(os.path.join(A, "equipos.json"), encoding="utf-8"))


HIST = False          # v105: True mientras se dibuja una HISTORIA (1080x1920) en vez de una publicación de feed (1080x1350)


def historia(funcion, datos):
    """Dibuja con el diseño del feed pero en formato historia 9:16, dejando libre la zona que tapan los menús de Instagram."""
    global W, H, HIST
    w0, h0, k0 = W, H, HIST
    W, H, HIST = 1080, 1920, True
    try:
        return funcion(datos)
    finally:
        W, H, HIST = w0, h0, k0


def f_big(t):
    return ImageFont.truetype(os.path.join(A, "fuentes", "BigShoulders-Bold.ttf"), int(t))


def f_pop(t, peso="Bold"):
    return ImageFont.truetype(os.path.join(A, "fuentes", f"Poppins-{peso}.ttf"), int(t))


def ancho(d, txt, f):
    return d.textlength(txt, font=f)


def centrado(d, y, txt, f, fill=BLANCO, x=W // 2):
    d.text((x - ancho(d, txt, f) / 2, y), txt, font=f, fill=fill)


def encajar(d, txt, peso, tam, maxw, minimo=18):
    while tam > minimo and ancho(d, txt, f_pop(tam, peso)) > maxw:
        tam -= 1
    return f_pop(tam, peso)


# ---------------------------------------------------------------- fondo y marco comunes
def lienzo(foto, alto_foto=720, foco=0.45):
    """v104: la FOTO es la protagonista. Nítida y a todo color arriba (con un toque azul celeste), se funde en azul marino
    hacia abajo, donde va la información. Arriba, una sombra suave para que la cabecera se lea."""
    img = Image.new("RGB", (W, H), NAVY)
    try:
        f = Image.open(os.path.join(A, "fondos", foto)).convert("RGB")
        k = max(W / f.width, alto_foto / f.height) * 1.02
        f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1), Image.LANCZOS)
        x = (f.width - W) // 2
        y = int(max(0, min(f.height - alto_foto, (f.height - alto_foto) * foco)))
        f = f.crop((x, y, x + W, y + alto_foto))
        f = ImageEnhance.Contrast(ImageEnhance.Color(f).enhance(1.12)).enhance(1.08)
        f = Image.blend(f, Image.new("RGB", f.size, (30, 90, 160)), 0.16)          # toque celeste
        img.paste(f, (0, 0))
    except OSError:
        pass
    capa = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(capa)
    for y in range(H):
        if y < 220:
            a = int(175 * (1 - y / 220) ** 1.6)                                       # sombra de la cabecera
        elif y < alto_foto - 330:
            a = 0
        elif y < alto_foto:
            a = int(250 * ((y - (alto_foto - 330)) / 330) ** 1.5)                     # fundido a azul marino
        else:
            a = 250
        dc.line([(0, y), (W, y)], fill=NAVY + (a,))
    img = Image.alpha_composite(img.convert("RGBA"), capa)
    brillo = Image.new("RGBA", (W, H))                                                # halo celeste suave en la zona de datos
    ImageDraw.Draw(brillo).ellipse([-200, alto_foto - 80, W + 200, H + 300], fill=CEL_OSC + (60,))
    img.alpha_composite(brillo.filter(ImageFilter.GaussianBlur(120)))
    lineas = Image.new("RGBA", (W, H))
    dl = ImageDraw.Draw(lineas)
    for k2, al in ((0, 70), (22, 40), (44, 22)):                                      # tres filetes diagonales celestes
        dl.line([(0, alto_foto + 40 + k2), (W, alto_foto - 140 + k2)], fill=CELESTE + (al,), width=4)
    img.alpha_composite(lineas)
    return img


ESCUDOS = {"azul": "escudo_marexada.png", "rojo": "logo_marexada_rojo.png"}


def escudo_del_dia(datos):
    """v104: se alternan los dos escudos de la peña. Cambia con cada publicación (tipo y fecha), así la cuadrícula del perfil va variando."""
    clave = f"{datos.get('tipo')}-{datos.get('hoy') or datos.get('fecha_hora') or datos.get('jornada') or ''}"
    return "rojo" if sum(map(ord, clave)) % 2 else "azul"


def cabecera(img, etiqueta, escudo_pena="azul"):
    yo = 130 if HIST else 0                                            # en historia: bajo la barra de Instagram
    d = ImageDraw.Draw(img)
    try:
        e = Image.open(os.path.join(A, "marca", ESCUDOS[escudo_pena])).convert("RGBA")
        e = e.crop(e.getbbox())
        e.thumbnail((96, 96), Image.LANCZOS)
        sombra = Image.new("RGBA", (W, H))
        sombra.alpha_composite(Image.new("RGBA", e.size, (0, 0, 0, 0)), (0, 0))
        m = e.split()[3].point(lambda v: min(v, 150))
        sombra.paste((0, 0, 0, 150), (52, 52 + yo), m)
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
        img.alpha_composite(e, (50 + (96 - e.width) // 2, 44 + yo + (96 - e.height) // 2))
    except OSError:
        pass
    texto_sombra(img, (162, 50 + yo), "MAREXADA", f_big(44), sombra=230, desenfoque=6)
    texto_sombra(img, (162, 92 + yo), "CELESTE", f_big(44), fill=CELESTE, sombra=230, desenfoque=6)
    d = ImageDraw.Draw(img)
    f = f_pop(23)
    w = ancho(d, etiqueta, f) + 44
    d.rounded_rectangle([W - 54 - w, 66 + yo, W - 54, 116 + yo], radius=25, fill=(6, 18, 40, 150), outline=CELESTE, width=3)
    d.text((W - 54 - w + 22, 75 + yo), etiqueta, font=f, fill=BLANCO)


def cristal(img, caja, radio=30, relleno=(10, 30, 62, 205), borde=(150, 200, 245, 110)):
    sombra = Image.new("RGBA", (W, H))
    x0, y0, x1, y1 = caja
    ImageDraw.Draw(sombra).rounded_rectangle([x0 + 4, y0 + 16, x1 + 4, y1 + 16], radio, fill=(0, 0, 0, 140))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)))
    capa = Image.new("RGBA", (W, H))
    ImageDraw.Draw(capa).rounded_rectangle(caja, radio, fill=relleno, outline=borde, width=2)
    img.alpha_composite(capa)


def texto_sombra(img, xy, txt, f, fill=BLANCO, sombra=170, desenfoque=10):
    s = Image.new("RGBA", (W, H))
    ImageDraw.Draw(s).text((xy[0] + 4, xy[1] + 8), txt, font=f, fill=(0, 0, 0, sombra))
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(desenfoque)))
    ImageDraw.Draw(img).text(xy, txt, font=f, fill=fill)


def pie(img):
    d = ImageDraw.Draw(img)
    if HIST:                                                           # historia: sin barra a pie de imagen (la tapa Instagram), una píldora más arriba
        txt = "marexadaceleste.com  ·  #MarexadaCeleste"
        f = f_pop(26, "Medium")
        w = ancho(d, txt, f) + 60
        cristal(img, ((W - w) / 2, H - 330, (W + w) / 2, H - 262), 34)
        centrado(ImageDraw.Draw(img), H - 313, txt, f, fill=SUAVE)
        return
    d.rectangle([0, H - 78, W, H], fill=(4, 12, 28, 235))
    d.rectangle([0, H - 78, W, H - 72], fill=CELESTE)
    centrado(d, H - 58, "marexadaceleste.com   ·   #MarexadaCeleste   ·   623 785 395", f_pop(25, "Medium"), fill=SUAVE)


def escudo(img, cx, cy, slug, r=112, aro=CELESTE):
    d = ImageDraw.Draw(img)
    sombra = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sombra).ellipse([cx - r, cy - r + 16, cx + r, cy + r + 16], fill=(0, 0, 0, 150))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
    d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=aro)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO)
    m = glob.glob(os.path.join(A, "escudos", f"{slug}-logo-footylogos.png"))
    if m:
        c = Image.open(m[0]).convert("RGBA")
        c = c.crop(c.getbbox())
        k = min(r * 1.4 / c.width, r * 1.4 / c.height)
        c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
        img.alpha_composite(c, (cx - c.width // 2, cy - c.height // 2))
    else:
        s = "".join(p[0] for p in slug.split("-")[:3]).upper()
        centrado(d, cy - 50, s, f_big(90), fill=NAVY, x=cx)


def nombre_equipo(slug):
    return (EQUIPOS.get(slug) or {}).get("nombre") or slug.replace("-", " ").title()


MESES_GL = {"enero": "xaneiro", "febrero": "febreiro", "marzo": "marzo", "abril": "abril", "mayo": "maio", "junio": "xuño", "julio": "xullo",
            "agosto": "agosto", "septiembre": "setembro", "setiembre": "setembro", "octubre": "outubro", "noviembre": "novembro", "diciembre": "decembro"}


def mes_gl(t):
    return re.sub(r"[a-záéíóú]+", lambda m: MESES_GL.get(m.group(0).lower(), m.group(0)), t or "", flags=re.I)


def nombre_corto(slug, datos=None):
    """«Celta» para el Celta (o el nombre que traiga el dato) y el nombre del rival tal cual."""
    if slug.startswith("celta"):
        return "Celta"
    return nombre_equipo(slug)


def cara_circular(ruta, r):
    c = Image.open(ruta).convert("RGBA")
    lado = min(c.width, c.height)
    c = c.crop(((c.width - lado) // 2, 0, (c.width - lado) // 2 + lado, lado)).resize((2 * r, 2 * r), Image.LANCZOS)
    fondo = Image.new("RGBA", (2 * r, 2 * r), (24, 60, 110, 255))
    fondo.alpha_composite(c)
    mask = Image.new("L", (2 * r, 2 * r))
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    fondo.putalpha(mask)
    return fondo


def cruz(d, cx, cy, r, color=ROJO):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO)
    g, l = r * 0.36, r * 0.62
    d.rectangle([cx - g / 2, cy - l, cx + g / 2, cy + l], fill=color)
    d.rectangle([cx - l, cy - g / 2, cx + l, cy + g / 2], fill=color)


# ---------------------------------------------------------------- RESULTADO
def resultado(datos):
    import re
    gl, gv = int(datos["goles_local"]), int(datos["goles_visitante"])
    celta_local = datos["local"].startswith("celta")
    gc, gr = (gl, gv) if celta_local else (gv, gl)
    europa = datos.get("competicion") == "europa"
    if gc > gr:
        veredicto, color, foto, foco = "VITORIA!", CELESTE, "fondo_victoria.jpg", 0.55
    elif gc == gr:
        veredicto, color, foto, foco = "EMPATE", (225, 235, 248), "fondo_gol.jpg", 0.5
    else:
        veredicto, color, foto, foco = "SEGUIMOS", (230, 120, 128), "fondo_inicio.jpg", 0.5
    if europa and gc <= gr:
        foto, foco = "fondo_europa.jpg", 0.4
    img = lienzo(foto, 760, foco)
    cabecera(img, "RESULTADO FINAL", escudo_del_dia(datos))
    # veredicto en banda inclinada sobre la foto
    banda = Image.new("RGBA", (W + 240, 170))
    db = ImageDraw.Draw(banda)
    db.rectangle([0, 22, W + 240, 148], fill=color + (255,))
    db.rectangle([0, 152, W + 240, 160], fill=NAVY + (255,))
    fv = f_big(132)
    db.text(((W + 240 - db.textlength(veredicto, font=fv)) / 2, -6), veredicto, font=fv, fill=NAVY)
    banda = banda.rotate(5, resample=Image.BICUBIC, expand=True)
    sb = Image.new("RGBA", (W, H))
    sb.alpha_composite(banda, ((W - banda.width) // 2 + 6, 470))
    img.alpha_composite(Image.eval(sb, lambda v: v).filter(ImageFilter.GaussianBlur(1)))
    # marcador en tarjeta de cristal
    cristal(img, (50, 690, W - 50, 990), 36)
    d = ImageDraw.Draw(img)
    sub = "  ·  ".join(x for x in ((datos.get("jornada") or "").upper(), (datos.get("lugar") or "").upper()) if x)
    centrado(d, 952, sub, f_pop(22, "Medium"), fill=CELESTE)
    cy = 820
    escudo(img, 185, cy, datos["local"], r=86, aro=CELESTE if celta_local else BLANCO)
    escudo(img, W - 185, cy, datos["visitante"], r=86, aro=BLANCO if celta_local else CELESTE)
    fm = f_big(230)
    marcador = f"{gl}-{gv}"
    w = ImageDraw.Draw(img).textlength(marcador, font=fm)
    texto_sombra(img, ((W - w) / 2, cy - 130), marcador, fm)
    d = ImageDraw.Draw(img)
    for cx, slug in ((185, datos["local"]), (W - 185, datos["visitante"])):
        n = nombre_equipo(slug)
        centrado(d, cy + 100, n, encajar(d, n, "Bold", 26, 300), x=cx)
    # goleadores (con la cara del jugador del Celta si la tenemos)
    y0 = 1020
    fg, fm2 = f_pop(31), f_pop(25, "Medium")
    for lado, x0, al in (("goleadores_local", 70, "izq"), ("goleadores_visitante", W - 70, "der")):
        y = y0
        celta = (lado == "goleadores_local") == celta_local
        for g in (datos.get(lado) or [])[:2]:
            m = re.match(r"(.*?)\s*(\d+(?:\+\d+)?'?)$", g.strip())
            nom, minuto = (m.group(1), m.group(2)) if m else (g, "")
            ruta = caras.buscar(nom) if celta else None
            r = 42 if ruta else 16
            cx = x0 + r if al == "izq" else x0 - r
            d = ImageDraw.Draw(img)
            if ruta:
                img.alpha_composite(cara_circular(ruta, r), (cx - r, y))
                d = ImageDraw.Draw(img)
                d.ellipse([cx - r, y, cx + r, y + 2 * r], outline=CELESTE, width=3)
            else:
                d.ellipse([cx - 14, y + 28, cx + 14, y + 56], fill=BLANCO)
            tx = cx + r + 18 if al == "izq" else cx - r - 18
            for txt, f, col, dy in ((nom, fg, BLANCO, 2), (minuto, fm2, CELESTE, 44)):
                w = ancho(d, txt, f)
                d.text((tx if al == "izq" else tx - w, y + dy), txt, font=f, fill=col)
            y += 102
    if not (datos.get("goleadores_local") or datos.get("goleadores_visitante")):      # sin goleadores: lema de la peña para no dejar el hueco vacío
        d = ImageDraw.Draw(img)
        texto_sombra(img, ((W - ancho(d, "AFOUTEZA E CORAZÓN", f_big(110))) / 2, 1050), "AFOUTEZA E CORAZÓN", f_big(110), fill=CELESTE)
        centrado(ImageDraw.Draw(img), 1185, "Seguimos xuntos, peña!" if gc < gr else "Xuntos ata o final, peña!", f_pop(28, "Medium"), fill=SUAVE)
    if datos.get("goleadores_local") or datos.get("goleadores_visitante"):
        ImageDraw.Draw(img).line([(W // 2, y0 + 8), (W // 2, y0 + 180)], fill=CELESTE, width=2)
    pie(img)
    return img


# ---------------------------------------------------------------- CONVOCATORIA
def convocatoria(datos):
    img = lienzo("fondo_inicio.jpg", 640, 0.35)
    cabecera(img, (datos.get("jornada") or "CONVOCATORIA").upper(), escudo_del_dia(datos))
    fc = f_big(190)
    w = ImageDraw.Draw(img).textlength("CONVOCADOS", font=fc)
    texto_sombra(img, ((W - w) / 2, 300), "CONVOCADOS", fc, sombra=210, desenfoque=14)
    # tira del partido
    y = 540
    cristal(img, (80, y, W - 80, y + 104), 52)
    escudo(img, 142, y + 52, datos["local"], r=38)
    escudo(img, W - 142, y + 52, datos["visitante"], r=38)
    d = ImageDraw.Draw(img)
    rival = nombre_equipo(datos["visitante"] if datos["local"].startswith("celta") else datos["local"])
    t1 = ("vs " if datos["local"].startswith("celta") else "en casa do ") + rival
    centrado(d, y + 12, t1, encajar(d, t1, "Bold", 34, 620))
    t2 = " · ".join(x for x in (datos.get("fecha_hora"), datos.get("lugar")) if x)
    centrado(d, y + 60, t2, f_pop(25, "Medium"), fill=CELESTE)
    # dorsales en tres columnas
    jug = sorted(datos.get("convocados") or [], key=lambda j: j.get("dorsal") or 99)
    cols, x0, y0, cw = 3, 66, 672, (W - 132) / 3
    filas = (len(jug) + cols - 1) // cols
    fondo_y = 1150 if datos.get("bajas") else 1240
    fh = min(66, (fondo_y - y0) / max(filas, 1))
    for i, j in enumerate(jug):
        c, r = i // filas, i % filas
        x, yy = x0 + c * cw, y0 + r * fh
        num = str(j.get("dorsal") or "")
        fn = f_big(fh * 0.9)
        d.text((x + 58 - ancho(d, num, fn), yy - fh * 0.1), num, font=fn, fill=CELESTE)
        partes = j["nombre"].split()
        nom = partes[-1] if len(partes) > 1 and len(j["nombre"]) > 15 else j["nombre"]
        d.text((x + 72, yy + fh * 0.2), nom, font=encajar(d, nom, "Bold", 26, cw - 84), fill=BLANCO)
    bajas = datos.get("bajas") or []
    if bajas:
        yb = 1168
        cristal(img, (66, yb, W - 66, yb + 72), 22, relleno=(130, 26, 38, 215), borde=(255, 150, 160, 120))
        d = ImageDraw.Draw(img)
        txt = "BAIXAS: " + ", ".join(b["nombre"] for b in bajas)
        d.text((92, yb + 19), txt, font=encajar(d, txt, "Medium", 25, W - 184, 16), fill=BLANCO)
    pie(img)
    return img


# ---------------------------------------------------------------- PARTE MÉDICO
VERDE = (60, 210, 120)


def _check(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO)
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], fill=(24, 160, 88))
    k = r / 20
    d.line([(cx - 9 * k, cy + 1 * k), (cx - 2 * k, cy + 8 * k), (cx + 10 * k, cy - 7 * k)], fill=BLANCO, width=max(3, int(5 * k)), joint="curve")


def partemedico(datos):
    import parte_gl
    parte_gl.traducir_parte(datos)                                     # en gallego y las altas arriba
    t0 = 140 if HIST else 0                                            # desplazamiento del bloque del título en historia
    img = lienzo("fondo_ciudad_deportiva.jpg", 740 if HIST else 520, 0.35)
    cabecera(img, datos.get("tag") or "REAL CLUB CELTA", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    ft = f_big(140)
    w = d.textlength("PARTE MÉDICO", font=ft)
    x = (W - w - 120) / 2
    cruz(d, int(x + 50), 318 + t0, 50)
    texto_sombra(img, (x + 120, 238 + t0), "PARTE MÉDICO", ft, sombra=210, desenfoque=14)
    d = ImageDraw.Draw(img)
    if datos.get("actualizado"):
        pg = f"  ·  {datos['pagina']}" if datos.get("pagina") else ""
        centrado(d, 405 + t0, "Actualizado: " + mes_gl(datos["actualizado"]) + pg, f_pop(26, "Medium"), fill=CELESTE)
    les = datos.get("lesionados") or []
    vis = les[:6]
    y = 640 if HIST else 470
    hueco = (H - 395 if HIST else 1252) - y
    alto = min(196 if HIST else 150, (hueco - 14 * (len(vis) - 1)) / max(len(vis), 1))
    for p in vis:
        alta = bool(p.get("alta"))
        a = alto + (8 if alta else 0)
        if alta:                                                       # el alta brilla: verde intenso, borde claro y halo
            halo = Image.new("RGBA", (W, H))
            ImageDraw.Draw(halo).rounded_rectangle([50, y - 6, W - 50, y + a + 6], 30, fill=VERDE + (150,))
            img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(18)))
            cristal(img, (56, y, W - 56, y + a), 26, relleno=(18, 132, 74, 240), borde=(170, 255, 205, 255))
        else:
            cristal(img, (56, y, W - 56, y + a), 26)
            ImageDraw.Draw(img).rounded_rectangle([56, y + 20, 64, y + a - 20], 4, fill=ROJO)
        d = ImageDraw.Draw(img)
        r = int(a / 2 - 14)
        cx, cy = 96 + r, int(y + a / 2)
        ruta = caras.buscar(p["nombre"], plantilla=True)
        if ruta:
            img.alpha_composite(cara_circular(ruta, r), (cx - r, cy - r))
            d = ImageDraw.Draw(img)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(200, 255, 220) if alta else CELESTE, width=4 if alta else 3)
            (_check if alta else cruz)(d, cx + int(r * 0.72), cy + int(r * 0.72), 18)
        else:
            (_check if alta else cruz)(d, cx, cy, r - 6)
        xt = cx + r + 24
        maxw = W - 56 - 210 - xt
        d.text((xt, y + a * 0.12), p["nombre"], font=encajar(d, p["nombre"], "Bold", 38 if alta else 35, maxw + 60), fill=BLANCO)
        if alta:
            d.text((xt, y + a * 0.47), "De volta! Xa está dispoñible 💪".replace(" 💪", ""), font=f_pop(25, "Medium"), fill=(220, 255, 232))
            diag = p.get("diagnostico") or ""
            if diag and a >= 120:
                d.text((xt, y + a * 0.72), "Recuperado: " + diag[0].lower() + diag[1:], font=encajar(d, "Recuperado: " + diag, "Regular", 20, maxw, 14), fill=(190, 240, 210))
        else:
            diag = p.get("diagnostico") or ""
            d.text((xt, y + a * 0.46), diag, font=encajar(d, diag, "Regular", 24, maxw, 16), fill=SUAVE)
            obs = p.get("observaciones") or p.get("tratamiento") or ""
            if obs and a >= 120:
                d.text((xt, y + a * 0.72), obs, font=encajar(d, obs, "Medium", 21, maxw, 15), fill=CELESTE)
        fecha = p.get("fecha_alta") if alta else p.get("fecha")
        try:
            corta = datetime.date.fromisoformat(fecha).strftime("%d/%m")
        except (TypeError, ValueError):
            corta = "—"
        if alta:
            fa = f_big(min(70, a * 0.5))
            d.text((W - 92 - ancho(d, "ALTA", fa), y + a * 0.1), "ALTA", font=fa, fill=BLANCO)
            fe = f_pop(22, "Medium")
            d.text((W - 92 - ancho(d, corta, fe), y + a * 0.62), corta, font=fe, fill=(220, 255, 232))
        else:
            fe, ff = f_pop(19, "Medium"), f_big(min(58, a * 0.42))
            d.text((W - 92 - ancho(d, "DENDE", fe), y + a * 0.2), "DENDE", font=fe, fill=CELESTE)
            d.text((W - 92 - ancho(d, corta, ff), y + a * 0.38), corta, font=ff, fill=BLANCO)
        y += a + 14
    if len(les) > len(vis):
        centrado(ImageDraw.Draw(img), y - 4, f"+ {len(les) - len(vis)} máis no parte completo", f_pop(22, "Medium"), fill=SUAVE)
    pie(img)
    return img


# ---------------------------------------------------------------- ALTA (v104: cuando la única novidade do parte é un alta)
def alta(datos):
    """Un jugador recibe el alta: su foto grande (recortada, sin fondo), «DE VOLTA!» y de qué se recuperó."""
    dy = 380 if HIST else 0
    dy2 = dy - 60 if HIST else 0                                       # texto e info: algo más arriba para no pisar la píldora del pie                                            # en historia todo el bloque baja y la foto crece
    img = lienzo("fondo_victoria.jpg", 760 + dy, 0.5)
    cabecera(img, "PARTE MÉDICO", escudo_del_dia(datos))
    halo = Image.new("RGBA", (W, H))
    ImageDraw.Draw(halo).ellipse([W // 2 - 330, 170 + dy // 2, W // 2 + 330, 830 + dy], fill=VERDE + (120,))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(90)))
    ruta = caras.buscar(datos["nombre"], plantilla=True)
    base_y = 860 + dy
    if ruta:
        c = Image.open(ruta).convert("RGBA")
        c = c.crop(c.getbbox())
        k = (690 + (150 if HIST else 0)) / c.height
        c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
        fundido = Image.linear_gradient("L").resize(c.size).point(lambda v: 255 if v < 150 else int(255 * (255 - v) / 105))
        c.putalpha(Image.composite(c.split()[3], Image.new("L", c.size, 0), fundido))      # la foto se funde por abajo
        sombra = Image.new("RGBA", (W, H))
        sombra.paste((0, 0, 0, 170), ((W - c.width) // 2 + 10, base_y - c.height + 14), c.split()[3])
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)))
        img.alpha_composite(c, ((W - c.width) // 2, base_y - c.height))
    else:
        _check(ImageDraw.Draw(img), W // 2, 520 + dy // 2, 170)
    # degradado bajo la foto para que el texto se lea
    capa = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(capa)
    for y in range(640 + dy, 900 + dy):
        dc.line([(0, y), (W, y)], fill=NAVY + (int(255 * ((y - 640 - dy) / 260) ** 1.3),))
    dc.rectangle([0, 900 + dy, W, H], fill=NAVY + (255,))
    img.alpha_composite(capa)
    # banda verde «DE VOLTA!»
    banda = Image.new("RGBA", (W + 240, 170))
    db = ImageDraw.Draw(banda)
    db.rectangle([0, 22, W + 240, 148], fill=(46, 196, 110, 255))
    fv = f_big(132)
    db.text(((W + 240 - db.textlength("DE VOLTA!", font=fv)) / 2, -6), "DE VOLTA!", font=fv, fill=BLANCO)
    banda = banda.rotate(4, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(banda, ((W - banda.width) // 2, 760 + dy2))
    d = ImageDraw.Draw(img)
    fn = f_big(110)
    nombre = datos["nombre"].upper()
    while ancho(d, nombre, fn) > W - 120 and fn.size > 60:
        fn = f_big(fn.size - 4)
    texto_sombra(img, ((W - ancho(d, nombre, fn)) / 2, 950 + dy2), nombre, fn)
    d = ImageDraw.Draw(img)
    centrado(d, 1080 + dy2, "RECIBE A ALTA MÉDICA", f_pop(34), fill=(140, 240, 180))
    diag = datos.get("diagnostico") or ""
    if diag:
        t = "Recuperado: " + diag[0].lower() + diag[1:]
        centrado(d, 1140 + dy2, t, encajar(d, t, "Regular", 26, W - 140, 16), fill=SUAVE)
    try:
        f = datetime.date.fromisoformat(datos.get("fecha_alta") or "").strftime("%d/%m/%Y")
        centrado(d, 1190 + dy2, f"Alta: {f}", f_pop(24, "Medium"), fill=CELESTE)
    except ValueError:
        pass
    pie(img)
    return img


# ---------------------------------------------------------------- PIES (texto que acompaña a cada publicación, sempre en galego)
def _hashtag(slug):
    import unicodedata
    n = (EQUIPOS.get(slug) or {}).get("corto") or nombre_equipo(slug)
    p = n.split()
    if len(p) > 1 and p[0].lower() in ("rc", "cd", "ud", "cf", "sd", "rcd", "real", "deportivo", "club", "atletico", "athletic", "ca"):
        n = "".join(p[:2]) if p[0].lower() in ("real", "atletico", "athletic") else p[1]
    else:
        n = p[0]
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]", "", n.title())


def _comp(datos):
    return {"laliga": "#LaLiga", "europa": "#UEL", "copa": "#CopaDelRey", "hypermotion": "#LaLigaHypermotion"}.get(
        datos.get("logo") or ("europa" if datos.get("competicion") == "europa" else "laliga"), "#LaLiga")


FIJOS = "#RCCelta #Celta #CeltaDeVigo #MarexadaCeleste #Vigo #Afouteza"
SOCIO = "Aínda non es da peña? Escríbenos ao 623 785 395 📲"


def _lista(nombres):
    return ", ".join(nombres[:-1]) + (" e " if len(nombres) > 1 else "") + nombres[-1] if nombres else ""


def pie_feed(datos):
    t = datos["tipo"]
    if t == "resultado":
        celta_local = datos["local"].startswith("celta")
        gl, gv = int(datos["goles_local"]), int(datos["goles_visitante"])
        gc, gr = (gl, gv) if celta_local else (gv, gl)
        rival_slug = datos["visitante"] if celta_local else datos["local"]
        marcador = f"{nombre_corto(datos['local'])} {gl}-{gv} {nombre_corto(datos['visitante'])}"
        cab = ("💙 TRES PUNTOS QUE SABEN A GLORIA! 💙" if gc > gr else "🤝 UN PUNTO PARA SEGUIR SUMANDO" if gc == gr
               else "💪 HOXE NON PUIDO SER… SEGUIMOS!")
        txt = marcador + (f" en {datos['lugar']}" if datos.get("lugar") else "") + "."
        goles = datos.get("goleadores_local" if celta_local else "goleadores_visitante") or []
        if goles:
            txt += f" Goles celestes: {_lista(goles)}."
        rem = "Seguimos! Afouteza e corazón 🔥" if gc >= gr else "Á próxima, todos xuntos. Afouteza e corazón 💙"
        tags = f"#Celta{_hashtag(rival_slug)} {_comp(datos)} {FIJOS}"
        return f"{cab}\n\n{txt}\n\n{rem}\n\n{SOCIO}\n.\n.\n{tags}"
    if t == "convocatoria":
        celta_local = datos["local"].startswith("celta")
        rival_slug = datos["visitante"] if celta_local else datos["local"]
        n = len(datos.get("convocados") or [])
        txt = (f"Estes son os {n} elixidos para {'recibir ao' if celta_local else 'visitar ao'} {nombre_equipo(rival_slug)}"
               + (f" ({datos['fecha_hora']})" if datos.get("fecha_hora") else "") + (f" en {datos['lugar']}" if datos.get("lugar") else "") + ".")
        baixas = [b["nombre"] for b in datos.get("bajas") or []]
        if baixas:
            txt += f"\n\n❌ Baixas: {_lista(baixas)}."
        tags = f"#Celta{_hashtag(rival_slug)} #Convocatoria {_comp(datos)} {FIJOS}"
        return f"📋 XA TEMOS CONVOCATORIA!\n\n{txt}\n\n{'Vémonos na grada! 💙' if celta_local else 'Forza Celta! 💙'}\n.\n.\n{tags}"
    if t == "partemedico":
        les = [x["nombre"] for x in datos.get("lesionados") or [] if not x.get("alta")]
        altas = [x["nombre"] for x in datos.get("lesionados") or [] if x.get("alta")]
        if les:
            txt = f"{len(les)} {'xogador segue' if len(les) == 1 else 'xogadores seguen'} en recuperación: {_lista(les)}."
        else:
            txt = "Ningún xogador en baixa por lesión! 🙌"
        if altas:
            txt += f"\n\n✅ {'Recibe a alta' if len(altas) == 1 else 'Reciben a alta'}: {_lista(altas)}."
        act = f"Parte médico actualizado polo club ({mes_gl(datos['actualizado'])}). " if datos.get("actualizado") else ""
        return f"🏥 ASÍ ESTÁ A ENFERMARÍA CELESTE\n\n{act}{txt}\n\nMoita forza, rapaces! Volvede axiña 💪💙\n.\n.\n#ParteMédico {FIJOS}"
    if t == "alta":
        diag = datos.get("diagnostico") or ""
        rec = f" Supera a súa lesión ({diag[0].lower() + diag[1:]})" if diag else ""
        return (f"✅ {datos['nombre'].upper()} ESTÁ DE VOLTA!\n\n{datos['nombre']} recibe a alta médica.{rec} e xa está dispoñible "
                f"para axudar ao equipo. Que ganas de verte de novo no campo! 💙\n.\n.\n#ParteMédico #DeVolta {FIJOS}")
    return ""


RENDER = {"resultado": resultado, "convocatoria": convocatoria, "partemedico": partemedico, "alta": alta}


def generar(ruta_json, salida):
    datos = json.load(open(ruta_json, encoding="utf-8"))
    img = RENDER[datos["tipo"]](datos).convert("RGB")
    img.save(salida, quality=90, optimize=True, subsampling=0)
    return salida


if __name__ == "__main__":
    print(generar(sys.argv[1], sys.argv[2]))
