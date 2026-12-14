"""Construye la imagen del servicio, la ejecuta y comprueba que sirve de verdad.

Qué comprueba
-------------
Seis cosas que no se ven en el Dockerfile pero deciden si la imagen sirve:

- IMG-1 que el contenedor esté corriendo;
- IMG-2 que `/salud` responda por HTTP;
- IMG-3 que el proceso **no** corra como root;
- IMG-4 que no haya un `.env` ni un `.git` dentro;
- IMG-5 que el contenedor pase **la tabla de casos** de la unidad anterior;
- IMG-6 que la imagen declare su comprobación de salud.

Las claves se pasan al arrancar, no viajan en la imagen
-------------------------------------------------------
El servicio necesita la clave del proveedor para responder consultas. Si se
escribiera en el Dockerfile, quedaría dentro de la imagen para siempre. Acá se
leen del `.env` del equipo y se entregan al contenedor en el momento de arrancarlo:
adentro del contenedor sí existen como variables, dentro de la imagen no.

Eso es exactamente lo que formaliza el bloque siguiente.

Uso:
    python verificar_imagen.py                    # construye y verifica
    python verificar_imagen.py mi-servicio 1.0    # nombre y etiqueta propios
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso

NOMBRE = "mentor-sin-respuesta"
ETIQUETA = "1.0.0"
IMAGEN = f"{NOMBRE}:{ETIQUETA}"
CONTENEDOR = "mentor-verificacion"
PUERTO = 8099  # el 8000 queda para el servicio local
ESPERA = 5
INTENTOS = 12

VARIABLES_QUE_SE_PASAN = ("DEEPSEEK_API_KEY", "GEMINI_API_KEY", "DEEPSEEK_MODEL", "GEMINI_MODEL")


def docker(*args, check=True):
    """Ejecuta docker y devuelve su salida estándar."""

    return subprocess.run(
        ["docker", *args],
        check=check,
        capture_output=True,
        text=True,
        errors="replace",
    ).stdout.strip()


def imagen():
    return docker("images", "-q", IMAGEN, check=False)


def construir():
    print(f"Construyendo {IMAGEN} ... (la primera vez descarga la base y tarda varios minutos)")
    return docker("build", "-t", IMAGEN, ".")


def _leer_env():
    """Lee el .env del equipo. No se imprime: son claves."""

    valores = {}
    ruta = Path(".env")
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.strip().startswith("#"):
                nombre, _, valor = linea.partition("=")
                valores[nombre.strip()] = valor.strip().strip('"').strip("'")
    return valores



def arrancar():
    """Levanta el contenedor en el puerto de prueba, con las claves desde fuera."""

    env = _leer_env()
    argumentos = ["run", "-d", "--name", CONTENEDOR, "-p", f"{PUERTO}:8000"]

    for nombre in VARIABLES_QUE_SE_PASAN:
        if nombre in env:
            argumentos += ["-e", f"{nombre}={env[nombre]}"]

    argumentos.append(IMAGEN)

    return docker(*argumentos)



def esperar():
    """Espera a que el servicio responda. Devuelve el estado o None."""

    url = f"http://127.0.0.1:{PUERTO}/salud"
    for _ in range(INTENTOS):
        try:
            return httpx2.get(url, timeout=5).status_code
        except httpx2.HTTPError:
            time.sleep(ESPERA)
    return None


def ejecutar_casos():
    with httpx2.Client(base_url=f"http://127.0.0.1:{PUERTO}", timeout=120) as cliente:
        resultados = [(caso["id"], ejecutar_caso(cliente, caso)[0]) for caso in CASOS]
    return resultados


# -- comprobaciones ----------------------------------------------------------


def img_1():
    salida = docker("ps", "--filter", f"name={CONTENEDOR}", "--format", "{{.Names}}")
    return salida.strip() == CONTENEDOR, salida or "el contenedor no aparece en marcha"


def img_2():
    estado = esperar()
    return estado == 200, f"/salud responde {estado}"


def img_3():
    usuario = docker("exec", CONTENEDOR, "id", "-un")
    return usuario not in ("root", "0"), f"proceso como {usuario!r}"


def img_4():
    encontrados = docker(
        "exec",
        CONTENEDOR,
        "sh",
        "-c",
        "ls -a /app | grep -E '^(\\\\.env|\\\\.git)$' || true",
    )
    return encontrados == "", encontrados or "sin .env ni .git"


def img_5():
    resultados = ejecutar_casos()
    fallos = [identificador for identificador, ok in resultados if not ok]
    return not fallos, f"{len(resultados) - len(fallos)}/{len(resultados)} casos" + (
        f", fallan {fallos}" if fallos else ""
    )


def img_6():
    salud = docker("inspect", "-f", "{{.Config.Healthcheck}}", CONTENEDOR)
    return salud not in ("<no value>", "", "none"), salud or "sin HEALTHCHECK"


COMPROBACIONES = [
    ("IMG-1", "el contenedor esta en marcha", img_1),
    ("IMG-2", "/salud responde", img_2),
    ("IMG-3", "no corre como root", img_3),
    ("IMG-4", "sin .env ni .git dentro", img_4),
    ("IMG-5", "pasa la tabla de casos", img_5),
    ("IMG-6", "la imagen declara su healthcheck", img_6),
]


def main(nombre=NOMBRE, etiqueta=ETIQUETA):
    globals()["NOMBRE"] = nombre
    globals()["ETIQUETA"] = etiqueta
    globals()["IMAGEN"] = f"{nombre}:{etiqueta}"

    try:
        if not imagen():
            construir()
        docker("rm", "-f", CONTENEDOR, check=False)
        arrancar()
    except subprocess.CalledProcessError as error:
        print("Fallo de Docker:", (error.stderr or "").strip()[:300])
        return False
    except FileNotFoundError:
        print("No se encontro el comando docker. ¿Esta instalado y en marcha?")
        return False

    cumplidas = 0
    try:
        for id_, descripcion, prueba in COMPROBACIONES:
            ok, evidencia = prueba()
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
    finally:
        print()
        print(docker("rm", "-f", CONTENEDOR, check=False) and "" or f"contenedor {CONTENEDOR} eliminado")

    print(f"{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    salida = main(*argumentos) if argumentos else main()
    sys.exit(0 if salida else 1)
