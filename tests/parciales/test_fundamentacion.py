"""Pruebas del detector de fundamentación (Bloque 43)."""

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No tengo información suficiente y verificada para responder esto."
PLAZO = [{"fuente": "02_formulas_y_referencias.md", "texto": "Tienes 30 dias."}]


def codigos(respuesta, fragmentos):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos("Tienes 30 dias.", PLAZO) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("Tienes 45 dias.", PLAZO) == ["cifra_inventada"]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "Tienes 30 dias segun reglas.pdf."
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "Tienes 30 dias segun reglas_2024.pdf."
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_las_citas_no_se_cuentan_como_cifras():
    respuesta = "Tienes 30 dias [1] (02_formulas_y_referencias.md)."
    assert codigos(respuesta, PLAZO) == []


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Si, vendemos.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Si, 45 dias.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos("Tienes quince dias.", PLAZO) == []
