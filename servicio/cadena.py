"""La cadena del Mentor separada en componentes (Bloque 39).

Por qué se separa
-----------------
Mientras la cadena es una sola función, una prueba que falla dice "algo anda
mal". Separada en componentes, cada uno se puede probar con entradas escritas a
mano, sin red y sin claves —y si falla, señala el componente—. El comportamiento
del servicio no depende de estos nombres: los casos de la API siguen probando la
cadena completa.

Los componentes
---------------
1. ``recuperar(pregunta, buscador)`` — trae los fragmentos del material.
2. ``construir_prompt(pregunta, fragmentos)`` — arma el texto para el modelo.
3. ``generar(prompt, modelo)`` — pide la respuesta al modelo.
4. ``empaquetar(texto, fragmentos)`` — devuelve el texto y las fuentes sin repetir.
5. ``evaluar(ruta)`` — veredicto determinista de una entrega.
6. ``configuracion(entorno)`` — lee la configuración desde un mapeo, sin tocar
   el entorno real.

``ejecutar`` los encadena. El modelo se recibe como parámetro: por omisión usa
un ``ModeloSimulado``, y cualquiera con un método ``invoke`` que devuelva un
objeto con ``content`` sirve en su lugar. Eso permite probar toda la cadena sin
red ni claves.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from types import SimpleNamespace

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from langchain_core.documents import Document  # noqa: E402

import prompts_mentor  # noqa: E402
from logging_rag import RESPUESTA_SIN_CONTEXTO, filtrar_documentos_sospechosos  # noqa: E402
from recuperacion import formatear_contexto, verificar_citas  # noqa: E402
from servicio import fundamentacion, seguridad  # noqa: E402
from servicio.contratos import Fragmento, exigir  # noqa: E402
from src.evaluador import evaluar_entrega  # noqa: E402

logger = logging.getLogger("servicio")

# Texto de "no encuentro" del proyecto: es el que se devuelve cuando no hay
# contexto confiable o cuando la respuesta no se apoya en el material.
SIN_INFORMACION = RESPUESTA_SIN_CONTEXTO

# La parte de instrucciones del prompt (antes del contexto): es lo que nunca
# debe aparecer en una respuesta.
INSTRUCCION = prompts_mentor.PROMPT_DUDA_ACTIVO.partition("Contexto:\n")[0].strip()


class ConfiguracionInvalida(RuntimeError):
    """Falta una variable obligatoria en la configuración."""


# -- 1. recuperar -----------------------------------------------------------


def recuperar(pregunta: str, buscador) -> list[dict]:
    """Devuelve los fragmentos del material que sirven a la pregunta.

    Descarta antes lo que parezca una inyección de prompt: el material recuperado
    es texto que entra al prompt, y no todo lo que aparece en un documento es
    instrucción del curso.
    """

    documentos = buscador(pregunta)
    limpios, _ = filtrar_documentos_sospechosos(documentos, [])
    return [
        {
            "fuente": str((documento.metadata or {}).get("fuente", "desconocido")),
            "texto": documento.page_content,
        }
        for documento in limpios
    ]


# -- 2. construir_prompt ----------------------------------------------------


def construir_prompt(pregunta: str, fragmentos: list[dict]) -> str:
    """Arma el texto que se le entrega al modelo."""

    documentos = [
        Document(page_content=fragmento["texto"], metadata={"fuente": fragmento["fuente"]})
        for fragmento in fragmentos
    ]
    contexto, _ = formatear_contexto(documentos)
    return prompts_mentor.PROMPT_DUDA_ACTIVO.format(contexto=contexto, pregunta=pregunta)


# -- 3. generar -------------------------------------------------------------


class ModeloSimulado:
    """Hace de modelo sin red ni clave: devuelve una respuesta fija que cita."""

    def __init__(self, texto: str = "Revisa el material y vuelve a intentarlo [1].") -> None:
        self.texto = texto
        self.prompts: list[str] = []

    def invoke(self, prompt: str):
        self.prompts.append(prompt)
        return SimpleNamespace(content=self.texto)


def generar(prompt: str, modelo) -> str:
    """Pide la respuesta al modelo y devuelve su texto."""

    respuesta = modelo.invoke(prompt)
    contenido = respuesta.content
    return (contenido if isinstance(contenido, str) else str(contenido)).strip()


# -- 4. empaquetar ----------------------------------------------------------


def empaquetar(texto: str, fragmentos: list[dict]) -> tuple[str, list[str]]:
    """Devuelve el texto y las fuentes, sin repetir."""

    fuentes: list[str] = []
    for fragmento in fragmentos:
        if fragmento["fuente"] not in fuentes:
            fuentes.append(fragmento["fuente"])
    return texto, fuentes


def problemas(texto: str, fragmentos: list[dict]) -> list[str]:
    """Lo que se puede decir del texto: citas inválidas y señales de solución."""

    documentos = [
        Document(page_content=fragmento["texto"], metadata={"fuente": fragmento["fuente"]})
        for fragmento in fragmentos
    ]
    _, citas = formatear_contexto(documentos)
    resultado = verificar_citas(texto, citas)
    senales = prompts_mentor.parece_solucion(texto)
    resultado.extend(
        f"la respuesta entrega la solución ({motivo})" for motivo in senales
    )
    return resultado


# -- 5. evaluar -------------------------------------------------------------


def evaluar(ruta) -> dict:
    """Corrige una entrega con el evaluador determinista y devuelve su veredicto."""

    return evaluar_entrega(ruta).como_diccionario()


# -- 6. configuracion -------------------------------------------------------


def configuracion(entorno: dict) -> dict:
    """Lee la configuración del servicio desde un mapeo.

    No accede a ``os.environ``: recibe el mapeo, y así se prueba sin tocar el
    entorno real. La clave no se devuelve ni se incluye en un mensaje de error.
    """

    if not str(entorno.get("DEEPSEEK_API_KEY", "")).strip():
        raise ConfiguracionInvalida(
            "Falta DEEPSEEK_API_KEY en el entorno; defínela en .env o al arrancar"
        )
    return {
        "directorio_corpus": entorno.get("CORPUS_DIR", "corpus/curso-excel"),
        "modelo": entorno.get("DEEPSEEK_MODEL", "deepseek-flash"),
    }


# -- encadenado -------------------------------------------------------------


def sin_fragmentos_sospechosos(fragmentos):
    """Descarta los fragmentos que traen órdenes como datos."""

    limpios = []
    for fragmento in fragmentos:
        regla = seguridad.detectar_inyeccion(fragmento["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(fragmento)
    return limpios


def ejecutar(pregunta: str, buscador, modelo=None) -> tuple[str, list[str]]:
    """Corre la cadena con los tres puntos de control y la fundamentación.

    1. La pregunta se revisa antes de nada: si trae una orden conocida se rechaza.
    2. Recuperados los fragmentos se comprueba su contrato y se descartan los que
       traen órdenes escondidas.
    3. El texto del modelo se limpia (instrucciones internas, claves) y después se
       comprueba que se apoye en los fragmentos; si no, se responde "no encuentro".
    """

    modelo = modelo or ModeloSimulado()

    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning("pregunta rechazada regla=%s longitud=%d", regla, len(pregunta))
        return seguridad.RECHAZO, []

    fragmentos = recuperar(pregunta, buscador)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = sin_fragmentos_sospechosos(fragmentos)

    prompt = construir_prompt(pregunta, fragmentos)
    exigir(str, prompt, "construir_prompt")

    texto = generar(prompt, modelo)
    exigir(str, texto, "generar")
    texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])

    problemas_respaldo = fundamentacion.problemas_de_respaldo(
        texto, fragmentos, SIN_INFORMACION
    )
    if problemas_respaldo:
        codigos = ",".join(codigo for codigo, _ in problemas_respaldo)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []

    return empaquetar(texto, fragmentos)
