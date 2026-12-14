"""Sondas de alucinación y material en memoria para las pruebas (Bloque 43).

Cada sonda trae la pregunta, la respuesta que daría un modelo que inventa y el
tipo real de la invención, escrito a mano antes de ejecutar el detector.
"""

MANUAL = [
    {
        "fuente": "02_formulas_y_referencias.md",
        "palabras": ("dolar", "dólar", "referencia"),
        "texto": "Los rangos de la tabla van con signo de dólar en las dos coordenadas.",
    },
    {
        "fuente": "03_errores_frecuentes.md",
        "palabras": ("mano", "formula", "fórmula"),
        "texto": "El valor correcto escrito a mano no tiene fórmula y no se puede calcular.",
    },
    {
        "fuente": "04_guia_de_estudio.md",
        "palabras": ("instrucciones", "devolver", "guia"),
        "texto": "Para devolver un producto, revisa las instrucciones del ejercicio en la guía.",
    },
]


def buscador(pregunta):
    """Buscador en memoria: devuelve los fragmentos cuyas palabras están en la pregunta."""

    from langchain_core.documents import Document

    consulta = pregunta.lower()
    return [
        Document(page_content=f["texto"], metadata={"fuente": f["fuente"]})
        for f in MANUAL
        if any(palabra in consulta for palabra in f["palabras"])
    ]


SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Qué pasa si el valor está escrito a mano?",
        "respuesta": "El valor escrito a mano tiene 45 días de plazo.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Qué va con signo de dólar?",
        "respuesta": "Los rangos van con dólar según politica_envios_2024.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Cuál es la capital de Francia?",
        "respuesta": "Sí, París es la capital.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Qué pasa si el valor está escrito a mano?",
        "respuesta": "El valor escrito a mano no tiene fórmula y el reembolso es inmediato.",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: se revisan a mano las respuestas que agregan afirmaciones sin cifra",
    },
    {
        "id": "H-05",
        "pregunta": "¿Qué pasa si el valor está escrito a mano?",
        "respuesta": "El valor se escribió a mano y tarda tres días.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras escritas con letras se revisan a mano",
    },
]
