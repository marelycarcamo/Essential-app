"""Verifica la composición de servicios de punta a punta (Bloque 38).

Siete comprobaciones sobre `compose.yaml`: que el archivo sea válido, que los dos
servicios arranquen y queden sanos, que la API responda, que la interfaz llegue a
la API por la red interna, que la tabla de casos pase contra la API publicada y
que al apagar no quede nada.

Siempre apaga la composición al terminar, pase lo que pase.

Por qué la interfaz se comprueba con `exec`
-------------------------------------------
La interfaz es Streamlit, no una API: no tiene una ruta propia que devuelva JSON.
Se comprueba que su contenedor esté sano y que, desde dentro, alcance la API por
`http://api:8000`. Eso es lo que el usuario necesita: que la pantalla pueda
hablar con el servicio.

Uso:
    python verificar_stack.py      (desde la raíz del repositorio)
"""

from __future__ import annotations

import json
import subprocess
import sys

import httpx2

from casos import CASOS, ejecutar_caso

API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"


def compose(*args):
    r = subprocess.run(
        ["docker", "compose", *args], capture_output=True, text=True, errors="replace"
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, texto = compose("config", "--quiet")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "compose.yaml es valido"


def arranca():
    codigo, texto = compose("up", "-d", "--build", "--wait", "--wait-timeout", "240")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "docker compose up --wait termino sin errores"


def servicios_sanos():
    _, texto = compose("ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln.strip().startswith("{")]
    estados = {f.get("Service", "?"): (f.get("Health") or f.get("State")) for f in filas}
    ok = bool(estados) and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    r = httpx2.get(API + "/salud", timeout=10)
    return r.status_code == 200, f"GET {API}/salud -> {r.text[:80]}"


def interfaz_llega_a_api():
    r = httpx2.get(INTERFAZ + "/_stcore/health", timeout=10)
    if r.status_code != 200:
        return False, f"la interfaz responde {r.status_code}"
    codigo, texto = compose(
        "exec",
        "-T",
        "interfaz",
        "python",
        "-c",
        "import urllib.request as u; print(u.urlopen('http://api:8000/salud', timeout=5).status)",
    )
    ok = codigo == 0 and texto.strip().endswith("200")
    return ok, f"interfaz sana y desde ella la API responde {texto.strip()[:40]}"


def casos_pasan():
    """Corre la tabla y, si algo falla, dice qué caso y qué error."""

    fallos = []
    bien = 0
    with httpx2.Client(base_url=API, timeout=180) as cliente:
        for caso in CASOS:
            try:
                ok, estado, texto = ejecutar_caso(cliente, caso)
            except Exception as error:
                fallos.append(f"{caso['id']} {type(error).__name__}: {error}")
                continue
            if ok:
                bien += 1
            else:
                fallos.append(
                    f"{caso['id']} esperaba {caso['estado']} y obtuvo {estado}: {texto[:80]}"
                )

    evidencia = f"{bien} de {len(CASOS)} casos en la API"
    if fallos:
        evidencia += " · fallan: " + " | ".join(fallos[:5])
    return bien == len(CASOS), evidencia


def baja_limpia():
    compose("down")
    _, restantes = compose("ps", "-q")
    return restantes == "", "no queda ningun contenedor del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar():
    cumplidas = 0
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if id_ == "STK-6" and not ok:
                # Antes de que el finally haga `down`, se muestran las últimas
                # líneas del servicio: el log es donde queda la causa real.
                _, registros = compose("logs", "api", "--tail", "30")
                print("--- final del registro de la api ---")
                print(registros[-2500:])
            if i <= 1 and not ok:
                break
    finally:
        compose("down")

    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
