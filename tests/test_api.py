"""La tabla de casos ejecutada desde dentro, sin levantar el servidor.

Cómo funciona
-------------
Una sola prueba recorre los quince casos; `parametrize` los convierte en quince
pruebas independientes, cada una con su identificador como nombre. Si una falla,
el mensaje dice qué se esperaba y qué se obtuvo, para no tener que abrir nada.

Por qué los dobles
------------------
`/consulta` llama al modelo, y una suite que depende de la red y de la cuota no
sirve como puerta de entrada: falla por causas que no son del código. Acá se
inyecta un servicio con modelo y buscador de mentira, y se comprueba **el
contrato**: códigos, forma de la respuesta, citas y veredicto.

El veredicto de `/evaluar` sí es real: lo calcula el código, no el modelo.

Uso:
    python -m pytest -q      (desde la raíz del repositorio)
"""

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document

from casos import CASOS, ejecutar_caso
from servicio import construccion
from servicio.logica import ServicioMentor
from servicio.main import app


class ModeloFalso:
    """Responde guiando y citando, sin red."""

    def invoke(self, prompt):
        return SimpleNamespace(
            content="Revisa el criterio de la fila. [1] (02_formulas_y_referencias.md)",
            usage_metadata={"input_tokens": 100, "output_tokens": 30, "total_tokens": 130},
        )


def _buscador(pregunta):
    return [
        Document(
            page_content="Los rangos de la tabla van con dólar en las dos coordenadas.",
            metadata={"fuente": "02_formulas_y_referencias.md"},
        )
    ]


# `servicio.main` se importa arriba y fija el servicio en None; por eso la
# inyección va después del import.
construccion.configurar_servicio(ServicioMentor(buscador=_buscador, modelo=ModeloFalso()))

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:120]}"
    )
