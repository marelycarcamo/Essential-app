"""Pruebas parciales del paso que pide la respuesta al modelo (Bloque 39)."""

from types import SimpleNamespace

from servicio.cadena import ModeloSimulado, generar


class _ModeloFijo:
    def __init__(self, texto):
        self._texto = texto

    def invoke(self, prompt):
        return SimpleNamespace(content=self._texto)


def test_devuelve_el_texto_de_la_respuesta():
    assert generar("prompt", _ModeloFijo("Respuesta del mentor")) == "Respuesta del mentor"


def test_quita_los_espacios_sobrantes():
    assert generar("prompt", _ModeloFijo("  Respuesta con bordes  ")) == "Respuesta con bordes"


def test_el_modelo_simulado_responde_y_guarda_el_prompt():
    modelo = ModeloSimulado()
    texto = generar("el prompt que recibo", modelo)
    assert isinstance(texto, str) and texto != ""
    assert modelo.prompts == ["el prompt que recibo"]


def test_contrato_devuelve_un_texto():
    assert isinstance(generar("prompt", ModeloSimulado()), str)
