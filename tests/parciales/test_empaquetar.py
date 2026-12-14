"""Pruebas parciales del empaquetador (Bloque 39)."""

from servicio.cadena import empaquetar


def _fragmentos():
    return [
        {"fuente": "02_formulas_y_referencias.md", "texto": "Los rangos van con dolar."},
        {"fuente": "03_errores_frecuentes.md", "texto": "Fijar el criterio repite el total."},
    ]


def test_devuelve_el_texto_y_las_fuentes():
    texto, fuentes = empaquetar("respuesta", _fragmentos())
    assert texto == "respuesta"
    assert fuentes == ["02_formulas_y_referencias.md", "03_errores_frecuentes.md"]


def test_no_repite_fuentes():
    repetidos = [
        {"fuente": "manual.md", "texto": "uno"},
        {"fuente": "manual.md", "texto": "dos"},
    ]
    _, fuentes = empaquetar("respuesta", repetidos)
    assert fuentes == ["manual.md"]


def test_sin_fragmentos_devuelve_lista_vacia():
    texto, fuentes = empaquetar("respuesta", [])
    assert texto == "respuesta"
    assert fuentes == []


def test_contrato_las_fuentes_son_textos():
    _, fuentes = empaquetar("respuesta", _fragmentos())
    assert isinstance(fuentes, list)
    assert all(isinstance(fuente, str) for fuente in fuentes)
