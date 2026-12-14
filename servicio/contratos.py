"""Guardias de contrato entre los componentes de la cadena (Bloque 39).

El problema que resuelve
------------------------
Un componente que se ejecuta sin error puede estar entregando algo incorrecto, y
el error aparece después, en otro lugar: el siguiente componente busca un campo
que no llegó y falla con un `KeyError` que no señala de dónde vino el problema.

`exigir()` comprueba la forma justo en la frontera: si el recuperador entrega
fragmentos sin `texto`, el error dice "recuperar no cumple su contrato" en vez de
apuntar al componente que solo lo consumía.

Por qué el mensaje no incluye el valor
--------------------------------------
El texto que se arma describe **la forma** (qué campo falta, qué campo sobra) y
nunca el contenido recibido: ese contenido puede ser un dato de un alumno o una
clave. Un mensaje de error que filtra el secreto que debía proteger no es un
diagnóstico, es una fuga.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(RuntimeError):
    """Un componente entregó algo distinto de lo que prometió."""


class Fragmento(BaseModel):
    """Lo que un fragmento recuperado debe tener, y nada más.

    `extra="forbid"` rechaza campos que el contrato no declara. Por omisión
    Pydantic los ignora en silencio, y un campo sobrando —o renombrado— pasaría
    sin aviso hasta romper al componente siguiente.
    """

    model_config = ConfigDict(extra="forbid")

    fuente: str
    texto: str


def exigir(tipo, valor, componente: str) -> None:
    """Comprueba que ``valor`` cumple ``tipo`` o falla nombrando al culpable."""

    try:
        TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}"
            for e in error.errors()
        )
        raise ContratoIncumplido(
            f"{componente} no cumple su contrato: {problemas}"
        ) from None
