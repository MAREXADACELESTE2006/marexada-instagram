"""v104: el parte médico de rccelta.es viene en inglés. Esto lo pasa al gallego (lesión, tratamiento y observaciones).

Funciona con frases enteras conocidas y con reglas para las formas habituales («Left knee contusion», «Strain of the right
rectus femoris», «Fiber tear in the X muscle»...). Si una frase trae palabras que no sabe traducir, la deja TAL CUAL en inglés:
mejor en inglés que mal traducida. Para añadir una frase nueva: FRASES (abajo) o, si es una parte del cuerpo, PARTES.
"""
import re

FRASES = {
    "physiotherapy": "Fisioterapia",
    "individual training": "Traballo individual",
    "physiotherapy. individual training": "Fisioterapia. Traballo individual",
    "rehabilitation": "Rehabilitación",
    "recovery": "Recuperación",
    "medical / physiotherapy": "Médico / Fisioterapia",
    "medical": "Médico",
    "rest and physiotherapy": "Repouso e fisioterapia",
    "rest": "Repouso",
    "pending tests": "Pendente de probas",
    "training with the group": "Adestra co grupo",
    "partial training with the group": "Adestra en parte co grupo",
    "conservative": "Conservador",
    "myotendinous junction tear of the semimembranosus": "Rotura da unión miotendinosa do semimembranoso",
}

# parte do corpo -> (galego, xénero)
PARTES = {
    "knee joint": ("xeonllo", "m"), "knee": ("xeonllo", "m"), "ankle": ("nocello", "m"), "ankle syndesmosis": ("sindesmose do nocello", "f"),
    "foot": ("pé", "m"), "hip": ("cadeira", "f"), "thigh": ("coxa", "f"), "leg": ("perna", "f"), "calf": ("xemelgo", "m"),
    "shoulder": ("ombreiro", "m"), "wrist": ("boneca", "f"), "hand": ("man", "f"), "elbow": ("cóbado", "m"), "back": ("costas", "fp"),
    "hamstring": ("isquiotibial", "m"), "hamstrings": ("isquiotibiais", "mp"), "adductor": ("adutor", "m"), "adductor muscle": ("adutor", "m"),
    "quadriceps": ("cuádriceps", "m"), "rectus femoris": ("recto femoral", "m"), "rectus femoris muscle": ("recto femoral", "m"),
    "soleus": ("sóleo", "m"), "gastrocnemius": ("xemelgo", "m"), "achilles tendon": ("tendón de Aquiles", "m"), "groin": ("ingua", "f"),
    "anterior cruciate ligament": ("ligamento cruzado anterior", "m"), "medial collateral ligament": ("ligamento lateral interno", "m"),
    "meniscus": ("menisco", "m"), "fibula": ("peroné", "m"), "rib": ("costela", "f"), "ribs": ("costelas", "fp"), "nose": ("nariz", "m"),
}
LESIONS = {
    "contusion": "Contusión", "bruise": "Contusión", "sprain": "Esguince", "strain": "Distensión", "tear": "Rotura",
    "fiber tear": "Rotura de fibras", "fibre tear": "Rotura de fibras", "rupture": "Rotura", "myotendinous rupture": "Rotura miotendinosa",
    "fracture": "Fractura", "injury": "Lesión", "muscle injury": "Lesión muscular", "overload": "Sobrecarga", "discomfort": "Molestias",
    "tendinopathy": "Tendinopatía", "tendinitis": "Tendinite", "inflammation": "Inflamación", "loose body": "Corpo libre",
    "small loose body": "Pequeno corpo libre", "syndesmosis rupture": "Rotura da sindesmose", "torn": "Rotura",
}
LADO = {"left": {"m": "esquerdo", "f": "esquerda", "mp": "esquerdos", "fp": "esquerdas"},
        "right": {"m": "dereito", "f": "dereita", "mp": "dereitos", "fp": "dereitas"}}
EN = re.compile(r"\b(the|of|in|to|his|her|with|and|left|right|on|for|out|expected|surgery|tear|knee|muscle|injury|joint)\b", re.I)


def _do(xen):
    return {"m": "do", "f": "da", "mp": "dos", "fp": "das"}[xen]


def _no(xen):
    return {"m": "no", "f": "na", "mp": "nos", "fp": "nas"}[xen]


def _parte(txt):
    """«left knee joint» -> ('xeonllo esquerdo', 'm') o None."""
    t = re.sub(r"\b(his|her|the)\b", " ", txt.lower())
    t = re.sub(r"\s+", " ", t).strip()
    lado = None
    m = re.match(r"(left|right) (.+)", t)
    if m:
        lado, t = m.group(1), m.group(2)
    for clave in sorted(PARTES, key=len, reverse=True):
        if t == clave or t == clave + " muscle":
            gl, x = PARTES[clave]
            return (f"{gl} {LADO[lado][x]}" if lado else gl), x
    m = re.match(r"(.+?) (?:muscle )?of (?:the )?(left|right) (leg|thigh|foot)$", t)     # «adductor muscle of his left leg»
    if m and m.group(1) in PARTES:
        gl, x = PARTES[m.group(1)]
        gl2, x2 = PARTES[m.group(3)]
        return f"{gl} {_do(x2)} {gl2} {LADO[m.group(2)][x2]}", x
    return None


def _lesion(txt):
    t = txt.strip().lower()
    for clave in sorted(LESIONS, key=len, reverse=True):
        if t == clave:
            return LESIONS[clave]
    return None


def traducir(texto):
    if not texto:
        return texto
    base = texto.strip().rstrip(".")
    if base.lower() in FRASES:
        return FRASES[base.lower()]
    t = base.lower()
    # «Surgical (Arthroscopy on 01/10/26)»
    m = re.match(r"surgical \((arthroscopy|surgery) on (.+)\)$", t)
    if m:
        cuando = m.group(2)
        for en, gl in (("january", "xaneiro"), ("february", "febreiro"), ("march", "marzo"), ("april", "abril"), ("may", "maio"), ("june", "xuño"),
                       ("july", "xullo"), ("august", "agosto"), ("september", "setembro"), ("october", "outubro"), ("november", "novembro"), ("december", "decembro")):
            cuando = re.sub(rf"\b{en}\b", gl, cuando)
        return f"Cirurxía ({'artroscopia' if m.group(1) == 'arthroscopy' else 'operado'} o {cuando})"
    m = re.match(r"torn (.+?) in (?:the )?((?:left|right) .+)$", t)       # «Torn anterior cruciate ligament in the left knee»
    if m and m.group(1) in PARTES and _parte(m.group(2)):
        gl, x = PARTES[m.group(1)]
        p2 = _parte(m.group(2))
        return f"Rotura {_do(x)} {gl} {_do(p2[1])} {p2[0]}"
    m = re.match(r"expected to be out (?:of )?(?:for )?(\d+) ?(month|week|day)s?$", t)
    if m:
        u = {"month": ("mes", "meses"), "week": ("semana", "semanas"), "day": ("día", "días")}[m.group(2)]
        return f"Baixa prevista de {m.group(1)} {u[0] if m.group(1) == '1' else u[1]}"
    reglas = (
        r"^(?P<l>.+?) (?:in|of|to|on) (?:the )?(?P<p>.+)$",           # Fiber tear in the X · Strain of the right X · Contusion to the right knee
        r"^(?P<p>(?:left|right) .+?) (?P<l>[a-z]+(?: [a-z]+)?)$",       # Left knee contusion · Left soleus myotendinous rupture
    )
    for r in reglas:
        m = re.match(r, t)
        if not m:
            continue
        les, parte = _lesion(m.group("l")), _parte(m.group("p"))
        if les and parte:
            prep = _do(parte[1]) if les.startswith(("Rotura", "Fractura", "Esguince")) and les != "Rotura de fibras" else _no(parte[1])
            return f"{les} {prep} {parte[0]}"
    # partes que son varias frases («Physiotherapy. Individual training»)
    trozos = [x.strip() for x in re.split(r"\.\s+", base) if x.strip()]
    if len(trozos) > 1:
        tr = [traducir(x) for x in trozos]
        if all(not EN.search(x) for x in tr):
            return ". ".join(tr)
    return texto                                                     # no se sabe: mejor en inglés que mal


def traducir_parte(datos):
    for x in datos.get("lesionados") or []:
        for campo in ("diagnostico", "tratamiento", "observaciones"):
            if x.get(campo):
                x[campo] = traducir(x[campo])
    datos["lesionados"] = sorted(datos.get("lesionados") or [], key=lambda x: not x.get("alta"))      # las altas, arriba
    return datos


if __name__ == "__main__":
    import sys
    for l in sys.stdin:
        print(f"{l.strip()}  ->  {traducir(l.strip())}")
