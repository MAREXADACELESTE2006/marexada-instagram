"""v111 · «huella» de una imagen: sirve para saber si dos historias son LA MISMA aunque tengan otro nombre o claves distintas.

Se mira solo la parte de arriba de la imagen (el 70 %), reducida a 64x64 en grises, para no depender del pie (el escudo azul/rojo
se alterna de una historia a otra) ni de pequeñas diferencias al guardar el JPEG. Dos imágenes con el mismo texto y diseño dan la misma
huella; si cambia el texto (otro goleador, otro minuto, otra alineación), cambia la huella.
"""
import hashlib

from PIL import Image


def huella_imagen(ruta):
    im = Image.open(ruta).convert("L")
    im = im.crop((0, 0, im.width, int(im.height * 0.70))).resize((64, 64), Image.BILINEAR)
    return hashlib.sha1(bytes(v >> 4 for v in im.getdata())).hexdigest()
