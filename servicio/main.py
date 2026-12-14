"""Capa HTTP del Mentor: traduce peticiones y respuestas, y nada más.

La regla del bloque
-------------------
**Ningún endpoint de este archivo contiene lógica de negocio.** Recibe datos ya
validados, llama a una función y devuelve el modelo. Si un endpoint empieza a
crecer, lo que lo hace crecer pertenece a `servicio/logica.py`.

Sin claves para arrancar
------------------------
La aplicación **no construye el índice al importarse ni al arrancar**. Eso permite
abrir `/docs` en una máquina recién clonada, sin claves del proveedor. La
construcción ocurre en la primera consulta (ver `servicio/construccion.py`).

Errores
-------
Todos los manejadores viven en `servicio/errores.py` y se registran de una vez.
Los estados posibles de cada ruta se declaran en `responses=`, así que aparecen en
la documentación: quien consume la API ve qué esperar antes de equivocarse.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, File, UploadFile

from servicio import construccion, errores, logica
from servicio.esquemas import (
    ErrorAPI,
    Material,
    PeticionDuda,
    RespuestaDuda,
    RespuestaEvaluacion,
    RespuestaSalud,
)
from servicio.logica import VERSION

logger = logging.getLogger(__name__)

# Errores que el servicio puede devolver en las rutas que reciben datos.
RESPUESTAS_CON_ENTRADA = {
    422: {"model": ErrorAPI, "description": "La entrada no valida"},
    500: {"model": ErrorAPI, "description": "Error interno del servicio"},
}

RESPUESTAS_COM_PROVEEDOR = {
    **RESPUESTAS_CON_ENTRADA,
    503: {"model": ErrorAPI, "description": "El proveedor del modelo no responde"},
}

RESPUESTAS_DE_RECURSO = {
    404: {"model": ErrorAPI, "description": "El recurso no existe"},
    422: {"model": ErrorAPI, "description": "El identificador no tiene el formato esperado"},
}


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

    errores.registrar(app)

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
        responses=RESPUESTAS_COM_PROVEEDOR,
    )
    def consulta(peticion: PeticionDuda) -> RespuestaDuda:
        """Devuelve la respuesta del mentor con las citas que la respaldan."""

        return RespuestaDuda(**construccion.responder(peticion.pregunta))

    @app.post(
        "/evaluar",
        response_model=RespuestaEvaluacion,
        tags=["mentor"],
        summary="Corregir una entrega con la rúbrica",
        responses=RESPUESTAS_COM_PROVEEDOR,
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

    @app.get(
        "/material/{nombre}",
        response_model=Material,
        tags=["material"],
        summary="Consultar un documento del material del curso",
        responses=RESPUESTAS_DE_RECURSO,
    )
    def material(nombre: str) -> Material:
        """Devuelve los datos de un documento del material del curso."""

        return Material(**construccion.material(nombre))

    return app


app = crear_app()
