"""Interfaz del Mentor: dos pantallas y ninguna lógica de negocio.

Por qué la interfaz no sabe nada del modelo
-------------------------------------------
Todo pasa por la API (`/consulta` y `/evaluar`). La interfaz no tiene claves, no
abre el índice y no arma prompts: si mañana la API se expone a otro cliente, esta
pantalla no es más que uno de los clientes posibles.

Por qué la dirección de la API es el nombre del servicio
--------------------------------------------------------
Dentro de la red de Compose, `localhost` es el contenedor de la interfaz misma.
La dirección correcta es `http://api:8000`, el nombre del servicio, y se recibe
por variable de entorno.

La aprobación humana
--------------------
La casilla "Aprobar retroalimentación" es la relatora decidiendo antes de que el
texto llegue al alumno. Sin ella, la API devuelve el veredicto con `aprobada:
false` y no entrega la retroalimentación como definitiva.
"""

from __future__ import annotations

import os

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://api:8000")
TIEMPO_ESPERA = 180  # segundos: una consulta real tarda entre 15 y 30 s

st.set_page_config(page_title="Mentor del curso", page_icon="🎓", layout="centered")

st.title("Mentor del curso de Excel")
st.caption(
    "Responde solo con el material del curso, te guía sin darte la solución y "
    "revisa tu entrega con la rúbrica. **No pone notas**: eso lo hace la relatora."
)


def _consultar_api(metodo: str, ruta: str, **opciones) -> dict | None:
    """Llama a la API y devuelve el JSON, o muestra el error y devuelve ``None``.

    El error se muestra tal como lo entrega la API (`codigo` + `mensaje`), sin
    reescribirlo: si la interfaz inventara su propio mensaje, el diagnóstico se
    perdería en el camino.
    """

    try:
        respuesta = requests.request(
            metodo, f"{API_URL}{ruta}", timeout=TIEMPO_ESPERA, **opciones
        )
    except requests.RequestException as error:
        st.error(
            f"No pude hablar con el servicio en {API_URL}. "
            f"¿Está levantado? Detalle: {type(error).__name__}"
        )
        return None

    if respuesta.status_code >= 400:
        try:
            cuerpo = respuesta.json()
        except ValueError:
            cuerpo = {"codigo": "respuesta_ilegible", "mensaje": respuesta.text[:200]}
        st.error(f"**{cuerpo.get('codigo', 'error')}** — {cuerpo.get('mensaje', '')}")
        return None

    return respuesta.json()


with st.sidebar:
    st.subheader("Estado del servicio")
    if st.button("Verificar", use_container_width=True):
        datos = _consultar_api("GET", "/salud")
        if datos:
            st.success(f"API en línea · versión {datos.get('version', '?')}")
            st.json(datos, expanded=False)
    st.caption(
        "La revisión automática es una ayuda para la relatora, no un reemplazo. "
        "Ninguna entrega de alumno se guarda en el servidor."
    )

pestana_duda, pestana_entrega = st.tabs(["Preguntar una duda", "Revisar mi entrega"])

# ---------------------------------------------------------------------------
# Pestaña 1 — duda
# ---------------------------------------------------------------------------

with pestana_duda:
    st.subheader("¿Qué no te calza del ejercicio?")
    st.caption(
        "Pregunta por el concepto, no por la respuesta: el mentor no te va a "
        "entregar la fórmula, pero sí te dice qué revisar."
    )

    with st.form("formulario_duda"):
        pregunta = st.text_area(
            "Tu pregunta",
            placeholder="¿En qué parte de la función va el nombre del vendedor?",
            height=100,
        )
        enviar = st.form_submit_button("Preguntar", type="primary")

    if enviar:
        if len(pregunta.strip()) < 3:
            st.warning("Escribe una pregunta un poco más larga.")
        else:
            with st.spinner("Buscando en el material del curso…"):
                datos = _consultar_api("POST", "/consulta", json={"pregunta": pregunta})
            if datos:
                st.markdown("### Respuesta")
                st.write(datos["respuesta"])

                if datos.get("citas"):
                    with st.expander("De dónde sale (material del curso)"):
                        for cita in datos["citas"]:
                            st.markdown(f"- `[{cita['numero']}]` **{cita['archivo']}**")

                if datos.get("entregado_con_solucion"):
                    st.warning(
                        "Esta respuesta entregó la solución y no debería: quedó "
                        "registrada en la traza para revisarla."
                    )
                for problema in datos.get("problemas", []):
                    st.caption(f"⚠️ {problema}")

                st.caption(f"trazabilidad: `{datos.get('trace_id')}`")

# ---------------------------------------------------------------------------
# Pestaña 2 — entrega
# ---------------------------------------------------------------------------

with pestana_entrega:
    st.subheader("Sube tu entrega del ejercicio de ventas")
    st.caption(
        "El archivo se revisa en el momento y no queda guardado. Si no tienes una "
        "entrega a mano, usa una de las diez de práctica del curso."
    )

    archivo = st.file_uploader("Archivo .xlsx", type=["xlsx"])
    aprobar = st.checkbox(
        "Aprobar la retroalimentación (lo hace la relatora)",
        help="Sin aprobación, la API devuelve el veredicto pero no entrega la "
        "retroalimentación como definitiva.",
    )

    if archivo is not None and st.button("Revisar entrega", type="primary"):
        ruta = "/evaluar" + ("?aprobada=true" if aprobar else "")
        with st.spinner("Revisando fórmulas, valores y referencias…"):
            datos = _consultar_api(
                "POST",
                ruta,
                files={
                    "archivo": (
                        archivo.name,
                        archivo.getvalue(),
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                },
            )

        if datos:
            st.markdown("### Resultado")
            st.info(datos["explicacion"])

            criterios = datos["criterios"]
            etiquetas = {
                "1_formula": "Hay una fórmula que calcula el resultado",
                "2_valor": "El valor coincide con la corrección manual",
                "3_referencia": "Las referencias apuntan al rango correcto",
            }
            for clave, etiqueta in etiquetas.items():
                if criterios.get(clave):
                    st.success(f"✅ {etiqueta}")
                else:
                    st.error(f"❌ {etiqueta}")

            st.markdown("### Retroalimentación")
            st.write(datos["retroalimentacion"])
            if not datos.get("aprobada"):
                st.info(
                    "La retroalimentación está **pendiente de aprobación** de la "
                    "relatora: marca la casilla y vuelve a revisar para obtenerla."
                )

            st.divider()
            st.caption(
                "**La nota la pone la relatora.** Este sistema entrega evidencia y "
                f"retroalimentación · trazabilidad: `{datos.get('trace_id')}`"
            )
