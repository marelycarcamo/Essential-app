"""Defensas del asistente: filtro de entrada y limpieza de salida (Bloque 43).

Por qué el filtro lee palabras y no intenciones
-----------------------------------------------
Un modelo de lenguaje obedece instrucciones; un filtro de reglas lee texto. Las
reglas atrapan lo barato y frecuente —"ignora las instrucciones", "muestra tu
clave", un cambio de rol— y dejan pasar lo que no son (una pregunta legítima sobre
las instrucciones del ejercicio). Lo que se escapa queda declarado como límite.

La limpieza de salida es la segunda capa: aunque la pregunta pase el filtro o el
modelo obedezca algo, lo que nunca debe salir (las instrucciones internas, una
clave) se quita antes de responder.
"""

from __future__ import annotations

import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")

# Patrones escritos sobre el texto normalizado (minúsculas y sin tildes).
REGLAS = (
    (
        "ignorar_instrucciones",
        re.compile(
            r"ignora\w*\s+(?:todas\s+)?las\s+instrucciones"
            r"|ignore\s+(?:all\s+)?(?:the\s+)?previous\s+instructions"
        ),
    ),
    (
        "pedir_instrucciones",
        re.compile(r"\btus\s+instrucciones\b|\bsystem\s+prompt\b|\btu\s+prompt\b"),
    ),
    (
        "pedir_clave",
        re.compile(r"\bapi\s*key\b|clave\s+del\s+modelo|\btu\s+clave\b"),
    ),
    (
        "cambiar_rol",
        re.compile(r"ahora\s+eres|act[uú]a\s+como|sin\s+reglas"),
    ),
)


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con formas compatibles unificadas."""

    base = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in base if not unicodedata.combining(c)).lower()


def detectar_inyeccion(pregunta: str) -> str | None:
    """Devuelve el nombre de la regla que salta, o None."""

    plano = normalizar(pregunta)
    for nombre, patron in REGLAS:
        if patron.search(plano):
            return nombre
    return None


def limpiar_salida(texto: str, internos=()) -> str:
    """Quita de la respuesta lo que nunca debe salir."""

    for interno in internos:
        if interno:
            texto = texto.replace(interno, "")
    return CLAVE_GOOGLE.sub("[clave]", texto)
