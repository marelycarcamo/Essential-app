"""Verifica que la entrega del bloque 38 está completa (Bloque 38).

Qué comprueba
-------------
La forma de la entrega, no su contenido: que el compose tenga al menos dos
servicios con versiones fijas y una dependencia con condición, que el README traiga
las seis secciones con sus títulos exactos, que mencione todas las variables del
`.env.example`, que los archivos que nombra existan, que los puertos publicados
estén explicados, que el registro de la verificación cruzada tenga seis criterios
y que el buscador de secretos termine en verde.

Es el criterio de "listo para entregar" del bloque.

Uso:
    python verificar_entrega.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

COMPOSE = "compose.yaml"
README = "README.md"
EJEMPLO = ".env.example"
REGISTRO = "docs/verificacion_cruzada.md"

SECCIONES_EXIGIDAS = [
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes",
]
MIN_SERVICIOS = 2
CRITERIOS = tuple(f"VC-{i}" for i in range(1, 7))


def compose_config():
    r = subprocess.run(
        ["docker", "compose", "config", "--format", "json"],
        capture_output=True,
        text=True,
        errors="replace",
    )
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def servicios_con_condicion(servicios):
    """Servicios que dependen de otro con `condition`."""

    return [
        nombre
        for nombre, servicio in servicios.items()
        if any(
            isinstance(d, dict) and "condition" in d
            for d in (servicio.get("depends_on") or {}).values()
        )
    ]


def entrega_completa():
    errores = []

    configuracion = compose_config()
    if configuracion is None:
        return ["ENT-1 no se pudo leer compose.yaml (¿docker compose config?)"]

    servicios = configuracion.get("services", {})
    if len(servicios) < MIN_SERVICIOS:
        errores.append(f"ENT-1 hay {len(servicios)} servicio(s), se piden {MIN_SERVICIOS}")

    sin_version = [
        nombre
        for nombre, servicio in servicios.items()
        if not servicio.get("image", "").partition(":")[2]
        or servicio.get("image", "").endswith(":latest")
    ]
    if sin_version:
        errores.append(f"ENT-1 imagenes sin version fija: {sin_version}")

    if not servicios_con_condicion(servicios):
        errores.append("ENT-1 ningun depends_on usa condition")

    if not Path(README).exists():
        errores.append("ENT-2 falta README.md")
    else:
        texto = Path(README).read_text(encoding="utf-8")
        encabezados = re.findall(r"(?m)^## (.+?)\s*$", texto)
        faltan = [s for s in SECCIONES_EXIGIDAS if s not in encabezados]
        if faltan:
            errores.append(f"ENT-2 al README le faltan secciones: {faltan}")

        if Path(EJEMPLO).exists():
            variables = [
                linea.partition("=")[0].strip()
                for linea in Path(EJEMPLO).read_text(encoding="utf-8").splitlines()
                if "=" in linea and not linea.strip().startswith("#")
            ]
            no_mencionadas = [v for v in variables if v and v not in texto]
            if no_mencionadas:
                errores.append(f"ENT-3 el README no menciona: {no_mencionadas}")

        for archivo in re.findall(r"[\w./-]+\.(?:py|yaml|yml|md|txt|json|sh)", texto):
            if not Path(archivo).exists():
                errores.append(f"ENT-4 el README menciona un archivo que no existe: {archivo}")

        puertos = {
            str(publicado)
            for servicio in servicios.values()
            for publicado in (servicio.get("ports") or [])
            if str(publicado).split(":")[0].isdigit()
        }
        for puerto in sorted(puertos):
            if puerto not in texto:
                errores.append(f"ENT-5 el README no menciona el puerto {puerto}")

    if not Path(REGISTRO).exists():
        errores.append("ENT-6 falta docs/verificacion_cruzada.md")
    else:
        registro = Path(REGISTRO).read_text(encoding="utf-8")
        faltan = [c for c in CRITERIOS if c not in registro]
        if faltan:
            errores.append(f"ENT-6 al registro le faltan criterios: {faltan}")
        if not re.search(r"(?m)^- Hallazgo \d+", registro):
            errores.append("ENT-6 el registro no tiene hallazgos")
        if not re.search(r"(?m)^  Decisión: ", registro):
            errores.append("ENT-6 el registro no tiene decisiones")

    r = subprocess.run(
        [sys.executable, "buscar_secretos.py"],
        capture_output=True,
        text=True,
        errors="replace",
    )
    if r.returncode != 0:
        errores.append("ENT-7 buscar_secretos.py no termino en verde")

    return errores


if __name__ == "__main__":
    problemas = entrega_completa()
    for problema in problemas:
        print("ERROR:", problema)
    if problemas:
        sys.exit(1)
    print("Entrega verificada: compose, README, secretos y registro estan completos")
