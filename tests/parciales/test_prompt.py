"""Pruebas parciales del armador del prompt (Bloque 39)."""

from servicio.cadena import construir_prompt


def _fragmentos():
    return [
        {"fuente": "02_formulas_y_referencias.md", "texto": "Los rangos van con dolar."},
        {"fuente": "03_errores_frecuentes.md", "texto": "Fijar el criterio repite el total."},
    ]


def test_el_prompt_incluye_la_pregunta():
    prompt = construir_prompt("donde va el dolar", _fragmentos())
    assert "donde va el dolar" in prompt


def test_el_prompt_incluye_el_contexto():
    prompt = construir_prompt("donde va el dolar", _fragmentos())
    assert "Los rangos van con dolar." in prompt
    assert "Fijar el criterio repite el total." in prompt


def test_sin_fragmentos_sigue_armando_el_prompt():
    prompt = construir_prompt("una pregunta", [])
    assert "una pregunta" in prompt


def test_contrato_el_prompt_es_un_texto():
    prompt = construir_prompt("pregunta", _fragmentos())
    assert isinstance(prompt, str)
    assert prompt.strip() != ""
