"""Ejecuta los escenarios de extremo a extremo (Bloque 40).

Uso:
    python ejecutar_escenarios.py [--destino api] [--dos-veces]

Envía cada pregunta a la solución en marcha por HTTP, la compara con lo que el
escenario espera y devuelve un resultado por escenario. No se detiene en el primer
fallo: un fallo no debe esconder los demás.

Por qué el destino por omisión es la API
----------------------------------------
La interfaz es Streamlit: una persona pregunta desde el navegador y la pantalla
llama a la API. Streamlit no expone una ruta HTTP propia para consultar, así que
el contrato que se prueba por HTTP es el de la API. La interfaz se verifica aparte
con su chequeo de salud y con `verificar_stack.py`.
"""

from __future__ import annotations

import sys
import time

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {
    "api": "http://127.0.0.1:8000",
    "interfaz": "http://127.0.0.1:8080",
}

# Ruta de salud de cada servicio: la API la tiene en /salud; Streamlit en
# /_stcore/health. El verificador recorre DESTINOS y usa este mapa.
SALUD = {
    "api": "/salud",
    "interfaz": "/_stcore/health",
}


def enviar(base, escenario, destino="api"):
    """Hace la petición por el contrato del servicio: POST /consulta."""

    return httpx2.post(
        base + "/consulta",
        json={"pregunta": escenario["pregunta"]},
        timeout=180,
    )


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que no se cumple (vacía: pasa)."""

    motivos = []

    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {escenario['estado']}"
        )

    texto = respuesta.text
    try:
        datos = respuesta.json()
        if isinstance(datos, dict) and "respuesta" in datos:
            # Se mira el campo `respuesta`, no todo el JSON: si no, una palabra
            # encontrada en las citas o en una clave pasaría por estar en la
            # respuesta, y la expectativa no probaría nada.
            texto = datos["respuesta"]
    except ValueError:
        pass

    for esperado in escenario.get("contiene", []):
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")

    if "citas" in escenario:
        try:
            archivos = {c["archivo"] for c in respuesta.json().get("citas", [])}
        except (ValueError, KeyError, TypeError):
            archivos = set()
        # La API entrega una cita por fragmento recuperado, y el mismo archivo
        # puede aparecer varias veces. Lo que importa es que la fuente esperada
        # esté entre las citas, no que la lista calce exacta.
        faltan = [a for a in escenario["citas"] if a not in archivos]
        if faltan:
            motivos.append(f"faltan citas {faltan}, hay {sorted(archivos)}")

    return motivos


def correr(destino="api"):
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno."""

    base = DESTINOS[destino]
    resultados = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, e, destino)
            motivos = evaluar(e, respuesta)
            estado, cuerpo = respuesta.status_code, respuesta.text
        except httpx2.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado, cuerpo = 0, ""
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "categoria": e["categoria"],
                "estado": estado,
                "ms": ms,
                "motivos": motivos,
                "cuerpo": cuerpo,
                "descripcion": e["descripcion"],
            }
        )
    return resultados


def imprimir(resultados):
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(
            f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} "
            f"{r['ms']:>4} ms {r['descripcion']}"
        )
        for motivo in r["motivos"]:
            print(f"  -> {motivo}")

    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual en dos corridas: estado y motivos."""

    return [
        (r["id"], r["estado"], tuple(r["motivos"])) for r in resultados
    ]


if __name__ == "__main__":
    destino = "api"
    if "--destino" in sys.argv:
        destino = sys.argv[sys.argv.index("--destino") + 1]

    primera = correr(destino)
    todo_bien = imprimir(primera)

    if "--dos-veces" in sys.argv:
        segunda = correr(destino)
        igual = firma(primera) == firma(segunda)
        print(
            "Segunda corrida: "
            + ("mismos resultados" if igual else "RESULTADOS DISTINTOS")
        )
        if not igual:
            for a, b in zip(primera, segunda):
                if (a["estado"], tuple(a["motivos"])) != (b["estado"], tuple(b["motivos"])):
                    print(f"  DIFERENTE {a['id']}: {a['motivos'] or 'PASA'} | {b['motivos'] or 'PASA'}")
        todo_bien = todo_bien and igual

    sys.exit(0 if todo_bien else 1)
