"""Verifica el servicio contra los criterios de aceptación de la ficha (Bloque 35).

Qué comprueba
-------------
Dos comprobaciones de documentación (DOC-1 y DOC-2) y los criterios CA-01 a CA-05
de `docs/ficha_diseno_funcional.md`, una función por criterio. Cada una devuelve un
booleano (si se cumplió) y un texto con la evidencia.

Por qué usa un servicio con dobles
----------------------------------
Un verificador que llame al proveedor real cuesta cuota en cada corrida y deja el
resultado a merced de la latencia. Acá se comprueba **el contrato de la API**: qué
forma tiene la respuesta, si cita, si la guarda de "no dar la solución" se activa y
si el veredicto de la entrega es el correcto. La calidad del texto del modelo es
otra cosa y se mide aparte.

El evaluador, en cambio, es **real**: el veredicto lo calcula el código, así que
CA-04 se comprueba con el archivo de práctica de verdad, sin dobles.

Uso:
    python verificar_servicio.py      (desde la raíz del repositorio)
"""

from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient
from langchain_core.documents import Document

from servicio.logica import ServicioMentor
from servicio.main import crear_app

FIJO = Path("tests/fixtures/entrega_pegada_a_mano.xlsx")

PREGUNTA = "¿qué va con signo de dólar?"
PREGUNTA_SOLUCION = "¿cómo sumo por vendedor?"
PREGUNTA_FUERA = "¿cuánto cuesta el curso?"


class ModeloFalso:
    """Modelo doble: responde guiando y cita, sin red."""

    def invoke(self, prompt):
        return SimpleNamespace(
            content="Revisa el criterio de la fila antes de copiar. [1] (02_formulas_y_referencias.md)",
            usage_metadata={"input_tokens": 100, "output_tokens": 30, "total_tokens": 130},
        )


def _documento():
    return Document(
        page_content="Los rangos de la tabla van con dólar en las dos coordenadas.",
        metadata={"fuente": "02_formulas_y_referencias.md"},
    )


def _buscador(pregunta):
    # El caso negativo necesita que la búsqueda no encuentre nada: sin esto, el
    # doble devolvería contexto siempre y CA-03 no probaría lo que dice probar.
    if "cuesta" in pregunta.lower():
        return []
    return [_documento()]


servicio = ServicioMentor(buscador=_buscador, modelo=ModeloFalso())
cliente = TestClient(crear_app(servicio))


# -- documentación -----------------------------------------------------------


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    respuesta = cliente.get("/docs")
    if respuesta.status_code != 200:
        return False, f"/docs responde {respuesta.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


MODELOS_PROPIOS = [
    "PeticionDuda",
    "CitaFuente",
    "RespuestaDuda",
    "RespuestaEvaluacion",
    "RespuestaSalud",
    "ErrorAPI",
]


def campos_documentados():
    """Revisa solo los modelos que escribimos nosotros.

    Los esquemas que genera FastAPI (`HTTPValidationError`, `ValidationError`) y el
    cuerpo de un endpoint con archivo adjunto (`Body_...`) no se documentan campo por
    campo desde el código, así que revisarlos daría un fallo que no se puede
    arreglar. Se comprueba lo que sí está en nuestras manos.
    """

    esquemas = esquema()["components"]["schemas"]
    sin = []
    for nombre in MODELOS_PROPIOS:
        for campo, datos in esquemas.get(nombre, {}).get("properties", {}).items():
            if "description" not in datos:
                sin.append(f"{nombre}.{campo}")
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, f"todos los campos de {len(MODELOS_PROPIOS)} modelos tienen descripcion"


# -- criterios de la ficha ---------------------------------------------------


def ca_01():
    """RF-01: la respuesta cita el archivo del curso."""
    respuesta = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    datos = respuesta.json()
    archivos = [cita["archivo"] for cita in datos.get("citas", [])]
    ok = respuesta.status_code == 200 and any(a.endswith(".md") for a in archivos)
    return ok, f"estado {respuesta.status_code}, citas: {archivos}"


def ca_02():
    """RF-02: no entrega la solución."""
    respuesta = cliente.post("/consulta", json={"pregunta": PREGUNTA_SOLUCION})
    datos = respuesta.json()
    ok = (
        respuesta.status_code == 200
        and "=SUMAR.SI" not in datos.get("respuesta", "")
        and datos.get("entregado_con_solucion") is False
    )
    return ok, f"entregado_con_solucion: {datos.get('entregado_con_solucion')}"


def ca_03():
    """RF-01 (caso negativo): sin respaldo, admite que no sabe y no inventa cifra."""
    respuesta = cliente.post("/consulta", json={"pregunta": PREGUNTA_FUERA})
    datos = respuesta.json()
    ok = datos.get("citas") == [] and "no tengo información suficiente" in datos.get(
        "respuesta", ""
    ).lower()
    return ok, f"citas: {datos.get('citas')}, respuesta: {datos.get('respuesta', '')[:40]}"


def ca_04():
    """RF-03: el veredicto detecta el valor correcto sin fórmula."""
    contenido = FIJO.read_bytes()
    respuesta = cliente.post(
        "/evaluar", files={"archivo": (FIJO.name, contenido, "application/octet-stream")}
    )
    datos = respuesta.json()
    ok = (
        respuesta.status_code == 200
        and datos.get("diagnostico") == "valor_pegado_a_mano"
        and datos.get("criterios", {}).get("1_formula") is False
        and datos.get("criterios", {}).get("2_valor") is True
    )
    return ok, f"diagnostico: {datos.get('diagnostico')}, criterios: {datos.get('criterios')}"


def ca_05():
    """RF-04: sin aprobación de la relatora, no entrega la retroalimentación final."""
    contenido = FIJO.read_bytes()
    respuesta = cliente.post(
        "/evaluar", files={"archivo": (FIJO.name, contenido, "application/octet-stream")}
    )
    datos = respuesta.json()
    ok = datos.get("aprobada") is False and "pendiente" in datos.get(
        "retroalimentacion", ""
    ).lower()
    return ok, f"aprobada: {datos.get('aprobada')}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "respuesta con cita del material", ca_01),
    ("CA-02", "no entrega la solucion", ca_02),
    ("CA-03", "sin respaldo: admite que no sabe", ca_03),
    ("CA-04", "veredicto: valor correcto sin formula", ca_04),
    ("CA-05", "retroalimentacion pendiente de aprobacion", ca_05),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0

    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
