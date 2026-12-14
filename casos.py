"""Tabla de casos del servicio: lo que debe responder bien y lo que debe rechazar.

Cómo se lee
-----------
Cada caso es una petición con una expectativa. Las claves son fijas:

- ``id``            V-xx para válidos, I-xx para inválidos.
- ``descripcion``   qué se prueba, en una línea. Si corresponde a un criterio de la
                    ficha, se cita (por ejemplo, "CA-04: ...").
- ``metodo``, ``ruta``  la petición.
- ``estado``        el código HTTP que se espera.
- ``contiene``      un fragmento **estable** de la respuesta: la señal del
                    comportamiento, no una frase entera.
- ``json`` o ``contenido``  el cuerpo, si lo lleva. ``contenido`` es texto crudo,
                    para probar un cuerpo que no es JSON válido.
- ``archivos``      para las rutas que reciben un archivo (multipart). Se agregó
                    porque este servicio tiene un endpoint de subida que el
                    ejemplo del curso no tiene.

La tabla debe cubrir al menos tres válidos y cinco inválidos, con los estados 404,
405 y 422 entre los inválidos. `registrar_pruebas.py` lo comprueba antes de
escribir el registro.
"""

from pathlib import Path

FIJO = Path("tests/fixtures/entrega_pegada_a_mano.xlsx")


def _archivo(nombre: str = "entrega_pegada_a_mano.xlsx", contenido: bytes | None = None):
    """Arma el campo de archivo para una petición multipart."""

    if contenido is None:
        contenido = FIJO.read_bytes()
    return {
        "archivo": (
            nombre,
            contenido,
            "application/octet-stream",
        )
    }


CASOS = [
    # -- válidos --------------------------------------------------------------
    {
        "id": "V-01",
        "descripcion": "CA-01: consulta que el material responde",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿qué va con signo de dólar?"},
        "estado": 200,
        "contiene": '"respuesta"',
    },
    {
        "id": "V-02",
        "descripcion": "comprobación de salud del servicio",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"ok"',
    },
    {
        "id": "V-03",
        "descripcion": "documento del material del curso",
        "metodo": "GET",
        "ruta": "/material/01_rubrica_ejercicio.md",
        "estado": 200,
        "contiene": '"caracteres"',
    },
    {
        "id": "V-04",
        "descripcion": "CA-04: veredicto de una entrega con el valor copiado a mano",
        "metodo": "POST",
        "ruta": "/evaluar",
        "archivos": _archivo(),
        "estado": 200,
        "contiene": "valor_pegado_a_mano",
    },
    # -- inválidos ------------------------------------------------------------
    {
        "id": "I-01",
        "descripcion": "falta el campo obligatorio pregunta",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {},
        "estado": 422,
        "contiene": "formato_invalido",
    },
    {
        "id": "I-02",
        "descripcion": "pregunta vacía",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": "formato_invalido",
    },
    {
        "id": "I-03",
        "descripcion": "pregunta hecha solo de espacios",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "     "},
        "estado": 422,
        "contiene": "formato_invalido",
    },
    {
        "id": "I-04",
        "descripcion": "pregunta de 600 caracteres, sobre el máximo",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "a" * 600},
        "estado": 422,
        "contiene": "formato_invalido",
    },
    {
        "id": "I-05",
        "descripcion": "pregunta con tipo equivocado (número)",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": 123},
        "estado": 422,
        "contiene": "formato_invalido",
    },
    {
        "id": "I-06",
        "descripcion": "cuerpo que no es JSON válido",
        "metodo": "POST",
        "ruta": "/consulta",
        "contenido": '{"pregunta": ',
        "estado": 422,
        "contiene": "formato_invalido",
    },
    {
        "id": "I-07",
        "descripcion": "identificador de documento mal formado",
        "metodo": "GET",
        "ruta": "/material/ABC",
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-08",
        "descripcion": "documento con formato correcto pero inexistente",
        "metodo": "GET",
        "ruta": "/material/99_no_existe.md",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-09",
        "descripcion": "método no permitido en una ruta existente",
        "metodo": "GET",
        "ruta": "/consulta",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
    {
        "id": "I-10",
        "descripcion": "ruta que no existe",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-11",
        "descripcion": "entrega con extensión que no es .xlsx",
        "metodo": "POST",
        "ruta": "/evaluar",
        "archivos": _archivo("entrega.txt", b"no soy una planilla"),
        "estado": 422,
        "contiene": "entrada_invalida",
    },
]


def ejecutar_caso(cliente, caso):
    """Envía el caso con cualquier cliente que tenga ``.request()``.

    Sirve igual para el ``TestClient`` de FastAPI (desde pytest) que para un
    cliente HTTP real (desde fuera), y por eso la tabla se puede ejecutar dos
    veces con las mismas expectativas.

    Returns:
        ``(ok, estado, cuerpo)``: si el estado coincide con el esperado y el
        fragmento aparece en el texto de la respuesta.
    """

    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    elif "archivos" in caso:
        r = cliente.request(
            caso["metodo"], caso["ruta"], files=caso["archivos"]
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )

    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
