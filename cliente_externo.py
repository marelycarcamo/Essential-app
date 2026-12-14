"""Ejecuta la tabla de casos contra el servicio en marcha, desde fuera.

Por qué dos ejecuciones
-----------------------
La suite de pytest llama a la aplicación directamente, sin red. Eso prueba la
lógica, pero no prueba que el servicio *esté* bien montado: puerto, arranque,
serialización por HTTP. Este cliente habla por HTTP con el proceso real, que es lo
único que ve quien va a usar la API.

Uso:
    # en una terminal
    uvicorn servicio.main:app --port 8000
    # en otra
    python cliente_externo.py
    python cliente_externo.py http://127.0.0.1:8001     # otro puerto
"""

from __future__ import annotations

import sys

import httpx2

from casos import CASOS, ejecutar_caso

BASE_POR_DEFECTO = "http://127.0.0.1:8000"


def ejecutar(base_url: str = BASE_POR_DEFECTO) -> int:
    """Corre todos los casos contra el servicio y devuelve el código de salida."""

    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=60) as cliente:
        for caso in CASOS:
            try:
                ok, estado, cuerpo = ejecutar_caso(cliente, caso)
            except Exception as error:
                ok, estado, cuerpo = False, "error", f"{type(error).__name__}: {error}"

            if ok:
                cumplidos += 1
            marca = "PASA " if ok else "FALLA"
            print(f"{marca} {caso['id']} {caso['descripcion']} -> {estado}")
            if not ok:
                print(f"       esperado {caso['estado']} con {caso['contiene']!r}: {cuerpo[:100]}")

    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return 0 if cumplidos == len(CASOS) else 1


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else BASE_POR_DEFECTO
    try:
        raise SystemExit(ejecutar(base))
    except httpx2.ConnectError:
        raise SystemExit(f"No se pudo conectar a {base}. Arranca el servicio primero.")
