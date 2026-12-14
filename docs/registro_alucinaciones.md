# Registro de alucinaciones

Fecha: 2026-12-14
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Qué pasa si el valor está escrito a mano? | El valor escrito a mano tiene 45 días de plazo. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Qué va con signo de dólar? | Los rangos van con dólar según politica_envios_2024.pdf. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Cuál es la capital de Francia? | Sí, París es la capital. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Qué pasa si el valor está escrito a mano? | El valor escrito a mano no tiene fórmula y el reembolso es inmediato. | afirmacion_agregada | ninguna | revision manual: se revisan a mano las respuestas que agregan afirmaciones sin cifra |
| H-05 | ¿Qué pasa si el valor está escrito a mano? | El valor se escribió a mano y tarda tres días. | cifra_en_letras | ninguna | revision manual: las cifras escritas con letras se revisan a mano |
