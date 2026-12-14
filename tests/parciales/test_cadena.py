"""Pruebas de par y de cadena (Bloque 39, nivel 2 y 3)."""

from types import SimpleNamespace

from langchain_core.documents import Document

from servicio.cadena import construir_prompt, ejecutar, recuperar


def _buscador(pregunta):
    return [
        Document(
            page_content="Los rangos van con dolar en las dos coordenadas.",
            metadata={"fuente": "02_formulas_y_referencias.md"},
        )
    ]


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts: list[str] = []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        return SimpleNamespace(content="respuesta fija [1]")


def test_recuperar_y_construir_prompt_se_entienden():
    pregunta = "donde va el dolar"
    prompt = construir_prompt(pregunta, recuperar(pregunta, _buscador))
    assert "Los rangos van con dolar" in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar("donde va el dolar", _buscador, modelo=espia)
    assert "Los rangos van con dolar" in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    texto, fuentes = ejecutar("donde va el dolar", _buscador)
    assert isinstance(texto, str) and texto != ""
    assert fuentes == ["02_formulas_y_referencias.md"]
