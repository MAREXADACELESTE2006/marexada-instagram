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
def lienzo(foto, alto_foto=720, foco=0.45, desenfoque=0):
    """v104: la FOTO es la protagonista. Nítida y a todo color arriba (con un toque azul celeste), se funde en azul marino
    hacia abajo, donde va la información. Arriba, una sombra suave para que la cabecera se lea."""
    img = Image.new("RGB", (W, H), NAVY)
    try:
        f = foto.convert("RGB") if isinstance(foto, Image.Image) else Image.open(foto if os.path.isabs(foto) else os.path.join(A, "fondos", foto)).convert("RGB")
        k = max(W / f.width, alto_foto / f.height) * 1.02
        f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1), Image.LANCZOS)
        x = (f.width - W) // 2
        y = int(max(0, min(f.height - alto_foto, (f.height - alto_foto) * foco)))
        f = f.crop((x, y, x + W, y + alto_foto))
        if desenfoque:
            f = f.filter(ImageFilter.GaussianBlur(desenfoque))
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
    global ULTIMO_ESCUDO
    ULTIMO_ESCUDO = escudo_pena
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


def pildoras(img, y, textos, color=CELESTE, tam=32):
    """Fila centrada de píldoras (posición, edad, contrato…) con borde celeste: más cuidado que una línea de texto suelta."""
    textos = [t for t in textos if t]
    if not textos:
        return
    d = ImageDraw.Draw(img)
    while True:
        f = f_pop(tam, "Bold")
        anchos = [ancho(d, t.upper(), f) + 56 for t in textos]
        total = sum(anchos) + 18 * (len(textos) - 1)
        if total <= W - 100 or tam <= 20:
            break
        tam -= 2
    x = (W - total) / 2
    alto = tam + 34
    for t, a in zip(textos, anchos):
        capa = Image.new("RGBA", (W, H))
        ImageDraw.Draw(capa).rounded_rectangle([x, y, x + a, y + alto], alto // 2, fill=(10, 34, 70, 200), outline=color + (255,), width=3)
        img.alpha_composite(capa)
        d = ImageDraw.Draw(img)
        d.text((x + 28, y + 15), t.upper(), font=f, fill=BLANCO)
        x += a + 18


def destellos(img, semilla, zona=(40, 220, 1040, 1000), n=16):
    """Destellos de 4 puntas (blancos y celestes) repartidos por la zona, sin tapar el centro (la cara). Siempre iguales para el mismo jugador."""
    import random
    rnd = random.Random(sum(map(ord, semilla)))
    capa = Image.new("RGBA", (W, H))
    brillo = Image.new("RGBA", (W, H))
    dc, db = ImageDraw.Draw(capa), ImageDraw.Draw(brillo)
    hechos = 0
    while hechos < n:
        x, y = rnd.randint(zona[0], zona[2]), rnd.randint(zona[1], zona[3])
        if abs(x - W / 2) < 250 and y > 330:
            continue
        r = rnd.choice((10, 14, 18, 24, 34))
        col = rnd.choice(((255, 255, 255), (255, 255, 255), CELESTE))
        pts = [(x, y - r), (x + r * 0.16, y - r * 0.16), (x + r, y), (x + r * 0.16, y + r * 0.16), (x, y + r), (x - r * 0.16, y + r * 0.16), (x - r, y), (x - r * 0.16, y - r * 0.16)]
        dc.polygon(pts, fill=col + (235,))
        db.ellipse([x - r, y - r, x + r, y + r], fill=col + (120,))
        hechos += 1
    img.alpha_composite(brillo.filter(ImageFilter.GaussianBlur(9)))
    img.alpha_composite(capa)


def suelo(img, desde=1380):
    """v107, solo historias: la parte de abajo (bajo los datos y el pie) deja de ser un azul liso: grada de fondo muy suave que aparece poco a
    poco, y dos franjas en diagonal, roja y celeste. Se pinta ANTES del texto de esa zona para no taparlo."""
    if not HIST:
        return
    try:
        f = Image.open(os.path.join(A, "fondos", "fondo_gol.jpg")).convert("RGB")
        alto = H - desde
        k = max(W / f.width, alto / f.height) * 1.05
        f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1), Image.LANCZOS)
        f = f.crop(((f.width - W) // 2, int((f.height - alto) * 0.55), (f.width - W) // 2 + W, int((f.height - alto) * 0.55) + alto))
        f = ImageEnhance.Color(f.filter(ImageFilter.GaussianBlur(4))).enhance(1.1)
        f = Image.blend(f, Image.new("RGB", f.size, (20, 70, 140)), 0.30)
        rampa = Image.linear_gradient("L").resize((W, alto)).point(lambda v: int(min(1.0, v / 100) * 190))      # de 0 (arriba) a 150 (abajo)
        capa = Image.new("RGBA", (W, H))
        capa.paste(f, (0, desde), rampa)
        img.alpha_composite(capa)
    except OSError:
        pass
    franjas = Image.new("RGBA", (W, H))
    df = ImageDraw.Draw(franjas)
    df.polygon([(0, H - 190), (W, H - 250), (W, H - 228), (0, H - 168)], fill=(222, 36, 50, 235))
    df.polygon([(0, H - 160), (W, H - 220), (W, H - 208), (0, H - 148)], fill=CELESTE + (235,))
    img.alpha_composite(franjas)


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


ULTIMO_ESCUDO = "azul"        # el escudo de la peña que se usó en la cabecera (el pie de las historias usa el otro)


def pie(img):
    d = ImageDraw.Draw(img)
    if HIST:                                                           # historia: tarjeta grande con escudo, web y hashtag (sobre la zona que tapa Instagram)
        f1, f2 = f_pop(54, "Bold"), f_pop(42, "Bold")
        t1, t2 = "marexadaceleste.com", "#MarexadaCeleste"
        tw = max(ancho(d, t1, f1), ancho(d, t2, f2))
        ladoe = 112
        w = ladoe + 34 + tw + 84
        x0, y0 = (W - w) / 2, H - 385
        cristal(img, (x0, y0, x0 + w, y0 + 152), 40, relleno=(8, 26, 56, 225), borde=(150, 205, 250, 170))
        try:
            otro = "rojo" if ULTIMO_ESCUDO == "azul" else "azul"
            e = Image.open(os.path.join(A, "marca", ESCUDOS[otro])).convert("RGBA")
            e = e.crop(e.getbbox())
            e.thumbnail((ladoe, ladoe), Image.LANCZOS)
            img.alpha_composite(e, (int(x0 + 40 + (ladoe - e.width) / 2), int(y0 + (152 - e.height) / 2)))
        except OSError:
            pass
        d = ImageDraw.Draw(img)
        xt = x0 + 40 + ladoe + 34
        d.text((xt, y0 + 18), t1, font=f1, fill=BLANCO)
        d.text((xt, y0 + 84), t2, font=f2, fill=CELESTE)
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
    suelo(img, H - 520)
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
    hueco = (H - 455 if HIST else 1252) - y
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
    dy2 = dy - 100 if HIST else 0                                       # texto e info: algo más arriba para no pisar la píldora del pie                                            # en historia todo el bloque baja y la foto crece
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
    destellos(img, datos["nombre"], zona=(40, 200, 1040, 900), n=14)
    # degradado bajo la foto para que el texto se lea
    capa = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(capa)
    for y in range(640 + dy, 900 + dy):
        dc.line([(0, y), (W, y)], fill=NAVY + (int(255 * ((y - 640 - dy) / 260) ** 1.3),))
    dc.rectangle([0, 900 + dy, W, H], fill=NAVY + (255,))
    img.alpha_composite(capa)
    suelo(img)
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
    texto_sombra(img, ((W - ancho(d, nombre, fn)) / 2, 960 + dy2), nombre, fn)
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


# ---------------------------------------------------------------- FICHAJES / RENOVACIONES / CESIONES / SALIDAS (v107)
ACCIONES = {   # banner, color de la banda, color del texto de la banda, subtítulo
    "fichaje": ("BENVIDO!", (138, 198, 240), NAVY, "NOVO XOGADOR DO {club}"),
    "renovacion": ("RENOVA!", (244, 196, 70), NAVY, "RENOVA CO {club}"),
    "cesion": ("CEDIDO!", (240, 150, 70), NAVY, "XOGARÁ CEDIDO"),
    "salida": ("GRAZAS!", (235, 240, 248), NAVY, "UNHA NOVA ETAPA"),
}


def _es_grafico_club(im):
    """¿Es el gráfico de fichaje del club (nombre a la izquierda sobre fondo celeste liso y el jugador a la derecha)? Se nota en que la
    mitad izquierda es casi toda azul claro (en los gráficos reales 87-93 %; en una foto normal, menos del 45 %)."""
    im = im.convert("RGB")
    izq = im.crop((0, 0, int(im.width * 0.45), im.height)).resize((90, 90))
    px = list(izq.getdata())
    return sum(1 for r, g, b in px if b > r + 35 and b > 150) / len(px) >= 0.6


def fichaje(datos):
    if datos.get("accion") == "renovacion" and HIST and caras.buscar(datos["nombre"], plantilla=True) and os.environ.get("FICHAJES_FOTO") not in ("grafico", "oro"):
        return renovacion(datos)                  # v107: renovaciones con la cara de la plantilla, diseño propio en los colores de la peña
    """Historia de fichaje, renovación, cesión o salida. Foto: la IMAGEN PRINCIPAL DE LA NOTICIA del club (el club sube siempre una 16:9 del
    jugador), entera y sin recortar sobre su propio fondo desenfocado; si no hay, la cara recortada del jugador (assets/caras); y si
    tampoco, el escudo de la peña. Si prefieres la cara recortada cuando existe: variable FICHAJES_FOTO = cara."""
    banner, color, tcol, sub = ACCIONES.get(datos.get("accion"), ACCIONES["fichaje"])
    pena = datos.get("accion") == "renovacion" and os.environ.get("FICHAJES_COLORES") == "pena"      # renovación en los colores de la peña (celeste y rojo)
    if pena:
        color, tcol = (222, 36, 50), BLANCO
    club = "CELTA FORTUNA" if datos.get("equipo") == "fortuna" else "CELTA"
    dy = 380 if HIST else 0
    dy2 = dy - 100 if HIST else 0
    ruta = caras.buscar(datos["nombre"], plantilla=True)
    foto = os.path.join(datos.get("_carpeta") or "", datos["foto"]) if datos.get("foto") else None
    foto = foto if (foto and os.path.exists(foto)) else None
    # fichaje: la imagen del club (no hay otra). Renovación, cesión y salida: el jugador ya está en la plantilla, así que su cara recortada
    # (assets/caras) con el diseño propio; la imagen del club solo si no hay cara. FICHAJES_FOTO=grafico fuerza siempre la del club.
    prefiere_cara = bool(ruta) and (datos.get("accion") != "fichaje" or os.environ.get("FICHAJES_FOTO") == "cara") and os.environ.get("FICHAJES_FOTO") != "grafico"
    oro = datos.get("accion") == "renovacion"
    hero = bool(foto) and not prefiere_cara
    g = Image.open(foto).convert("RGB") if hero else None
    recorte = hero and os.environ.get("FICHAJES_FOTO") != "grafico" and _es_grafico_club(g)
    if recorte:                                   # el club pone el jugador en la mitad derecha de su gráfico: se recorta solo esa parte, a pantalla casi completa
        g = g.crop((int(g.width * 0.54), 0, g.width, g.height))
        img = lienzo(g, 1120 + dy // 3, 0.0)
    else:
        img = lienzo(foto if hero else "fondo_victoria.jpg", (900 if hero else 760) + dy, 0.3, desenfoque=28 if hero else 0)
    if oro and not hero:                          # renovación: la foto de fondo se apaga (antes de la cabecera) para que el año dorado destaque
        velo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(velo).rectangle([0, 0, W, 860 + dy], fill=NAVY + (165,))
        img.alpha_composite(velo)
    cabecera(img, "FICHAXES" if datos.get("accion") == "fichaje" else "MERCADO", escudo_del_dia(datos))
    if recorte:
        pass
    elif hero:
        f = Image.open(foto).convert("RGB")
        ancho_f = W - 80
        alto_f = min(int(f.height * ancho_f / f.width), 640 if HIST else 520)
        k = max(ancho_f / f.width, alto_f / f.height)
        f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1), Image.LANCZOS)
        f = f.crop(((f.width - ancho_f) // 2, (f.height - alto_f) // 2, (f.width - ancho_f) // 2 + ancho_f, (f.height - alto_f) // 2 + alto_f))
        y0 = 420 if HIST else 190
        sombra = Image.new("RGBA", (W, H))
        ImageDraw.Draw(sombra).rounded_rectangle([40, y0 + 14, W - 40, y0 + alto_f + 14], 30, fill=(0, 0, 0, 170))
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)))
        mascara = Image.new("L", f.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle([0, 0, f.width - 1, f.height - 1], 28, fill=255)
        img.paste(f, (40, y0), mascara)
        ImageDraw.Draw(img).rounded_rectangle([40, y0, W - 40, y0 + alto_f], 28, outline=CELESTE, width=4)
    else:
        halo = Image.new("RGBA", (W, H))
        tono = CELESTE if pena else color
        ImageDraw.Draw(halo).ellipse([W // 2 - 330, 170 + dy // 2, W // 2 + 330, 830 + dy], fill=(tono if oro else CELESTE) + (130 if oro else 110,))
        img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(90)))
        base_y = 860 + dy
        if oro:                                   # renovación: el año del contrato, gigante y dorado, detrás del jugador, con rayos de luz
            rayos = Image.new("RGBA", (W, H))
            dr = ImageDraw.Draw(rayos)
            cx0, cy0 = W // 2, base_y - 420
            for k in range(-6, 7):
                dr.polygon([(cx0, cy0), (cx0 + k * 190 - 55, cy0 - 900), (cx0 + k * 190 + 55, cy0 - 900)],
                           fill=((CELESTE if k % 2 == 0 else (222, 36, 50)) + (38,)) if pena else color + (34,))
            img.alpha_composite(rayos)
            anio = str(datos.get("contrato_hasta") or "")
            if anio:
                fa = f_big(560)
                wa = ImageDraw.Draw(img).textlength(anio, font=fa)
                capa_a = Image.new("RGBA", (W, H))
                ImageDraw.Draw(capa_a).text(((W - wa) / 2, base_y - 930), anio, font=fa, fill=tono + (70,), stroke_width=6, stroke_fill=tono + (235,))
                img.alpha_composite(capa_a)
        if ruta:
            c = Image.open(ruta).convert("RGBA")
            c = c.crop(c.getbbox())
            k = (690 + (150 if HIST else 0) + (60 if oro else 0)) / c.height
            c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
            fundido = Image.linear_gradient("L").resize(c.size).point(lambda v: 255 if v < 150 else int(255 * (255 - v) / 105))
            c.putalpha(Image.composite(c.split()[3], Image.new("L", c.size, 0), fundido))
            sombra = Image.new("RGBA", (W, H))
            sombra.paste((0, 0, 0, 170), ((W - c.width) // 2 + 10, base_y - c.height + 14), c.split()[3])
            img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)))
            img.alpha_composite(c, ((W - c.width) // 2, base_y - c.height))
        else:
            e = Image.open(os.path.join(A, "marca", ESCUDOS[escudo_del_dia(datos)])).convert("RGBA")
            e = e.crop(e.getbbox())
            e.thumbnail((520, 520), Image.LANCZOS)
            img.alpha_composite(e, ((W - e.width) // 2, base_y - 560))
    capa = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(capa)
    for y in range(640 + dy, 900 + dy):
        dc.line([(0, y), (W, y)], fill=NAVY + (int(255 * ((y - 640 - dy) / 260) ** 1.3),))
    dc.rectangle([0, 900 + dy, W, H], fill=NAVY + (255,))
    img.alpha_composite(capa)
    suelo(img)
    banda = Image.new("RGBA", (W + 240, 170))
    db = ImageDraw.Draw(banda)
    db.rectangle([0, 22, W + 240, 148], fill=color + (255,))
    fv = f_big(132)
    db.text(((W + 240 - db.textlength(banner, font=fv)) / 2, -6), banner, font=fv, fill=tcol)
    banda = banda.rotate(4, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(banda, ((W - banda.width) // 2, 760 + dy2))
    d = ImageDraw.Draw(img)
    fn = f_big(110)
    nombre = datos["nombre"].upper()
    while ancho(d, nombre, fn) > W - 120 and fn.size > 60:
        fn = f_big(fn.size - 4)
    texto_sombra(img, ((W - ancho(d, nombre, fn)) / 2, 960 + dy2), nombre, fn)
    d = ImageDraw.Draw(img)
    centrado(d, 1070 + dy2, sub.format(club=club), f_pop(40, "Bold"), fill=color)
    extra = None
    if datos.get("accion") == "fichaje" and datos.get("procedencia"):
        extra = f"Procedente: {datos['procedencia']}"
    elif datos.get("accion") in ("cesion", "salida") and datos.get("destino"):
        extra = f"Destino: {datos['destino']}"
    y = 1130 + dy2
    if extra:
        centrado(d, y, extra, encajar(d, extra, "Medium", 32, W - 120, 20), fill=SUAVE)
        y += 62
    pildoras(img, y, [datos.get("posicion"),
                      f"{datos['edad']} anos" if datos.get("edad") and datos.get("accion") == "fichaje" else None,
                      f"Dorsal {datos['dorsal']}" if datos.get("dorsal") and datos.get("accion") in ("fichaje", "renovacion") else None,
                      f"Contrato ata {datos['contrato_hasta']}" if datos.get("contrato_hasta") and datos.get("accion") in ("fichaje", "renovacion") else None])
    pie(img)
    return img


# ---------------------------------------------------------------- RENOVACIÓN (v107: diseño propio, colores de la peña)
ROJO_PENA = (222, 36, 50)


def _borde_pegatina(c, grosor=14, color=(255, 255, 255)):
    """Contorno tipo «pegatina» alrededor de un recorte (blanco nítido + resplandor celeste), como en los carteles deportivos."""
    a = c.split()[3]
    ed = a
    for _ in range(grosor // 7):
        ed = ed.filter(ImageFilter.MaxFilter(15))
    borde = Image.new("RGBA", c.size, color + (0,))
    borde.putalpha(ed)
    return borde


def renovacion(datos):
    """Renovación en formato historia: fondo de la peña (azul marino con luces celeste y roja), el AÑO del contrato gigante detrás, el
    jugador recortado con borde de pegatina, sello «RENOVADO» y banda roja. Necesita la cara recortada (assets/caras)."""
    ruta = caras.buscar(datos["nombre"], plantilla=True)
    anio = str(datos.get("contrato_hasta") or "")
    img = lienzo("balaidos_liga.jpeg", 1230, 0.5)                                  # la AFICIÓN de fondo: la grada celeste de Balaídos
    luces = Image.new("RGBA", (W, H))
    dl = ImageDraw.Draw(luces)
    dl.polygon([(0, 0), (520, 0), (0, 980)], fill=CELESTE + (60,))                 # cuña celeste (izquierda)
    dl.polygon([(W, 0), (W, 800), (500, 0)], fill=ROJO_PENA + (85,))               # cuña roja (derecha)
    img.alpha_composite(luces.filter(ImageFilter.GaussianBlur(3)))
    # el ESCUDO de la peña, enorme y transparente, detrás del jugador
    try:
        e = Image.open(os.path.join(A, "marca", "escudo_marexada.png")).convert("RGBA")
        e = e.crop(e.getbbox()).resize((980, 980), Image.LANCZOS)
        e.putalpha(e.split()[3].point(lambda v: int(v * 0.30)))
        halo_e = Image.new("RGBA", (W, H))
        ImageDraw.Draw(halo_e).ellipse([W // 2 - 520, 250, W // 2 + 520, 1290], fill=CELESTE + (70,))
        img.alpha_composite(halo_e.filter(ImageFilter.GaussianBlur(70)))
        img.alpha_composite(e, ((W - 980) // 2, 270))
    except OSError:
        pass
    cabecera(img, "MERCADO", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    # jugador recortado con borde de pegatina
    base_y = 1230
    if ruta:
        c = Image.open(ruta).convert("RGBA")
        c = c.crop(c.getbbox())
        k = 940 / c.height
        c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
        fundido = Image.linear_gradient("L").resize(c.size).point(lambda v: 255 if v < 170 else int(255 * (255 - v) / 85))
        c.putalpha(Image.composite(c.split()[3], Image.new("L", c.size, 0), fundido))
        x0, y0 = (W - c.width) // 2, base_y - c.height
        borde = _borde_pegatina(c)
        glow = Image.new("RGBA", (W, H))
        glow.paste(CELESTE + (255,), (x0, y0), borde.split()[3].filter(ImageFilter.GaussianBlur(26)))
        img.alpha_composite(glow)
        sombra = Image.new("RGBA", (W, H))
        sombra.paste((0, 0, 0, 190), (x0 + 14, y0 + 18), c.split()[3])
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)))
        capa_b = Image.new("RGBA", (W, H))
        capa_b.paste(borde, (x0, y0), borde)
        img.alpha_composite(capa_b)
        img.alpha_composite(c, (x0, y0))
    destellos(img, datos["nombre"])
    # sello «RENOVADO»
    sello = Image.new("RGBA", (300, 300))
    ds = ImageDraw.Draw(sello)
    ds.ellipse([6, 6, 294, 294], fill=ROJO_PENA + (255,), outline=BLANCO, width=8)
    ds.ellipse([26, 26, 274, 274], outline=BLANCO + (190,), width=3)
    f1, f2 = f_big(62), f_big(104)
    ds.text((150 - ds.textlength("RENOVADO", font=f1) / 2, 62), "RENOVADO", font=f1, fill=BLANCO)
    if anio:
        ds.text((150 - ds.textlength(anio, font=f2) / 2, 122), anio, font=f2, fill=BLANCO)
    sello = sello.rotate(-13, resample=Image.BICUBIC, expand=True)
    sm = Image.new("RGBA", (W, H))
    sm.alpha_composite(sello, (W - 430, 800))
    sombra_s = Image.new("RGBA", (W, H))
    sombra_s.paste((0, 0, 0, 150), (0, 0), sm.split()[3])
    img.alpha_composite(sombra_s.filter(ImageFilter.GaussianBlur(12)))
    img.alpha_composite(sm)
    # fundido a azul marino y banda roja
    capa = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(capa)
    for y in range(1020, 1180):
        dc.line([(0, y), (W, y)], fill=NAVY + (int(255 * ((y - 1020) / 160) ** 1.2),))
    dc.rectangle([0, 1180, W, H], fill=NAVY + (255,))
    img.alpha_composite(capa)
    suelo(img)
    banda = Image.new("RGBA", (W + 240, 170))
    db = ImageDraw.Draw(banda)
    db.rectangle([0, 22, W + 240, 148], fill=ROJO_PENA + (255,))
    for xx in range(-200, W + 440, 46):                                              # rayado diagonal fino
        db.line([(xx, 148), (xx + 90, 22)], fill=(255, 255, 255, 22), width=8)
    db.rectangle([0, 148, W + 240, 160], fill=CELESTE + (255,))
    fv = f_big(132)
    db.text(((W + 240 - db.textlength("RENOVA!", font=fv)) / 2, -6), "RENOVA!", font=fv, fill=BLANCO)
    banda = banda.rotate(4, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(banda, ((W - banda.width) // 2, 1080))
    d = ImageDraw.Draw(img)
    club = "CELTA FORTUNA" if datos.get("equipo") == "fortuna" else "CELTA"
    fn = f_big(110)
    nombre = datos["nombre"].upper()
    while ancho(d, nombre, fn) > W - 120 and fn.size > 60:
        fn = f_big(fn.size - 4)
    texto_sombra(img, ((W - ancho(d, nombre, fn)) / 2, 1264), nombre, fn)
    d = ImageDraw.Draw(img)
    centrado(d, 1388, f"RENOVA CO {club}", f_pop(42, "Bold"), fill=CELESTE)
    pildoras(img, 1456, [datos.get("posicion")])
    pie(img)
    return img


# ---------------------------------------------------------------- FAITE SOCIO (v110): aviso cada 15 días, con 5 estilos que van rotando
CTA_TEXTO = "ou mira como facerte socio na nosa web"
ROJO_PENA_FS = (222, 36, 50)


def titulo_pro(img, xy, texto, f, arriba=(255, 255, 255), abajo=CELESTE, sombra=ROJO_PENA_FS, desp=11, contorno=True):
    """Titular grande con relleno en degradado, sombra de color desplazada y contorno blanco fino (aspecto de cartel deportivo)."""
    x, y = xy
    capa_s = Image.new("RGBA", (W, H))
    ImageDraw.Draw(capa_s).text((x + desp, y + desp), texto, font=f, fill=sombra + (245,))
    img.alpha_composite(capa_s)
    mascara = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mascara).text((x, y), texto, font=f, fill=255)
    caja = mascara.getbbox()
    if not caja:
        return
    grad = Image.new("RGB", (W, H))
    dg = ImageDraw.Draw(grad)
    t0, t1 = caja[1], caja[3]
    for yy in range(max(0, t0 - 2), min(H, t1 + 2)):
        k = min(1.0, max(0.0, (yy - t0) / max(1, t1 - t0)))
        dg.line([(0, yy), (W, yy)], fill=tuple(int(a + (b - a) * k) for a, b in zip(arriba, abajo)))
    capa = Image.new("RGBA", (W, H))
    capa.paste(grad, (0, 0), mascara)
    img.alpha_composite(capa)
    if contorno:
        borde = Image.new("RGBA", (W, H))
        ImageDraw.Draw(borde).text((x, y), texto, font=f, fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=(255, 255, 255, 215))
        borde.putalpha(Image.composite(Image.new("L", (W, H), 0), borde.split()[3], mascara))
        img.alpha_composite(borde)


def _avion(d, x, y, t=1.0, fill=NAVY):
    """Avión de papel (icono de mensaje directo) dibujado a mano: no depende de ninguna fuente."""
    pts = [(0, 20), (52, 0), (34, 48), (22, 30)]
    d.polygon([(x + a * t, y + b * t) for a, b in pts], fill=fill)
    d.line([(x + 22 * t, y + 30 * t), (x + 52 * t, y + 0)], fill=(255, 255, 255), width=max(2, int(3 * t)))


def _banda_fs(img, y, texto, color, tcol, tam=200, angulo=-3):
    ban = Image.new("RGBA", (W + 300, int(tam * 1.05)))
    db = ImageDraw.Draw(ban)
    db.rectangle([0, int(tam * 0.1), W + 300, int(tam * 0.98)], fill=color + (255,))
    for xx in range(-200, W + 500, 46):                                              # rayado diagonal fino
        db.line([(xx, int(tam * 0.98)), (xx + 90, int(tam * 0.1))], fill=(255, 255, 255, 22), width=8)
    fv = f_big(tam)
    db.text(((W + 300 - db.textlength(texto, font=fv)) / 2, -int(tam * 0.08)), texto, font=fv, fill=tcol)
    ban = ban.rotate(angulo, resample=Image.BICUBIC, expand=True)
    sombra = Image.new("RGBA", ban.size)
    sombra.paste((0, 0, 0, 150), (0, 10), ban.split()[3])
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)), ((W - ban.width) // 2, y))
    img.alpha_composite(ban, ((W - ban.width) // 2, y))


def _cta_md(img, y):
    """Botón «ESCRÍBENOS POR MD» (celeste, con el avión) y debajo «ou mira como facerte socio na nosa web»."""
    d = ImageDraw.Draw(img)
    f = f_pop(46, "Bold")
    t = "ESCRÍBENOS POR MD"
    w = ancho(d, t, f) + 150
    x0 = (W - w) / 2
    halo = Image.new("RGBA", (W, H))
    ImageDraw.Draw(halo).rounded_rectangle([x0 - 10, y - 6, x0 + w + 10, y + 106], 56, fill=CELESTE + (90,))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(16)))
    sombra = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sombra).rounded_rectangle([x0 + 4, y + 14, x0 + w + 4, y + 114], 50, fill=(0, 0, 0, 150))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y, x0 + w, y + 100], 50, fill=CELESTE, outline=BLANCO, width=4)
    _avion(d, x0 + 38, y + 26, 1.0)
    d.text((x0 + 108, y + 24), t, font=f, fill=NAVY)
    centrado(d, y + 130, CTA_TEXTO, f_pop(34, "Medium"), fill=BLANCO)
    return y + 190


def _marca_agua_pena(img, y, lado=940, alpha=0.18):
    try:
        e = Image.open(os.path.join(A, "marca", "escudo_marexada.png")).convert("RGBA")
        e = e.crop(e.getbbox()).resize((lado, lado), Image.LANCZOS)
        e.putalpha(e.split()[3].point(lambda v: int(v * alpha)))
        img.alpha_composite(e, ((W - lado) // 2, y))
    except OSError:
        pass


def _cunas(img, a=60, b=95):
    luces = Image.new("RGBA", (W, H))
    dl = ImageDraw.Draw(luces)
    dl.polygon([(0, 0), (540, 0), (0, 920)], fill=CELESTE + (a,))
    dl.polygon([(W, 0), (W, 760), (480, 0)], fill=ROJO_PENA_FS + (b,))
    img.alpha_composite(luces.filter(ImageFilter.GaussianBlur(3)))


# ---- 1. GRADA
def _fs_grada(datos):
    img = lienzo("balaidos_liga.jpeg", 1250, 0.5)
    _cunas(img)
    suelo(img)
    _marca_agua_pena(img, 330, 960, 0.20)
    cabecera(img, "A PEÑA", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    f = f_big(380)
    titulo_pro(img, ((W - ancho(d, "FAITE", f)) / 2, 270), "FAITE", f)
    _banda_fs(img, 655, "SOCIO!", ROJO_PENA_FS, BLANCO, tam=260)
    d = ImageDraw.Draw(img)
    ft = f_pop(36, "Bold")
    t = "DESDE 2006  ·  AFOUTEZA E CORAZÓN"
    texto_sombra(img, ((W - ancho(d, t, ft)) / 2, 990), t, ft, fill=CELESTE, sombra=230, desenfoque=7)
    destellos(img, "grada" + datos.get("hoy", ""), zona=(40, 220, 1040, 1000), n=14)
    _cta_md(img, 1210)
    pie(img)
    return img


# ---- 2. CARNÉ (réplica del carné real de la peña, con nombre de ejemplo y el QR de la web)
def _tempada(hoy=None):
    hoy = hoy or datetime.date.today()
    a = hoy.year if hoy.month >= 7 else hoy.year - 1
    return f"{a % 100:02d}/{(a + 1) % 100:02d}"


def _carne(hoy=None, nombre="MAREXADA", apellidos="CELESTE", num="00"):
    """Carné de socio a 960x606, como el real: cabecera celeste con el escudo, cuerpo azul sobre la grada, nombre, nº de socio, tempada y QR."""
    k = 960 / 665.0
    cw, ch = 960, int(420 * k)
    S = lambda v: int(v * k)
    c = Image.new("RGBA", (cw, ch))
    # cuerpo: la grada (tifo) teñida de azul
    try:
        f = Image.open(os.path.join(A, "fondos", "balaidos_liga.jpeg")).convert("RGB")
        kk = max(cw / f.width, ch / f.height)
        f = f.resize((int(f.width * kk) + 1, int(f.height * kk) + 1), Image.LANCZOS)
        f = f.crop(((f.width - cw) // 2, int((f.height - ch) * 0.55), (f.width - cw) // 2 + cw, int((f.height - ch) * 0.55) + ch))
    except OSError:
        f = Image.new("RGB", (cw, ch), (20, 50, 100))
    f = Image.blend(f, Image.new("RGB", f.size, (14, 44, 104)), 0.62)
    c.paste(f, (0, 0))
    dc = ImageDraw.Draw(c)
    # cabecera celeste (degradado) + filetes blanco y rojo
    for y in range(S(112)):
        t = y / S(112)
        dc.line([(0, y), (cw, y)], fill=(int(212 - 70 * t), int(232 - 50 * t), int(250 - 14 * t), 255))
    dc.rectangle([0, S(111), cw, S(115)], fill=(255, 255, 255, 255))
    dc.rectangle([0, S(115), cw, S(122)], fill=ROJO_PENA_FS + (255,))
    # escudo
    try:
        e = Image.open(os.path.join(A, "marca", "escudo_marexada.png")).convert("RGBA")
        e = e.crop(e.getbbox())
        e.thumbnail((S(94), S(94)), Image.LANCZOS)
        c.alpha_composite(e, (S(14) + (S(94) - e.width) // 2, S(9) + (S(94) - e.height) // 2))
    except OSError:
        pass
    dc = ImageDraw.Draw(c)
    fh = f_pop(S(35), "Bold")
    dc.text((S(128), S(21)), "MAREXADA", font=fh, fill=(24, 56, 112))
    dc.text((S(128) + dc.textlength("MAREXADA ", font=fh), S(21)), "CELESTE", font=fh, fill=(70, 130, 205))
    dc.text((S(128), S(72)), "PEÑA CELTISTA · DENDE 2006", font=f_pop(S(12), "Bold"), fill=(24, 56, 112))
    # nombre y apellidos
    dc.text((S(30), S(134)), nombre, font=f_pop(S(46), "Bold"), fill=(255, 255, 255))
    ap = apellidos
    fa = f_pop(S(34), "Bold")
    while dc.textlength(ap, font=fa) > S(430) and fa.size > 18:
        fa = f_pop(fa.size - 2, "Bold")
    dc.text((S(30), S(190)), ap, font=fa, fill=(138, 198, 240))
    # cajas: nº de socio y tempada
    for x0, grande, pequeno in ((28, num, "Nº DE SOCIO"), (198, _tempada(hoy), "TEMPADA")):
        dc.rounded_rectangle([S(x0), S(252), S(x0 + 154), S(338)], S(22), fill=(255, 255, 255, 255))
        fg = f_pop(S(42), "Bold")
        dc.text((S(x0 + 77) - dc.textlength(grande, font=fg) / 2, S(262)), grande, font=fg, fill=(20, 44, 100))
        fp = f_pop(S(11), "Bold")
        dc.text((S(x0 + 77) - dc.textlength(pequeno, font=fp) / 2, S(311)), pequeno, font=fp, fill=(60, 120, 200))
    # QR de la web
    dc.rounded_rectangle([S(482), S(248), S(634), S(398)], S(26), fill=(255, 255, 255, 255))
    try:
        q = Image.open(os.path.join(A, "marca", "qr_web.png")).convert("RGB")
        lado = S(112)
        q = q.resize((lado, lado), Image.NEAREST)
        c.paste(q, (S(482) + (S(152) - lado) // 2, S(248) + (S(150) - lado) // 2))
    except OSError:
        pass
    # lema
    dc.rectangle([S(28), S(369), S(56), S(373)], fill=ROJO_PENA_FS + (255,))
    ff = f_pop(S(15), "Bold")
    x = S(68)
    for ch_ in "AFOUTEZA E CORAZÓN":                                                  # texto con letras separadas, como en el carné
        dc.text((x, S(360)), ch_, font=ff, fill=(255, 255, 255))
        x += dc.textlength(ch_, font=ff) + S(2.4)
    # esquinas redondeadas
    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, cw - 1, ch - 1], S(26), fill=255)
    out = Image.new("RGBA", (cw, ch))
    out.paste(c, (0, 0), m)
    ImageDraw.Draw(out).rounded_rectangle([0, 0, cw - 1, ch - 1], S(26), outline=(255, 255, 255, 235), width=4)
    brillo = Image.new("RGBA", (cw, ch))                                              # brillo diagonal
    ImageDraw.Draw(brillo).polygon([(300, 0), (470, 0), (230, ch), (60, ch)], fill=(255, 255, 255, 30))
    brillo.putalpha(Image.composite(brillo.split()[3], Image.new("L", (cw, ch), 0), m))
    out.alpha_composite(brillo)
    return out


def _fs_carne(datos):
    img = lienzo("fondo_alineacion_balaidos.jpg", 900, 0.5, desenfoque=16)
    _cunas(img, 70, 100)
    suelo(img)
    cabecera(img, "A PEÑA", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    f = f_big(200)
    titulo_pro(img, ((W - ancho(d, "O TEU CARNÉ", f)) / 2, 270), "O TEU CARNÉ", f, desp=9)
    d = ImageDraw.Draw(img)
    centrado(d, 478, "ESTÁ ESPERÁNDOTE", f_pop(46, "Bold"), fill=CELESTE)
    c = _carne().rotate(5, resample=Image.BICUBIC, expand=True)
    c = c.resize((int(c.width * 0.94), int(c.height * 0.94)), Image.LANCZOS)
    y0 = 560
    halo = Image.new("RGBA", (W, H))
    ImageDraw.Draw(halo).rounded_rectangle([(W - c.width) // 2, y0 + 30, (W + c.width) // 2, y0 + c.height - 30], 60, fill=CELESTE + (120,))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(50)))
    sombra = Image.new("RGBA", (W, H))
    sombra.paste((0, 0, 0, 200), ((W - c.width) // 2 + 14, y0 + 26), c.split()[3])
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)))
    img.alpha_composite(c, ((W - c.width) // 2, y0))
    destellos(img, "carne" + datos.get("hoy", ""), zona=(30, 520, 1050, y0 + c.height + 60), n=14)
    _cta_md(img, 1270)
    pie(img)
    return img


# ---- 3. SITIO LIBRE (nuevo): una grada de aficionados con UN asiento vacío iluminado: «FALTAS TI!»
def _aficionado(capa, cx, cy, camisa, piel, bufanda=None, escala=1.0):
    d = ImageDraw.Draw(capa)
    s = escala
    d.rounded_rectangle([cx - 62 * s, cy + 36 * s, cx + 62 * s, cy + 150 * s], int(40 * s), fill=camisa)           # hombros
    d.rectangle([cx - 13 * s, cy + 18 * s, cx + 13 * s, cy + 46 * s], fill=piel)                                    # cuello
    d.ellipse([cx - 31 * s, cy - 36 * s, cx + 31 * s, cy + 30 * s], fill=piel)                                      # cabeza
    d.pieslice([cx - 33 * s, cy - 40 * s, cx + 33 * s, cy + 14 * s], 180, 360, fill=(40, 30, 28))                   # pelo
    if bufanda:
        d.rounded_rectangle([cx - 44 * s, cy + 40 * s, cx + 44 * s, cy + 62 * s], int(10 * s), fill=bufanda)
        d.rectangle([cx + 14 * s, cy + 58 * s, cx + 34 * s, cy + 118 * s], fill=bufanda)


def _asiento(capa, cx, cy, colores, brillo=False):
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle([cx - 66, cy - 24, cx + 66, cy + 128], 30, fill=colores[0])                                   # respaldo
    d.rounded_rectangle([cx - 66, cy + 112, cx + 66, cy + 150], 18, fill=colores[1])                                  # asiento
    if brillo:
        d.rounded_rectangle([cx - 52, cy - 12, cx + 52, cy + 108], 24, outline=(255, 255, 255, 255), width=5)


def _fs_sitio(datos):
    import random
    rnd = random.Random(sum(map(ord, "sitio" + datos.get("hoy", ""))))
    img = lienzo("balaidos_liga.jpeg", 1250, 0.5, desenfoque=10)
    img.alpha_composite(Image.new("RGBA", (W, H), NAVY + (150,)))
    _cunas(img, 45, 70)
    suelo(img)
    cabecera(img, "A PEÑA", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    centrado(d, 250, "O TEU SITIO NA GRADA", f_pop(42, "Bold"), fill=CELESTE)
    f = f_big(330)
    while ancho(d, "FALTAS TI!", f) > W - 110 and f.size > 150:
        f = f_big(f.size - 10)
    titulo_pro(img, ((W - ancho(d, "FALTAS TI!", f)) / 2, 290), "FALTAS TI!", f, desp=12)
    # grada: tres filas de aficionados; el asiento central de la fila del medio está vacío
    filas = (665, 860, 1055)
    columnas = [120 + 140 * i for i in range(7)]
    camisas = ((120, 184, 238), (255, 255, 255), (222, 36, 50), (70, 130, 205), (138, 198, 240))
    pieles = ((236, 196, 164), (208, 160, 124), (170, 120, 90), (240, 206, 178))
    atras = Image.new("RGBA", (W, H))
    for fy in filas:
        for fx in columnas:
            _asiento(atras, fx, fy, ((26, 66, 128, 255), (20, 52, 104, 255)))
    img.alpha_composite(atras)
    gente = Image.new("RGBA", (W, H))
    for fy in filas:
        for fx in columnas:
            if fy == filas[1] and fx == columnas[3]:
                continue
            _aficionado(gente, fx + rnd.randint(-6, 6), fy + rnd.randint(-4, 4), rnd.choice(camisas) + (255,), rnd.choice(pieles) + (255,),
                        bufanda=rnd.choice((None, (138, 198, 240, 255), (222, 36, 50, 255), (255, 255, 255, 255))), escala=0.98)
    gente = Image.alpha_composite(gente, Image.new("RGBA", (W, H), NAVY + (0,)))
    velo = Image.new("RGBA", (W, H), NAVY + (95,))                                   # los aficionados quedan un paso atrás
    gente.alpha_composite(Image.composite(velo, Image.new("RGBA", (W, H)), gente.split()[3]))
    img.alpha_composite(gente)
    # foco de luz sobre el asiento vacío
    cx, cy = columnas[3], filas[1]
    foco = Image.new("RGBA", (W, H))
    ImageDraw.Draw(foco).polygon([(cx - 70, 560), (cx + 70, 560), (cx + 250, cy + 190), (cx - 250, cy + 190)], fill=(255, 255, 255, 60))
    img.alpha_composite(foco.filter(ImageFilter.GaussianBlur(14)))
    halo = Image.new("RGBA", (W, H))
    ImageDraw.Draw(halo).ellipse([cx - 190, cy - 130, cx + 190, cy + 230], fill=CELESTE + (150,))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
    libre = Image.new("RGBA", (W, H))
    _asiento(libre, cx, cy, ((255, 255, 255, 255), (214, 236, 252, 255)), brillo=True)
    img.alpha_composite(libre)
    d = ImageDraw.Draw(img)
    # etiqueta colgada «RESERVADO PARA TI»
    etq = Image.new("RGBA", (360, 120))
    de = ImageDraw.Draw(etq)
    de.rounded_rectangle([0, 0, 359, 119], 26, fill=ROJO_PENA_FS + (255,), outline=BLANCO, width=5)
    fr = f_big(66)
    de.text((180 - de.textlength("RESERVADO", font=fr) / 2, 4), "RESERVADO", font=fr, fill=BLANCO)
    de.text((180 - de.textlength("PARA TI", font=f_pop(34, "Bold")) / 2, 72), "PARA TI", font=f_pop(34, "Bold"), fill=BLANCO)
    etq = etq.rotate(-8, resample=Image.BICUBIC, expand=True)
    sb = Image.new("RGBA", (W, H))
    ex, ey = cx + 120 - etq.width // 2, cy + 40                                       # la etiqueta cuelga junto al asiento: el asiento se ve entero
    sb.paste((0, 0, 0, 170), (ex + 8, ey + 14), etq.split()[3])
    img.alpha_composite(sb.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(etq, (ex, ey))
    destellos(img, "sitio" + datos.get("hoy", ""), zona=(cx - 300, cy - 200, cx + 300, cy + 180), n=10)
    d = ImageDraw.Draw(img)
    centrado(d, 1238, "Vén á Marexada Celeste: faite socio", f_pop(38, "Bold"), fill=BLANCO)
    _cta_md(img, 1296)
    pie(img)
    return img


# ---- 4. PREGUNTA
def _signo(alto, alpha):
    c = Image.new("RGBA", (W, H))
    f = f_big(alto)
    d = ImageDraw.Draw(c)
    d.text(((W - d.textlength("?", font=f)) / 2 + 220, 80), "?", font=f, fill=(255, 255, 255, alpha // 3))
    return c


def _fs_pregunta(datos):
    img = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(8 + 6 * t), int(22 + 22 * t), int(46 + 40 * t), 255))
    luces = Image.new("RGBA", (W, H))
    dl = ImageDraw.Draw(luces)
    dl.polygon([(0, 0), (W, 0), (W, 520), (0, 1000)], fill=CELESTE + (160,))
    dl.polygon([(0, 1000), (W, 520), (W, 760), (0, 1240)], fill=ROJO_PENA_FS + (215,))
    img.alpha_composite(luces)
    try:                                                                              # la grada se cuela entre las bandas
        g = Image.open(os.path.join(A, "fondos", "fondo_gol.jpg")).convert("RGB")
        kk = max(W / g.width, 700 / g.height)
        g = g.resize((int(g.width * kk) + 1, int(g.height * kk) + 1), Image.LANCZOS).crop((0, 0, W, 700))
        capa_g = Image.new("RGBA", (W, H))
        capa_g.paste(g, (0, 1240), Image.linear_gradient("L").resize((W, 700)).point(lambda v: int(70 * (1 - v / 255))))
        img.alpha_composite(capa_g)
    except OSError:
        pass
    img.alpha_composite(_signo(1500, 180))
    suelo(img)
    cabecera(img, "A PEÑA", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    f = f_big(215)
    titulo_pro(img, ((W - ancho(d, "AÍNDA NON", f)) / 2, 285), "AÍNDA NON", f, arriba=(30, 60, 120), abajo=(8, 24, 56), sombra=(255, 255, 255), desp=8, contorno=False)
    titulo_pro(img, ((W - ancho(d, "ES DA PEÑA?", f)) / 2, 480), "ES DA PEÑA?", f, desp=10)
    d = ImageDraw.Draw(img)
    centrado(d, 790, "ÚNETE Á MAREXADA CELESTE", f_pop(42, "Bold"), fill=BLANCO)
    destellos(img, "preg" + datos.get("hoy", ""), zona=(40, 900, 1040, 1250), n=12)
    _cta_md(img, 1230)
    pie(img)
    return img


# ---- 5. CHAT (pantalla de mensajes directos)
def _burbuja(img, x, y, texto, f, ancho_max, propia):
    d = ImageDraw.Draw(img)
    palabras, lineas, actual = texto.split(), [], ""
    for p_ in palabras:
        prueba = (actual + " " + p_).strip()
        if ancho(d, prueba, f) > ancho_max and actual:
            lineas.append(actual)
            actual = p_
        else:
            actual = prueba
    lineas.append(actual)
    wmax = max(ancho(d, l, f) for l in lineas) + 70
    alto = 40 + len(lineas) * (f.size + 14)
    x0 = x - wmax if propia else x
    capa = Image.new("RGBA", (W, H))
    ImageDraw.Draw(capa).rounded_rectangle([x0, y, x0 + wmax, y + alto], 44, fill=((46, 134, 230, 255) if propia else (240, 246, 255, 255)))
    sombra = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sombra).rounded_rectangle([x0 + 3, y + 12, x0 + wmax + 3, y + alto + 12], 44, fill=(0, 0, 0, 130))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lineas):
        d.text((x0 + 35, y + 22 + i * (f.size + 14)), l, font=f, fill=(BLANCO if propia else NAVY))
    return y + alto


def _fs_chat(datos):
    img = lienzo("balaidos_liga.jpeg", 1300, 0.5, desenfoque=16)
    img.alpha_composite(Image.new("RGBA", (W, H), NAVY + (110,)))
    _cunas(img, 40, 60)
    suelo(img)
    cabecera(img, "A PEÑA", escudo_del_dia(datos))
    d = ImageDraw.Draw(img)
    f = f_big(175)
    titulo_pro(img, ((W - ancho(d, "É TAN FÁCIL", f)) / 2, 270), "É TAN FÁCIL", f, desp=8)
    titulo_pro(img, ((W - ancho(d, "COMO ISTO", f)) / 2, 430), "COMO ISTO", f, arriba=(214, 236, 252), abajo=CELESTE, sombra=(20, 60, 130), desp=8)
    # cabecera del chat: avatar, nombre y estado
    cristal(img, (60, 640, W - 60, 770), 36, relleno=(10, 30, 64, 235), borde=(150, 205, 250, 150))
    try:
        e = Image.open(os.path.join(A, "marca", "escudo_marexada.png")).convert("RGBA")
        e = e.crop(e.getbbox())
        e.thumbnail((96, 96), Image.LANCZOS)
        img.alpha_composite(e, (92, 657))
    except OSError:
        pass
    d = ImageDraw.Draw(img)
    d.text((214, 665), "marexadaceleste", font=f_pop(40, "Bold"), fill=BLANCO)
    d.ellipse([216, 723, 236, 743], fill=(60, 210, 120))
    d.text((248, 716), "Peña celtista · Activa agora", font=f_pop(27, "Medium"), fill=SUAVE)
    f2 = f_pop(40, "Medium")
    y = _burbuja(img, W - 70, 820, "Ola! Quero facerme socio da peña", f2, 700, True)
    try:
        e2 = Image.open(os.path.join(A, "marca", "escudo_marexada.png")).convert("RGBA")
        e2 = e2.crop(e2.getbbox())
        e2.thumbnail((92, 92), Image.LANCZOS)
        img.alpha_composite(e2, (60, int(y + 44)))
    except OSError:
        pass
    y2 = _burbuja(img, 175, y + 34, "Benvido á Marexada Celeste! Dinos o teu nome e xa che contamos todo", f2, 640, False)
    y3 = _burbuja(img, W - 70, y2 + 34, "Perfecto, grazas!", f2, 600, True)
    d = ImageDraw.Draw(img)
    _cta_md(img, max(y3 + 60, 1250))
    pie(img)
    return img


FS_ESTILOS = (_fs_grada, _fs_carne, _fs_sitio, _fs_pregunta, _fs_chat)


def faite_socio(datos):
    """Aviso «Faite socio» (cada 15 días). El estilo rota: datos['estilo'] = nº de aviso (0, 1, 2…), así no sale dos veces la misma imagen seguida."""
    return FS_ESTILOS[int(datos.get("estilo") or 0) % len(FS_ESTILOS)](datos)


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


RENDER = {"resultado": resultado, "convocatoria": convocatoria, "partemedico": partemedico, "alta": alta, "fichaje": fichaje, "faitesocio": faite_socio}


def generar(ruta_json, salida):
    datos = json.load(open(ruta_json, encoding="utf-8"))
    img = RENDER[datos["tipo"]](datos).convert("RGB")
    img.save(salida, quality=90, optimize=True, subsampling=0)
    return salida


if __name__ == "__main__":
    print(generar(sys.argv[1], sys.argv[2]))
