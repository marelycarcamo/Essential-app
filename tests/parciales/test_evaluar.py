"""Pruebas parciales del evaluador determinista (Bloque 39)."""

from pathlib import Path

from servicio.cadena import evaluar

FICHA_ENTREGA = Path(__file__).resolve().parent.parent / "fixtures" / "entrega_pegada_a_mano.xlsx"


def test_diagnostica_el_valor_copiado_a_mano():
    veredicto = evaluar(FICHA_ENTREGA)
    assert veredicto["diagnostico"] == "valor_pegado_a_mano"


def test_marca_el_valor_cumplido_y_la_formula_ausente():
    criterios = evaluar(FICHA_ENTREGA)["criterios"]
    assert criterios["2_valor"] is True
    assert criterios["1_formula"] is False
    assert criterios["3_referencia"] is False


def test_el_veredicto_nombra_el_archivo():
    assert evaluar(FICHA_ENTREGA)["archivo"] == "entrega_pegada_a_mano.xlsx"


def test_contrato_el_veredicto_trae_sus_campos():
    veredicto = evaluar(FICHA_ENTREGA)
    assert {"archivo", "diagnostico", "explicacion", "criterios"} <= set(veredicto)
    assert isinstance(veredicto["criterios"], dict)
