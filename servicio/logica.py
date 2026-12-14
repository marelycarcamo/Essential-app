"""Lógica del servicio: la capa que decide, sin saber nada de HTTP.

Qué hace y qué no
-----------------
Acá viven las dos operaciones del Mentor: responder una duda guiando y corregir una
entrega con la rúbrica. Este módulo **no** conoce FastAPI, no lee peticiones HTTP y
no arma respuestas de red; devuelve diccionarios tipados por ``servicio.modelos``.

La separación no es decorativa: es lo que permite probar las dos operaciones
completas —con sus fallas, sus citas y su costo— sin levantar un servidor ni tocar
la red. Las pruebas de la capa HTTP prueban el transporte; las de esta capa prueban
el comportamiento.

Por qué el buscador y el modelo se inyectan
-------------------------------------------
El servicio recibe un ``buscador`` (función que va de pregunta a fragmentos) y un
``modelo`` (objeto con ``invoke``). En producción son Chroma y DeepSeek; en las
pruebas son un buscador de mentira y un modelo doble. Si el servicio construyera
sus dependencias por dentro, la única prueba posible sería la que llama al
proveedor real, y esa no corre en cada push ni con la cuota agotada.

El caso de la evaluación: el veredicto no depende del modelo
------------------------------------------------------------
``evaluar_entrega`` corre primero el evaluador determinista sobre el archivo y solo
después pide al modelo que redacte. Si el modelo falla o alucina, el veredicto ya
está calculado y se conserva: la retroalimentación puede salir degradada, pero la
corrección del ejercicio no cambia. Es lo contrario de pedirle al modelo que
"corrija la entrega", que sería imposible de auditar.
"""

from __future__ import annotations

import logging
import sys
import tempfile
from pathlib import Path
from typing import Callable

# La raíz del proyecto al path: los módulos heredados del Gate 2 (recuperación,
# logging, prompts) viven en la raíz y no dentro de un paquete. Se resuelve acá,
# una sola vez, en vez de repetir el truco en cada módulo del servicio. Si el
# proyecto creciera, el paso siguiente sería empaquetar esos módulos; queda anotado
# como deuda consciente, no como sorpresa.
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from langchain_core.documents import Document  # noqa: E402

import prompts_mentor  # noqa: E402
from logging_rag import (  # noqa: E402
    RESPUESTA_SIN_CONTEXTO,
    evento,
    filtrar_documentos_sospechosos,
    huella,
    nuevo_trace_id,
    registrar_consumo,
    trace_id_var,
)
from recuperacion import formatear_contexto, verificar_citas  # noqa: E402
from servicio import fundamentacion, seguridad  # noqa: E402
from src.costos import calcular_costo  # noqa: E402
from src.evaluador import ErrorEntrega, evaluar_entrega, resumir_para_prompt  # noqa: E402

logger = logging.getLogger(__name__)

VERSION = "1.0.0"

# La parte de instrucciones del prompt: es lo que nunca debe aparecer en una
# respuesta. Se calcula una vez desde el prompt activo.
INSTRUCCION = prompts_mentor.PROMPT_DUDA_ACTIVO.partition("Contexto:\n")[0].strip()

# Reglas de lo que se acepta como entrega. Viven acá y no en la capa HTTP porque
# son del dominio: una segunda ruta que reciba entregas tiene que aplicar la misma
# regla, y copiada en dos lugares se desincroniza.
TAMANO_MAXIMO_ENTREGA = 2 * 1024 * 1024  # 2 MB
EXTENSION_VALIDA = ".xlsx"

# Consulta con la que se buscan los fragmentos de la rúbrica al redactar una
# retroalimentación. Es fija a propósito: la retroalimentación se apoya en la
# rúbrica del curso, no en lo que dijo el alumno, así que no depende de la entrega.
CONSULTA_RUBRICA = "rubrica de correccion del ejercicio criterios formula valor referencia"
K_RUBRICA = 2


class ErrorMentor(RuntimeError):
    """Falla del servicio con un mensaje pensado para quien lo lee."""


class ErrorEntrada(ErrorMentor, ValueError):
    """La petición es válida como formato pero no como contenido."""


class ErrorNoEncontrado(ErrorMentor, LookupError):
    """El recurso pedido tiene formato correcto pero no existe."""


class ErrorProveedor(ErrorMentor):
    """El proveedor del modelo no respondió o respondió mal."""


Buscador = Callable[[str], list[Document]]


class ServicioMentor:
    """Las dos operaciones del Mentor sobre un buscador y un modelo ya resueltos."""

    def __init__(
        self,
        buscador: Buscador,
        modelo,
        nombre_modelo: str = "deepseek-flash",
        evaluador: Callable = evaluar_entrega,
    ) -> None:
        self.buscador = buscador
        self.modelo = modelo
        self.nombre_modelo = nombre_modelo
        self.evaluador = evaluador

    # -- utilidades internas ------------------------------------------------

    def _invocar(self, prompt: str, auditoria: list[dict]) -> tuple[str, float | None]:
        """Llama al modelo, registra el consumo y devuelve texto y costo.

        Un fallo del proveedor se traduce a ``ErrorProveedor`` y no se propaga
        como error genérico: quien llama decide si eso es un 503 (servicio no
        disponible) o una respuesta degradada, y para decidirlo necesita saber que
        la falla fue del proveedor y no del código propio.
        """

        try:
            respuesta = self.modelo.invoke(prompt)
        except Exception as error:  # se envuelve para no perder el tipo de origen
            evento(auditoria, "fallo_proveedor", tipo=type(error).__name__)
            raise ErrorProveedor(
                f"El proveedor del modelo falló ({type(error).__name__}). "
                "Reintenta en unos segundos."
            ) from error

        consumo = registrar_consumo(respuesta, auditoria)
        texto = (
            respuesta.content
            if isinstance(respuesta.content, str)
            else str(respuesta.content)
        )
        return texto.strip(), _costo_de(consumo)

    def _contexto_limpio(
        self, pregunta: str, auditoria: list[dict]
    ) -> tuple[str, dict[int, str], bool, list[dict]]:
        """Recupera, filtra inyecciones y formatea el contexto con sus citas.

        Returns:
            El contexto numerado, el mapa de citas, si quedó contexto confiable
            y los fragmentos limpios (para la comprobación de fundamentación).
        """

        documentos = self.buscador(pregunta)
        evento(auditoria, "documentos_recuperados", n=len(documentos))
        limpios, descartados = filtrar_documentos_sospechosos(documentos, auditoria)
        if descartados:
            logger.warning("descartados %d fragmentos por inyección", len(descartados))
        seguros = []
        for documento in limpios:
            regla = seguridad.detectar_inyeccion(documento.page_content)
            if regla:
                logger.warning("fragmento descartado regla=%s", regla)
                evento(auditoria, "fragmento_descartado_seguridad", regla=regla)
            else:
                seguros.append(documento)
        limpios = seguros
        if not limpios:
            return "", {}, False, []
        contexto, citas = formatear_contexto(limpios)
        fragmentos = [
            {
                "fuente": (documento.metadata or {}).get("fuente", "desconocido"),
                "texto": documento.page_content,
            }
            for documento in limpios
        ]
        return contexto, citas, True, fragmentos

    # -- operación 1: dudas -------------------------------------------------

    def responder_duda(self, pregunta: str) -> dict:
        """Responde una duda citando el material y sin entregar la solución."""

        token = trace_id_var.set(nuevo_trace_id())
        auditoria: list[dict] = []
        try:
            evento(
                auditoria,
                "duda_recibida",
                pregunta_len=len(pregunta),
                pregunta_huella=huella(pregunta),
            )

            regla = seguridad.detectar_inyeccion(pregunta)
            if regla:
                logger.warning("pregunta rechazada regla=%s longitud=%d", regla, len(pregunta))
                evento(auditoria, "pregunta_rechazada", regla=regla)
                return {
                    "respuesta": seguridad.RECHAZO,
                    "citas": [],
                    "problemas": [],
                    "entregado_con_solucion": False,
                    "trace_id": trace_id_var.get(),
                    "huella_prompt": prompts_mentor.huella_prompt(
                        prompts_mentor.PROMPT_DUDA_ACTIVO
                    ),
                    "modelo": self.nombre_modelo,
                    "costo_usd": None,
                    "auditoria": auditoria,
                }

            contexto, citas, hay_contexto, fragmentos = self._contexto_limpio(pregunta, auditoria)

            if not hay_contexto:
                return {
                    "respuesta": RESPUESTA_SIN_CONTEXTO,
                    "citas": [],
                    "problemas": ["sin contexto confiable para responder"],
                    "entregado_con_solucion": False,
                    "trace_id": trace_id_var.get(),
                    "huella_prompt": prompts_mentor.huella_prompt(
                        prompts_mentor.PROMPT_DUDA_ACTIVO
                    ),
                    "modelo": self.nombre_modelo,
                    "costo_usd": None,
                    "auditoria": auditoria,
                }

            prompt = prompts_mentor.PROMPT_DUDA_ACTIVO.format(
                contexto=contexto, pregunta=pregunta
            )
            texto, costo = self._invocar(prompt, auditoria)
            texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])

            problemas_respaldo = fundamentacion.problemas_de_respaldo(
                texto, fragmentos, RESPUESTA_SIN_CONTEXTO
            )
            if problemas_respaldo:
                codigos = ",".join(codigo for codigo, _ in problemas_respaldo)
                logger.warning("respuesta sin respaldo codigos=%s", codigos)
                evento(auditoria, "respuesta_sin_respaldo", codigos=codigos)
                return {
                    "respuesta": RESPUESTA_SIN_CONTEXTO,
                    "citas": [],
                    "problemas": [f"respuesta sin respaldo ({c})" for c, _ in problemas_respaldo],
                    "entregado_con_solucion": False,
                    "trace_id": trace_id_var.get(),
                    "huella_prompt": prompts_mentor.huella_prompt(
                        prompts_mentor.PROMPT_DUDA_ACTIVO
                    ),
                    "modelo": self.nombre_modelo,
                    "costo_usd": costo,
                    "auditoria": auditoria,
                }

            problemas = verificar_citas(texto, citas)
            senales = prompts_mentor.parece_solucion(texto)
            if senales:
                # No se bloquea la respuesta: informar es el criterio heredado del
                # Gate 2. Queda en la traza y en la respuesta para que el incidente
                # se pueda revisar después.
                evento(auditoria, "respuesta_entrega_solucion", senales=len(senales))
                problemas.extend(f"la respuesta entrega la solución ({motivo})" for motivo in senales)

            return {
                "respuesta": texto,
                "citas": [
                    {"numero": numero, "archivo": archivo} for numero, archivo in citas.items()
                ],
                "problemas": problemas,
                "entregado_con_solucion": bool(senales),
                "trace_id": trace_id_var.get(),
                "huella_prompt": prompts_mentor.huella_prompt(
                    prompts_mentor.PROMPT_DUDA_ACTIVO
                ),
                "modelo": self.nombre_modelo,
                "costo_usd": costo,
                "auditoria": auditoria,
            }
        finally:
            trace_id_var.reset(token)

    # -- operación 2: evaluar una entrega -----------------------------------

    def evaluar_archivo(self, ruta: str | Path, aprobada: bool = False) -> dict:
        """Corrige una entrega con la rúbrica y redacta la retroalimentación.

        El veredicto sale del evaluador determinista; el modelo solo lo explica.
        """

        token = trace_id_var.set(nuevo_trace_id())
        auditoria: list[dict] = []
        try:
            nombre = Path(ruta).name
            evento(auditoria, "evaluacion_recibida", archivo=nombre)

            try:
                veredicto = self.evaluador(ruta)
            except ErrorEntrega as error:
                evento(auditoria, "entrega_invalida", motivo=str(error))
                raise ErrorEntrada(str(error)) from error

            evento(
                auditoria,
                "veredicto_calculado",
                diagnostico=veredicto.diagnostico,
                criterios=veredicto.como_diccionario()["criterios"],
            )

            if not aprobada:
                # Supervisión humana: sin aprobación no se gasta una llamada al
                # modelo ni se entrega una retroalimentación que parezca final. El
                # veredicto ya está calculado y se devuelve igual: lo que falta es
                # la firma de la relatora, no el diagnóstico.
                evento(auditoria, "retroalimentacion_pendiente_de_aprobacion")
                return {
                    "archivo": veredicto.archivo,
                    "diagnostico": veredicto.diagnostico,
                    "explicacion": veredicto.como_diccionario()["explicacion"],
                    "criterios": veredicto.como_diccionario()["criterios"],
                    "retroalimentacion": (
                        "Pendiente de aprobación de la relatora. El veredicto ya está "
                        "calculado; la retroalimentación se entrega cuando se apruebe."
                    ),
                    "aprobada": False,
                    "trace_id": trace_id_var.get(),
                    "huella_prompt": prompts_mentor.huella_prompt(
                        prompts_mentor.PROMPT_RETRO_ACTIVO
                    ),
                    "modelo": self.nombre_modelo,
                    "costo_usd": None,
                    "auditoria": auditoria,
                }

            contexto, citas, hay_contexto, _ = self._contexto_limpio(CONSULTA_RUBRICA, auditoria)
            if not hay_contexto:
                # Sin rúbrica recuperable no se inventa la cita: se entrega el
                # veredicto sin retroalimentación y se dice por qué.
                return {
                    "archivo": veredicto.archivo,
                    "diagnostico": veredicto.diagnostico,
                    "explicacion": veredicto.como_diccionario()["explicacion"],
                    "criterios": veredicto.como_diccionario()["criterios"],
                    "retroalimentacion": (
                        "No se pudo redactar la retroalimentación: no hay fragmentos "
                        "confiables de la rúbrica en el índice. El veredicto se calculó igual."
                    ),
                    "aprobada": False,
                    "trace_id": trace_id_var.get(),
                    "huella_prompt": prompts_mentor.huella_prompt(
                        prompts_mentor.PROMPT_RETRO_ACTIVO
                    ),
                    "modelo": self.nombre_modelo,
                    "costo_usd": None,
                    "auditoria": auditoria,
                }

            prompt = prompts_mentor.PROMPT_RETRO_ACTIVO.format(
                contexto=contexto, veredicto=resumir_para_prompt(veredicto)
            )
            texto, costo = self._invocar(prompt, auditoria)

            return {
                "archivo": veredicto.archivo,
                "diagnostico": veredicto.diagnostico,
                "explicacion": veredicto.como_diccionario()["explicacion"],
                "criterios": veredicto.como_diccionario()["criterios"],
                "retroalimentacion": texto,
                "aprobada": True,
                "trace_id": trace_id_var.get(),
                "huella_prompt": prompts_mentor.huella_prompt(
                    prompts_mentor.PROMPT_RETRO_ACTIVO
                ),
                "modelo": self.nombre_modelo,
                "costo_usd": costo,
                "auditoria": auditoria,
            }
        finally:
            trace_id_var.reset(token)


    # -- operación 2b: entrega que llega por HTTP ---------------------------

    def evaluar_entrega_subida(
        self, nombre: str | None, contenido: bytes, aprobada: bool = False
    ) -> dict:
        """Valida el archivo que llegó por HTTP y evalúa la entrega.

        Por qué la validación vive acá y no en el endpoint: qué archivo se acepta
        es una regla del dominio, no del transporte. En el endpoint quedaría
        enterrada en tres ``if`` que cualquier ruta nueva tendría que repetir.

        El archivo se escribe en un directorio temporal que se borra al salir: la
        entrega de un alumno no se queda en el servidor. Es la regla de gobernanza
        aplicada al código, no solo al repositorio.
        """

        nombre_limpio = Path(nombre or "").name
        if Path(nombre_limpio).suffix.lower() != EXTENSION_VALIDA:
            raise ErrorEntrada(
                f"La entrega debe ser un archivo {EXTENSION_VALIDA}, "
                f"no {Path(nombre_limpio).suffix!r}"
            )
        if len(contenido) > TAMANO_MAXIMO_ENTREGA:
            raise ErrorEntrada(
                f"La entrega supera el máximo de {TAMANO_MAXIMO_ENTREGA // (1024 * 1024)} MB"
            )
        if not contenido:
            raise ErrorEntrada("La entrega llegó vacía")

        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / nombre_limpio
            ruta.write_bytes(contenido)
            return self.evaluar_archivo(ruta, aprobada=aprobada)


def _costo_de(consumo: dict) -> float | None:
    """Traduce el consumo registrado a dólares, tolerando que el proveedor no informe.

    ``calcular_costo`` espera el bloque ``usage`` del proveedor. LangChain entrega
    los mismos datos como ``usage_metadata``, así que se arma la equivalencia acá en
    vez de duplicar la tabla de tarifas.
    """

    entrada = consumo.get("input_tokens")
    salida = consumo.get("output_tokens")
    if entrada is None and salida is None:
        return None

    datos = {
        "usage": {
            "prompt_tokens": entrada or 0,
            "completion_tokens": salida or 0,
        }
    }
    try:
        return calcular_costo(datos)
    except ValueError:
        # Modelo sin tarifas registradas: se informa ``None`` en vez de un monto
        # inventado. Un costo falso es peor que un costo desconocido.
        logger.warning("modelo sin tarifas registradas: no se informa costo")
        return None
