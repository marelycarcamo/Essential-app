"""Capa HTTP del Mentor: traduce peticiones y respuestas, y nada más.

La regla del bloque
-------------------
**Ningún endpoint de este archivo contiene lógica de negocio.** Recibe datos ya
validados, llama a una función y devuelve el modelo. Si un endpoint empieza a
crecer, lo que lo hace crecer pertenece a `servicio/logica.py`.

Por qué importa la regla y no es solo estética: con la lógica dentro del endpoint,
probarla obliga a levantar el servidor y cada ruta nueva repite el cálculo. Con la
lógica aparte, `tests/test_api.py` prueba el transporte (códigos, formato de error,
validación) y `tests/test_servicio.py` prueba el comportamiento (citas, filtro,
veredicto), cada uno por su lado.

Sin claves para arrancar
------------------------
La aplicación **no construye el índice al importarse ni al arrancar**. Eso es lo
que permite abrir `/docs` en una máquina recién clonada, sin claves del proveedor.
La construcción ocurre en la primera consulta (ver `servicio/construccion.py`).

Formato único de error
----------------------
Todas las fallas salen con la misma forma: `{"error", "detalle", "trace_id"}`,
incluidos los errores de validación que FastAPI devolvería con otro formato por
defecto. Un cliente que a veces recibe una cadena y a veces un objeto obliga a
adivinar, y adivinar en el cliente es el primer paso para perder el error.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from servicio import construccion, logica
from servicio.esquemas import (
    ErrorAPI,
    PeticionDuda,
    RespuestaDuda,
    RespuestaEvaluacion,
    RespuestaSalud,
)
from servicio.logica import VERSION, ErrorEntrada, ErrorMentor, ErrorProveedor

logger = logging.getLogger(__name__)


def crear_app(servicio: logica.ServicioMentor | None = None) -> FastAPI:
    """Arma la aplicación. El servicio se puede inyectar para las pruebas."""

    construccion.configurar_servicio(servicio)

    app = FastAPI(
        title="Mentor que no da la respuesta",
        version=VERSION,
        description=(
            "Tutor de un curso corto: responde solo con el material del curso, "
            "guía sin resolver y corrige con rúbrica sin poner nota."
        ),
    )

    # -- manejadores de error ------------------------------------------------

    @app.exception_handler(RequestValidationError)
    async def _formato_invalido(request: Request, exc: RequestValidationError):
        primero = exc.errors()[0] if exc.errors() else {}
        campo = ".".join(str(parte) for parte in primero.get("loc", ()) if parte != "body")
        return JSONResponse(
            status_code=422,
            content=ErrorAPI(
                error="formato_invalido",
                detalle=f"{campo}: {primero.get('msg', 'valor inválido')}".lstrip(": "),
            ).model_dump(),
        )

    @app.exception_handler(ErrorEntrada)
    async def _entrada_invalida(request: Request, exc: ErrorEntrada):
        return JSONResponse(
            status_code=422,
            content=ErrorAPI(error="entrada_invalida", detalle=str(exc)).model_dump(),
        )

    @app.exception_handler(ErrorProveedor)
    async def _proveedor_caido(request: Request, exc: ErrorProveedor):
        return JSONResponse(
            status_code=503,
            content=ErrorAPI(error="proveedor_no_disponible", detalle=str(exc)).model_dump(),
        )

    @app.exception_handler(ErrorMentor)
    async def _error_mentor(request: Request, exc: ErrorMentor):
        return JSONResponse(
            status_code=500,
            content=ErrorAPI(error="error_servicio", detalle=str(exc)).model_dump(),
        )

    # -- rutas ---------------------------------------------------------------

    @app.get(
        "/salud",
        response_model=RespuestaSalud,
        tags=["sistema"],
        summary="Comprobar el servicio",
    )
    def salud() -> RespuestaSalud:
        """Informa el estado sin construir el índice."""

        return RespuestaSalud(**construccion.estado())

    @app.post(
        "/consulta",
        response_model=RespuestaDuda,
        tags=["mentor"],
        summary="Responder una duda con el material del curso",
    )
    def consulta(peticion: PeticionDuda) -> RespuestaDuda:
        """Devuelve la respuesta del mentor con las citas que la respaldan."""

        return RespuestaDuda(**construccion.responder(peticion.pregunta))

    @app.post(
        "/evaluar",
        response_model=RespuestaEvaluacion,
        tags=["mentor"],
        summary="Corregir una entrega con la rúbrica",
    )
    def evaluar(
        archivo: UploadFile = File(..., description="Entrega del ejercicio en formato .xlsx"),
        aprobada: bool = False,
    ) -> RespuestaEvaluacion:
        """Devuelve el veredicto por criterio y la retroalimentación, sin nota.

        `aprobada` es el punto de supervisión humana: el veredicto se calcula
        siempre, pero la retroalimentación no se entrega como definitiva hasta que
        la relatora la aprueba.
        """

        contenido = archivo.file.read(logica.TAMANO_MAXIMO_ENTREGA + 1)
        return RespuestaEvaluacion(
            **construccion.evaluar_entrega_subida(archivo.filename, contenido, aprobada=aprobada)
        )

    return app


app = crear_app()
