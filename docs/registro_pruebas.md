# Registro de pruebas de la API

Fecha: 2026-12-14
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 15 de 15 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: consulta que el material responde | POST /consulta {"pregunta": "¿qué va con signo de dólar... | 200 | 200 | PASA |
| V-02 | comprobación de salud del servicio | GET /salud | 200 | 200 | PASA |
| V-03 | documento del material del curso | GET /material/01_rubrica_ejercicio.md | 200 | 200 | PASA |
| V-04 | CA-04: veredicto de una entrega con el valor copiado a mano | POST /evaluar (archivo adjunto) | 200 | 200 | PASA |
| I-01 | falta el campo obligatorio pregunta | POST /consulta {} | 422 | 422 | PASA |
| I-02 | pregunta vacía | POST /consulta {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta hecha solo de espacios | POST /consulta {"pregunta": "     "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres, sobre el máximo | POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo equivocado (número) | POST /consulta {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | POST /consulta {"pregunta":  | 422 | 422 | PASA |
| I-07 | identificador de documento mal formado | GET /material/ABC | 422 | 422 | PASA |
| I-08 | documento con formato correcto pero inexistente | GET /material/99_no_existe.md | 404 | 404 | PASA |
| I-09 | método no permitido en una ruta existente | GET /consulta | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
| I-11 | entrega con extensión que no es .xlsx | POST /evaluar (archivo adjunto) | 422 | 422 | PASA |
