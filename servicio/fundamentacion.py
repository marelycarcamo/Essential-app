"""Comprueba que una respuesta se apoya en los fragmentos recuperados (Bloque 43).

Reglas mecánicas: ven cifras en dígitos, nombres de documento y respuestas sin
ningún fragmento. No ven una afirmación agregada sin cifras ni una cifra escrita
con letras; eso queda como límite declarado.
"""

from __future__ import annotations

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
# Un número entre corchetes es una cita ([1]), no un dato: se quita antes de
# buscar cifras, igual que el nombre del documento, para no contarlo dos veces.
CITAS = re.compile(r"\[\d+\]")


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacía si cuadra."""

    problemas = []

    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))

    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    sin_nombres = CITAS.sub("", DOCUMENTOS.sub("", respuesta))
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    fuentes = {f["fuente"] for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))

    return problemas
