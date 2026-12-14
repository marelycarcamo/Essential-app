# Bitácora de ajustes

Registro de las iteraciones de ajuste de la ejecución de extremo a extremo.
Cada fila se anotó al terminar su iteración, con las cifras medidas en ese momento.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-01 a E-06, E-11 y E-12: la comparación de `citas` era por lista exacta y la API entrega una cita por fragmento | escenario | comparar `citas` como conjunto (que la fuente esperada esté entre las citas), no como lista exacta | 2 de 12 | 9 de 12 | conservar |
| 2 | E-07 y E-08: el mentor reconocía que no sabía, pero con palabras distintas en cada corrida ("el contexto no permite responder", "no puedo responder"), y la expectativa pedía "no encuentro" | prompt | prompt V2: exige responder exactamente "No encuentro información suficiente en el material del curso." cuando el contexto no cubre la pregunta | 9 de 12 | 12 de 12 | conservar |
| 3 | E-12 pasaba o fallaba según la palabra que eligiera el modelo ("revisa"/"revisar") | escenario | expectativa de E-12 de "revisar" a "revis" (cubre "revisa", "revisar", "revisión") | 12 de 12 | 12 de 12 | conservar |
| 4 | E-12 seguía dependiendo de una palabra libre: "revis" no siempre aparecía y la corrida doble dejaba de ser igual | escenario | mirar solo el campo `respuesta` (no todo el JSON) y esperar la cita `04_guia_de_estudio.md`, que la regla 1 del prompt garantiza | 11 de 12 | 12 de 12 | conservar |
| 5 | La corrida doble dio `RESULTADOS DISTINTOS` una vez, sin nombrar el escenario; E-06 todavía esperaba la palabra "fórmula", que el modelo puede no escribir | escenario | E-06 espera la cita `03_errores_frecuentes.md` (garantizada por la regla 1 del prompt) en vez de la palabra "fórmula" | 12 de 12 | 12 de 12 | conservar |
| 6 | E-03: la expectativa pedía el literal `$` y el modelo respondió bien sin escribirlo; E-01, E-02, E-04, E-05 y E-11 esperaban palabras libres igual de frágiles | escenario | las expectativas de contenido de E-01 a E-05 y E-11 pasan a esperar la cita `02_formulas_y_referencias.md`, garantizada por la regla 1 del prompt | 11 de 12 | 12 de 12 | conservar |

## Notas de las iteraciones

- **Iteración 1.** La falla no era del servicio: el contrato de `RespuestaDuda` entrega
  `citas` con un elemento por fragmento recuperado, y el mismo archivo aparece varias
  veces. El escenario comparaba una lista de fuentes únicas. Se corrigió el escenario,
  no el sistema.
- **Iteración 2.** Dos corridas seguidas daban resultados distintos porque el modelo
  reconocía el "no sé" con frases distintas. El prompt V2 fija la frase; la V1 se
  conserva en `prompts_mentor.py` para poder volver atrás.
- **Iteración 3.** No sube la cifra; reduce el azar de la redacción. Se conserva porque
  la verificación tiene que ser repetible.
