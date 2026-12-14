"""Modelos de entrada y salida de la API del Mentor.

Por qué modelos tipados y no diccionarios
-----------------------------------------
El servicio recibe texto libre de una persona y un archivo de una entrega. Con
``dict``, un campo que falta se descubre dentro de la lógica, ya con el trabajo
empezado; con Pydantic, la petición se rechaza en el borde, con un mensaje que dice
qué campo y por qué. Esa diferencia es lo que separa un error de formato (HTTP 422,
culpa de quien llama) de un error del servicio (HTTP 500, culpa nuestra).

Por qué la validación está en el modelo y no en el endpoint
-----------------------------------------------------------
Un endpoint que valida a mano se olvida de una regla en la segunda ruta que la
necesita. Puesto en el modelo, la regla se aplica en todas las rutas que usen ese
modelo, incluidas las que se agreguen después.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class PeticionDuda(BaseModel):
    """Pregunta del alumno sobre el material del curso."""

    pregunta: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Duda del alumno sobre el curso. No es un ejercicio para corregir.",
        examples=["¿Qué parte de la función me dice si sumo el nombre o el rango?"],
    )

    @field_validator("pregunta")
    @classmethod
    def _limpiar(cls, valor: str) -> str:
        limpio = valor.strip()
        if not limpio:
            raise ValueError("La pregunta no puede estar vacía")
        return limpio


class CitaFuente(BaseModel):
    """Fragmento del material que respalda la respuesta."""

    numero: int = Field(..., ge=1, description="Número que aparece entre corchetes en la respuesta.")
    archivo: str = Field(description="Nombre del documento del curso del que sale el fragmento.")


class RespuestaDuda(BaseModel):
    """Respuesta del mentor con la traza que permite auditarla."""

    respuesta: str = Field(description="Texto del mentor: guía, no resuelve el ejercicio.")
    citas: list[CitaFuente] = Field(
        default_factory=list,
        description="Fragmentos del material que respaldan la respuesta; vacía si no hay.",
    )
    problemas: list[str] = Field(
        default_factory=list,
        description="Citas que no apuntan a un fragmento real, o señales de que se entregó la solución.",
    )
    entregado_con_solucion: bool = Field(
        False,
        description="La guarda detectó una fórmula o una entrega directa en la respuesta.",
    )
    trace_id: str = Field(description="Identificador de la traza de esta consulta.")
    huella_prompt: str = Field(description="Huella del prompt usado, para rastrear qué versión respondió.")
    modelo: str = Field(description="Modelo que generó la respuesta.")
    costo_usd: float | None = Field(None, description="Costo estimado de la consulta, en dólares.")


class RespuestaEvaluacion(BaseModel):
    """Retroalimentación de una entrega, con el veredicto que la sostiene."""

    archivo: str = Field(description="Nombre del archivo de la entrega evaluada.")
    diagnostico: str = Field(
        description="Diagnóstico de la rúbrica; uno de los valores previstos."
    )
    explicacion: str = Field(description="Qué significa el diagnóstico, en una frase.")
    criterios: dict[str, bool] = Field(
        description="Resultado de cada criterio de la rúbrica: fórmula, valor y referencia."
    )
    retroalimentacion: str = Field(
        description="Texto para el alumno. Queda pendiente hasta que la relatora aprueba."
    )
    aprobada: bool = Field(
        False,
        description="Si es false, la retroalimentación no es definitiva: la relatora todavía no la aprobó.",
    )
    trace_id: str = Field(description="Identificador de la traza de esta evaluación.")
    huella_prompt: str = Field(description="Huella del prompt usado, para rastrear qué versión respondió.")
    modelo: str = Field(description="Modelo que redactó la retroalimentación.")
    costo_usd: float | None = Field(None, description="Costo estimado de la consulta, en dólares.")


class RespuestaSalud(BaseModel):
    """Estado del servicio, para el chequeo de vida del contenedor."""

    estado: str = Field(description="Estado del servicio; 'ok' cuando responde.")
    version: str = Field(description="Versión de la aplicación.")
    indice: str = Field(description="Estado del índice; se construye en la primera consulta.")
    modelo: str = Field(description="Modelo configurado para redactar las respuestas.")
    entregas_demo: int = Field(0, description="Cuántas entregas de práctica hay disponibles.")


class ErrorAPI(BaseModel):
    """Formato único de error, para que el cliente no tenga que adivinar la forma.

    Es el mismo sobre para todos los estados: 404, 405, 422, 500 y 503 traen
    `codigo` y `mensaje`. Un cliente que a veces recibe una cadena y a veces un
    objeto obliga a adivinar, y adivinar en el cliente es la primera forma de
    perder el error.
    """

    codigo: str = Field(
        description="Código del error: 'no_encontrado', 'formato_invalido', 'entrada_invalida', 'metodo_no_permitido', 'error_interno'."
    )
    mensaje: str = Field(description="Mensaje legible para quien consumió la API.")


class Material(BaseModel):
    """Documento del material del curso."""

    nombre: str = Field(description="Nombre del archivo del material, con su extensión.")
    caracteres: int = Field(description="Cuántos caracteres tiene el documento.")
    parrafos: int = Field(description="Cuántos párrafos tiene el documento.")
