# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-14 17:29:14 |
| Commit del código | 767c0ab (sin cambios) |
| Python | 3.12.10 |
| Imágenes | mentor-sin-respuesta-api:1.0.0 (healthy), interfaz (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor mentor-sin-respuesta-interfaz:1.0.0 (Streamlit) |
| API | real | contenedor mentor-sin-respuesta-api:1.0.0 (FastAPI) |
| Recuperación | real | Chroma sobre corpus/curso-excel (4 documentos del curso) |
| Modelo | real | DeepSeek (DEEPSEEK_MODEL=deepseek-flash) |
| Embeddings | real | Gemini (models/gemini-embedding-001) |
| Datos de evaluación | simulado | entrega sintética tests/fixtures/entrega_pegada_a_mano.xlsx |

## Resultados

- Escenarios: 12 de 12 cumplidos (por la API).
- Pruebas automáticas: 554 pasan, 0 fallan.
- Ajustes: 6 iteraciones, 6 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | compuesta | pasa |
| E-07 | fuera de alcance | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | error esperado | pasa |
| E-10 | error esperado | pasa |
| E-11 | control | pasa |
| E-12 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

- Las respuestas tardan entre 1,2 y 9 segundos: la primera consulta es la más lenta
  porque construye el índice dentro del contenedor, y las siguientes reutilizan el
  volumen. La consulta de fuera de alcance tarda mucho menos (frase fija, sin citas).
- Después del prompt V2, las dos preguntas fuera de alcance responden exactamente la
  frase fija. Antes del ajuste el modelo reconocía que no sabía, pero con palabras
  distintas en cada corrida, y la ejecución no era repetible.
- Las expectativas de contenido que dependían de una palabra libre (`$`, `SUMA`,
  `fórmula`) resultaron frágiles: el modelo respondía bien y aun así la expectativa
  fallaba. Se pasaron a la cita del archivo, que la regla 1 del prompt garantiza.
- La imagen de la interfaz se levanta en 27 s y queda healthy antes que la API.

## Qué no se probó

- La calidad pedagógica: que la explicación ayude a aprender no lo mide ningún
  escenario; los escenarios verifican estado, citas y una frase fija.
- La interfaz Streamlit se probó por su chequeo de salud y por el uso manual; los
  escenarios corren contra la API, no contra la pantalla.
- Un curso distinto del de Excel: el corpus y la entrega de práctica son del módulo 3
  del curso de Excel. El sistema no se probó con otro material ni con entregas reales
  de alumnos (por gobernanza, no se usan).
- El modelo real tampoco se probó en su versión de chat distinta de la configurada
  (`deepseek-flash`), ni con la clave de un tercero.

## Siguiente paso

Agregar un segundo material al corpus (un curso corto de otro tema, en PDF convertido
a Markdown) y repetir los escenarios de fuera de alcance, para comprobar que el mentor
sigue diciendo que no sabe cuando la pregunta no está cubierta por el material del
curso.


