"""Construcción del servicio, perezosa y aparte de la capa HTTP.

Por qué perezosa
----------------
El servicio necesita el índice vectorial y la clave del proveedor para armarse.
Si se construyera al importar el módulo —o al arrancar el servidor—, `uvicorn`
moriría sin claves y ni siquiera se podría abrir la documentación en `/docs`. Es
el error que el material del bloque marca como frecuente: *"construir tu cadena al
importar el módulo"*.

Acá la construcción ocurre **la primera vez que alguien consulta**, y no antes. El
endpoint `/salud` nunca la dispara: informa lo que sabe sin pagar el costo.

Por qué el servicio vive en un módulo y no en `app.state`
---------------------------------------------------------
Los endpoints de `main.py` tienen que quedar en dos líneas, y eso solo se logra si
la lógica se llama como función. Estas funciones son la puerta: la API no sabe si
detrás hay un servicio real o un doble de prueba.

`configurar_servicio` existe para las pruebas: permite inyectar un servicio falso
sin tocar el índice ni la red.
"""

from __future__ import annotations

import os
import re
import threading
from pathlib import Path

from servicio.logica import VERSION, ErrorEntrada, ErrorNoEncontrado, ServicioMentor

_servicio: ServicioMentor | None = None
_cerrojo = threading.Lock()


def configurar_servicio(servicio: ServicioMentor | None) -> None:
    """Fija el servicio que usarán los endpoints. Lo usan las pruebas."""

    global _servicio
    with _cerrojo:
        _servicio = servicio


def servicio_actual() -> ServicioMentor | None:
    """Devuelve el servicio ya construido, o ``None`` si todavía no existe.

    No construye nada: es la consulta que usa `/salud` para informar sin pagar el
    costo de abrir el índice.
    """

    return _servicio


def obtener_servicio(k: int = 3) -> ServicioMentor:
    """Devuelve el servicio, construyéndolo la primera vez que se necesita."""

    global _servicio
    if _servicio is not None:
        return _servicio
    with _cerrojo:
        if _servicio is None:
            _servicio = construir_servicio_real(k=k)
    return _servicio


def construir_servicio_real(k: int = 3) -> ServicioMentor:
    """Arma el servicio con el índice en disco y el modelo del entorno.

    Se importa lo pesado acá y no en la cabecera para que importar este módulo no
    cargue Chroma ni LangChain: la documentación de la API tiene que abrir sin
    dependencias externas activas.

    Raises:
        SystemExit: si falta la clave del proveedor del modelo (error de
            configuración, no de código).
    """

    from dotenv import load_dotenv

    import indexar_corpus as ic
    from recuperacion import construir_modelo

    load_dotenv()
    embeddings = ic.construir_embeddings()
    documentos = ic.cargar_documentos(directorio_corpus())
    ic.actualizar_indice(embeddings, documentos)
    vectorstore = ic.abrir_indice(embeddings)
    ic.verificar_indice(vectorstore)

    def buscador(pregunta: str):
        return vectorstore.as_retriever(search_kwargs={"k": k}).invoke(pregunta)

    return ServicioMentor(
        buscador=buscador,
        modelo=construir_modelo(),
        nombre_modelo=os.environ.get("DEEPSEEK_MODEL", "deepseek-flash"),
    )


def directorio_corpus() -> Path:
    """Carpeta del material del curso.

    El Gate 2 indexa su propia documentación desde `corpus/`. La aplicación del
    Gate 3 usa el material del curso, que vive en una subcarpeta: así los dos
    corpus conviven en el repositorio sin mezclarse en el índice. Se puede cambiar
    con la variable de entorno ``CORPUS_DIR``.
    """

    return Path(os.environ.get("CORPUS_DIR", "corpus/curso-excel"))


def contar_entregas_demo(directorio: Path = Path("entregas_demo")) -> int:
    """Cuenta las entregas de práctica disponibles (para el chequeo de vida)."""

    return len(list(directorio.glob("*.xlsx"))) if directorio.is_dir() else 0


# ---------------------------------------------------------------------------
# Fachada que usan los endpoints
# ---------------------------------------------------------------------------
#
# Los endpoints de `main.py` tienen que caber en dos líneas. Estas funciones son
# la puerta: la API pide "responde esto" y no sabe si detrás hay un servicio real
# o un doble de prueba.


def responder(pregunta: str) -> dict:
    """Responde una duda del alumno.

    La auditoría se descarta acá: viaja en el log, no en el cuerpo de la respuesta.
    """

    resultado = obtener_servicio().responder_duda(pregunta)
    resultado.pop("auditoria", None)
    return resultado


def evaluar_entrega_subida(
    nombre: str | None, contenido: bytes, aprobada: bool = False
) -> dict:
    """Corrige una entrega que llegó por HTTP."""

    resultado = obtener_servicio().evaluar_entrega_subida(nombre, contenido, aprobada=aprobada)
    resultado.pop("auditoria", None)
    return resultado


def estado() -> dict:
    """Estado del servicio, **sin construir el índice**.

    `/salud` tiene que responder aunque no haya claves configuradas. Si para
    informar construyera el índice, la documentación no abriría en una máquina
    recién clonada —justo lo que el bloque pide evitar.
    """

    servicio = servicio_actual()
    return {
        "estado": "ok",
        "version": VERSION,
        "indice": "montado" if servicio is not None else "se construye en la primera consulta",
        "modelo": (
            servicio.nombre_modelo
            if servicio is not None
            else os.environ.get("DEEPSEEK_MODEL", "deepseek-flash")
        ),
        "entregas_demo": contar_entregas_demo(),
    }


# Forma que tienen los documentos del material: `01_tema.md`. Se exige porque
# distingue "me equivoqué de nombre" (422) de "ese documento no existe" (404):
# sin el patrón, cualquier cadena rara terminaría en 404 y el cliente no sabría
# que el problema era de formato.
PATRON_MATERIAL = re.compile(r"^\d{2}_[a-z_]+\.md$")


def material(nombre: str) -> dict:
    """Devuelve los datos de un documento del material del curso.

    Raises:
        ErrorEntrada: si el nombre no tiene el formato del material.
        ErrorNoEncontrado: si el documento no existe en el corpus.
    """

    if not PATRON_MATERIAL.match(nombre):
        raise ErrorEntrada("El documento debe llamarse como 01_tema.md")

    ruta = directorio_corpus() / nombre
    if not ruta.is_file():
        raise ErrorNoEncontrado(
            f"No existe el documento {nombre!r} en el material del curso"
        )

    texto = ruta.read_text(encoding="utf-8")
    parrafos = [bloque for bloque in texto.split("\n\n") if bloque.strip()]
    return {"nombre": nombre, "caracteres": len(texto), "parrafos": len(parrafos)}
