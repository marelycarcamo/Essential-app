"""Busca secretos en el repositorio y en la imagen (Bloque 38).

Por qué existe
--------------
Un secreto que entra al repositorio o a la imagen ya no es secreto: git lo guarda
para siempre y una imagen se copia a cualquier lado. Revisarlo a ojo no sirve,
porque vive en lugares que uno no mira: la línea de un comando en el historial de
la imagen, el bloque de variables del contenedor, un archivo olvidado.

Cinco comprobaciones:

- SEC-1 ningún archivo versionado contiene un valor con forma de secreto;
- SEC-2 ".env" está ignorado por git;
- SEC-3 ".env" no está versionado;
- SEC-4 ".env.example" existe y no trae valores en las variables secretas;
- SEC-5 la imagen no guarda valores en sus variables ni en su historial.

Los hallazgos se imprimen con el valor parcialmente oculto: el propio informe no
debe escribir la clave en la terminal.

Uso:
    python buscar_secretos.py                          # sin imagen
    python buscar_secretos.py mentor-sin-respuesta-api:1.0.0
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE_SECRETO = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)

# Nombres con forma de variable secreta. El valor se captura; se exige que tenga
# forma de valor (no una referencia como ${VAR}) para no llenar el informe de falsos
# positivos con las interpolaciones de compose.yaml.
ASIGNACION = re.compile(
    r"\b[A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Za-z0-9_]*\s*[:=]\s*"
    r"[\"'`]?([^\s\"'`,}]+)"
)
ASIGNACION_PY = re.compile(
    r"\b[A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Za-z0-9_]*\s*=\s*"
    r"[\"']([^\"']+)[\"']"
)

IGNORAR_CARPETAS = {".git", ".venv", "venv", "env", "__pycache__", ".pytest_cache",
                    "vectorstore", "entregas_demo", "node_modules", ".tmp-gate3-build"}

# Nombres que coinciden con la regla pero no son secretos del proyecto: la imagen
# base python:...-slim trae GPG_KEY, la clave pública con la que se firma Python.
# No es un valor que este proyecto deba esconder.
NOMBRES_PUBLICOS = {"GPG_KEY"}


def nombre_de(m) -> str:
    """Nombre de la variable a partir del texto que coincidió."""

    return re.split(r"[:=]", m.group(0), maxsplit=1)[0].strip().split()[-1]


def ocultar(valor: str) -> str:
    """Muestra el comienzo del valor y oculta el resto."""

    valor = valor.strip()
    return valor[:4] + "***" if len(valor) > 4 else "***"


def es_referencia(valor: str) -> bool:
    """¿El valor es una referencia o un ejemplo, y no un secreto escrito?

    "tu_clave_api" o "<pon_aqui_tu_clave>" son lo que traen las plantillas: señalan
    dónde va la clave, no son la clave. Si no se distinguieran, el informe quedaría
    lleno de falsos positivos —como los del README del Gate 2 que se conserva— y un
    informe que nadie lee no sirve.
    """

    v = valor.strip().lower()
    return (
        not v
        or v.startswith(("$", "{", "(", "<", "-", "tu_", "tu-", "xxx", "cambia"))
        or "getenv" in v
        or "environ" in v
        or v in ("none", "null", "true", "false")
        or "clave" in v
        or "ejemplo" in v
        or "example" in v
        or "placeholder" in v
    )


def archivos():
    """Archivos versionados del proyecto (lo que de verdad viaja al repositorio)."""

    r = subprocess.run(
        ["git", "ls-files"], capture_output=True, text=True, errors="replace"
    )
    if r.returncode == 0 and r.stdout.strip():
        for linea in r.stdout.splitlines():
            ruta = Path(linea)
            if ruta.exists() and ruta.name != ".env":
                yield ruta
        return

    for ruta in Path(".").rglob("*"):
        if any(parte in IGNORAR_CARPETAS for parte in ruta.parts) or not ruta.is_file():
            continue
        if ruta.name != ".env":
            yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        try:
            texto = ruta.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            for m in regla.finditer(linea):
                if not es_referencia(m.group(1)) and nombre_de(m) not in NOMBRES_PUBLICOS:
                    hallazgos.append(f"{ruta}:{n} valor {ocultar(m.group(1))}")
    return hallazgos


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip().startswith("#"):
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre.strip())
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def docker_salida(*args):
    r = subprocess.run(["docker", *args], capture_output=True, text=True, errors="replace")
    return r.returncode, r.stdout.strip()


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]

    _, entorno = docker_salida(
        "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen
    )
    _, historial = docker_salida(
        "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )

    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        for m in ASIGNACION.finditer(linea):
            if not es_referencia(m.group(1)) and nombre_de(m) not in NOMBRES_PUBLICOS:
                sospechosos.append(ocultar(m.group(1)))
        for m in CLAVE_GOOGLE.finditer(linea):
            sospechosos.append(ocultar(m.group()))

    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
