# Ficha de Diseño Funcional

## 1. Problema de negocio

Una persona adulta que toma un curso corto de capacitación abandona antes de terminarlo porque no sabe si va bien: la clase avanza, se practica pocos minutos y nadie le dice qué le falta. En un curso de 25 participantes, quien enseña corrige las tareas a mano y no alcanza a dar retroalimentación el mismo día; se estima que cada corrección toma entre 8 y 12 minutos, o sea más de cuatro horas por tarea. Además, cuando la persona busca ayuda por su cuenta, recibe el ejercicio resuelto y deja de practicar justo lo que necesita aprender. Se espera que cada participante obtenga orientación con la fuente del curso y retroalimentación de su tarea el mismo día, sin que le entreguen la solución.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El participante envía una pregunta de texto y recibe una respuesta que cita el documento del curso del que sale.
- RF-02: La respuesta no entrega la fórmula ni el resultado del ejercicio, y cuando igual los incluye queda registrado en la traza.
- RF-03: El participante sube el archivo de su ejercicio y recibe, por cada criterio de la rúbrica, si se cumple y qué revisar.
- RF-04: La relatora aprueba o rechaza la retroalimentación antes de que llegue al participante.
- RF-05: El sistema entrega un resumen del curso adaptado al nivel declarado por el participante.
- RF-06: La interfaz muestra el historial de conversaciones de cada participante.
- RF-07: El sistema se conecta al aula virtual de la institución para inscribir y calificar.

### Requerimientos no funcionales

- RNF-01: El endpoint de consulta responde en menos de 30 segundos en al menos 9 de las 10 consultas del conjunto de prueba.
- RNF-02: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto completo de la pregunta ni de la entrega: solo longitudes y conteos.
- RNF-03: El servicio levanta desde cero con docker compose, siguiendo el README, en menos de 10 minutos.
- RNF-04: El veredicto de corrección coincide con la corrección manual en al menos 8 de las 10 entregas de prueba.

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05
Fuera de alcance: RF-06 (no hay autenticación ni historial de usuarios en el alcance), RF-07 (requiere sistemas y datos reales de la institución)

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura.png

- Modelo: deepseek-flash mediante API, con la clave en el archivo .env.
- Vector store: Chroma persistido en la carpeta vectorstore/.
- Orquestación: recuperación, filtro de inyección, guarda de no dar la respuesta y veredicto determinista antes de redactar.
- Exposición: Servicio FastAPI en tres capas, con una interfaz Streamlit como cliente.
- Empaquetado: Contenedor Docker con la API y la interfaz, e índice montado como volumen.

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos

[PENDIENTE: se completa en el Bloque 34]
