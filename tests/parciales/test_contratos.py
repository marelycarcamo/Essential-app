"""Pruebas de las guardias de contrato (Bloque 39, lección 2)."""

import pytest

from servicio.contratos import ContratoIncumplido, Fragmento, exigir


def test_fragmento_correcto_pasa():
    exigir(list[Fragmento], [{"fuente": "a.md", "texto": "hola"}], "recuperar")


def test_campo_renombrado_falla_nombrando_al_componente():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"fuente": "a.md", "contenido": "hola"}], "recuperar")
    assert "recuperar no cumple su contrato" in str(error.value)


def test_campo_extra_es_un_error():
    with pytest.raises(ContratoIncumplido):
        exigir(list[Fragmento], [{"fuente": "a.md", "texto": "hola", "puntaje": 0.9}], "recuperar")


def test_el_mensaje_no_incluye_el_valor():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"fuente": "a.md", "texto": 123}], "recuperar")
    assert "123" not in str(error.value)


def test_contrato_el_mensaje_nombra_el_componente_y_los_campos():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"contenido": "hola"}], "recuperar")
    mensaje = str(error.value)
    assert "recuperar" in mensaje
    assert "texto" in mensaje
    assert "contenido" in mensaje
