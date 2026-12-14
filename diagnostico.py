"""Muestra lo que se entregan los componentes de la cadena, paso a paso.

Uso:
    python diagnostico.py
    python diagnostico.py "donde va el signo de dolar"

Se ejecuta sin Docker y sin claves: el buscador y el modelo son dobles. Si un paso
falla, se detiene ahí y dice cuál; los "ok" anteriores muestran la forma de lo que
entregó el paso previo.
"""

import sys

from langchain_core.documents import Document

from servicio import cadena

FRAGMENTOS = [
    Document(
        page_content="Los rangos de la tabla van con signo de dolar en las dos coordenadas.",
        metadata={"fuente": "02_formulas_y_referencias.md"},
    ),
    Document(
        page_content="Si fijas el criterio, todas las filas suman al primer vendedor.",
        metadata={"fuente": "03_errores_frecuentes.md"},
    ),
]


def buscador(pregunta):
    return FRAGMENTOS


def forma(valor):
    if isinstance(valor, list):
        claves = sorted({k for e in valor if isinstance(e, dict) for k in e})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    if isinstance(valor, dict):
        return f"diccionario con claves {sorted(valor)}"
    if isinstance(valor, tuple):
        return f"pareja ({type(valor[0]).__name__}, {type(valor[1]).__name__})"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"ok {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta):
    modelo = cadena.ModeloSimulado()
    fragmentos = paso("recuperar", cadena.recuperar, pregunta, buscador)
    prompt = paso("construir_prompt", cadena.construir_prompt, pregunta, fragmentos)
    texto = paso("generar", cadena.generar, prompt, modelo)
    paso("empaquetar", cadena.empaquetar, texto, fragmentos)
    paso("evaluar", cadena.evaluar, "tests/fixtures/entrega_pegada_a_mano.xlsx")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "donde va el signo de dolar")
