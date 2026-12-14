"""Formato único de error para todo el servicio (Bloque 36).

Por qué un módulo aparte
------------------------
Un servicio tiene al menos cinco formas de fallar: la entrada no valida, el
recurso no existe, el método no está permitido, el proveedor se cayó y el código
mismo falló. Si cada una devuelve una forma distinta, quien consume la API tiene
que aprender cinco formatos y adivinar en cada caso.

Acá se registran todos los manejadores juntos, así que agregar una ruta nueva no
obliga a acordarse de nada: los errores ya tienen forma.

El 500 no cuenta lo que pasó
----------------------------
El detalle de una excepción interna puede traer rutas del servidor, fragmentos de
datos o partes de una clave. Al cliente se le dice que hubo un error interno y el
detalle queda en el registro del servidor, que es donde alguien lo va a leer.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as ExcepcionHTTP

from servicio.esquemas import ErrorAPI
from servicio.logica import ErrorEntrada, ErrorMentor, ErrorNoEncontrado, ErrorProveedor

logger = logging.getLogger(__name__)

# Código propio para los estados que levanta Starlette por su cuenta.
CODIGOS_HTTP = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}


def respuesta_error(estado: int, codigo: str, mensaje: str) -> JSONResponse:
    """Arma la respuesta con el formato común."""

    return JSONResponse(
        status_code=estado,
        content=ErrorAPI(codigo=codigo, mensaje=mensaje).model_dump(),
    )


def error_interno(error: Exception) -> str:
    """Registra el detalle completo y devuelve un mensaje genérico.

    El detalle no viaja al cliente: queda en el registro del servidor, que es
    donde se investiga un 500.

    Un ``ContratoIncumplido`` es la excepción a la regla de "solo el tipo": su
    mensaje describe la **forma** (qué campo falta, qué campo sobra) y nunca el
    valor recibido, así que se puede escribir completo en el registro. Es
    justamente el caso donde el tipo no dice nada y el mensaje lo dice todo.
    """

    from servicio.contratos import ContratoIncumplido

    if isinstance(error, ContratoIncumplido):
        logger.error("contrato incumplido: %s", error)
    else:
        logger.exception("error interno no controlado: %s", type(error).__name__)
    return "Ocurrió un error interno. El detalle quedó en los registros del servidor."


def registrar(app: FastAPI) -> None:
    """Registra todos los manejadores de error en la aplicación."""

    @app.exception_handler(RequestValidationError)
    async def _formato_invalido(request: Request, exc: RequestValidationError):
        primero = exc.errors()[0] if exc.errors() else {}
        campo = ".".join(str(p) for p in primero.get("loc", ()) if p != "body")
        detalle = f"{campo}: {primero.get('msg', 'valor inválido')}".lstrip(": ")
        return respuesta_error(422, "formato_invalido", detalle)

    @app.exception_handler(ExcepcionHTTP)
    async def _http(request: Request, exc: ExcepcionHTTP):
        # 404 y 405 los levanta el propio framework (ruta o método inexistente).
        codigo = CODIGOS_HTTP.get(exc.status_code, "error_http")
        return respuesta_error(exc.status_code, codigo, str(exc.detail))

    @app.exception_handler(ErrorNoEncontrado)
    async def _no_encontrado(request: Request, exc: ErrorNoEncontrado):
        return respuesta_error(404, "no_encontrado", str(exc))

    @app.exception_handler(ErrorEntrada)
    async def _entrada_invalida(request: Request, exc: ErrorEntrada):
        return respuesta_error(422, "entrada_invalida", str(exc))

    @app.exception_handler(ErrorProveedor)
    async def _proveedor_caido(request: Request, exc: ErrorProveedor):
        return respuesta_error(503, "proveedor_no_disponible", str(exc))

    @app.exception_handler(ErrorMentor)
    async def _error_mentor(request: Request, exc: ErrorMentor):
        return respuesta_error(500, "error_servicio", str(exc))

    @app.exception_handler(Exception)
    async def _error_no_controlado(request: Request, exc: Exception):
        return respuesta_error(500, "error_interno", error_interno(exc))
