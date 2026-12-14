"""Pruebas parciales de la configuración (Bloque 39)."""

import pytest

from servicio.cadena import ConfiguracionInvalida, configuracion


def test_con_la_clave_devuelve_la_configuracion():
    datos = configuracion({"DEEPSEEK_API_KEY": "clave", "CORPUS_DIR": "corpus/x"})
    assert datos == {"directorio_corpus": "corpus/x", "modelo": "deepseek-flash"}


def test_sin_clave_falla_nombrando_la_variable():
    with pytest.raises(ConfiguracionInvalida) as error:
        configuracion({})
    assert "DEEPSEEK_API_KEY" in str(error.value)


def test_usa_los_valores_por_defecto():
    datos = configuracion({"DEEPSEEK_API_KEY": "clave"})
    assert datos["directorio_corpus"] == "corpus/curso-excel"
    assert datos["modelo"] == "deepseek-flash"


def test_la_clave_no_aparece_en_el_error():
    with pytest.raises(ConfiguracionInvalida) as error:
        configuracion({"DEEPSEEK_API_KEY": "   "})
    assert "clave" not in str(error.value)


def test_contrato_devuelve_un_diccionario_de_textos():
    datos = configuracion({"DEEPSEEK_API_KEY": "clave"})
    assert isinstance(datos, dict)
    assert all(isinstance(valor, str) for valor in datos.values())
