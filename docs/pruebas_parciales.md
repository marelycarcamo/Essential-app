# Plan de pruebas parciales

Cada fila es un componente de `servicio/cadena.py`. Las pruebas viven en
`tests/parciales/` y no usan red, claves ni Docker: los dobles son entradas
escritas a mano y el modelo simulado.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta y buscador | lista de {fuente, texto} | buscador escrito a mano | tests/parciales/test_recuperar.py | rename `texto` a `contenido` | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | `contexto=contexto` → `contexto=""` | sí |
| generar | prompt y modelo | texto de la respuesta | modelo de respuesta fija | tests/parciales/test_modelo.py | `return texto` → `return ""` | sí |
| empaquetar | texto y fragmentos | pareja (texto, fuentes sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | `if fragmento["fuente"] not in fuentes:` → `if True:` | sí |
| evaluar | ruta de la entrega | diccionario del veredicto | fixture .xlsx del curso | tests/parciales/test_evaluar.py | `return evaluar_entrega(ruta).como_diccionario()` → `return {}` | sí |
| configuracion | mapeo de entorno | diccionario con corpus y modelo | diccionario escrito a mano | tests/parciales/test_config.py | `if not ...` → `if False:` | sí |

Los comandos para volver a comprobar cada defecto están en el paso 3 de la
actividad (bloque 39), con `verificar_defectos.py`.
