# Guía de estudio: cómo revisar tu propio trabajo antes de entregar

Material del módulo 3 del curso de Excel intermedio. Esta guía existe para que el
alumno pueda saber si va bien **antes** de entregar, que es cuando todavía puede
corregir.

## El problema de entregar a ciegas

Un curso corto avanza rápido: la clase muestra la fórmula, se practica diez
minutos y se pasa al tema siguiente. El alumno entrega sin saber si entendió o si
acertó por casualidad, y esa duda es la que hace que muchos abandonen en el módulo
3, cuando el ejercicio pide combinar funciones en vez de repetir una.

La forma de salir de esa duda no es adivinar: es tener una lista de comprobación
propia y correrla antes de enviar.

## Lista de comprobación del ejercicio

1. **¿Hay una fórmula en cada celda de resultado?** Seleccionar la columna y mirar
   la barra de fórmulas en dos celdas distintas. Si alguna muestra un número, esa
   celda no calcula.
2. **¿Los rangos tienen los límites correctos?** La tabla tiene 40 filas de datos.
   Un rango de 39 o de 41 se detecta contando, no mirando el resultado.
3. **¿El total general cuadra por dos caminos?** Sumar la columna de montos a mano
   o con `SUMA` en una celda de prueba. Si no coincide con el total del reporte, el
   rango de alguna suma quedó mal.
4. **¿La fórmula se copia bien?** Revisar la primera y la última fila de
   resultados: si los cinco totales son iguales, el criterio quedó fijo con `$` y
   no se mueve.
5. **¿La comisión toma el total de su propia fila?** Si todas las comisiones son
   iguales, la referencia de la fila quedó fija.

## Cómo se estudia una función nueva

Cuando la función no sale, cambiar números al azar hasta que dé bien enseña poco:
el resultado se empareja y la próxima vez vuelve la duda. El orden que sí funciona:

1. **Entender las partes de la función.** `SUMAR.SI` tiene tres argumentos y cada
   uno tiene un trabajo distinto. Escribirlos en papel y decir en voz alta qué
   hace cada uno.
2. **Probar en pequeño.** Armar una tabla de tres filas en una hoja nueva con el
   mismo problema y ver qué devuelve cada variante de la fórmula.
3. **Comparar contra un cálculo manual.** Si la función devuelve algo distinto de
   lo que se calculó a mano, la diferencia dice dónde está el error: en el rango,
   en el criterio o en lo que se suma.
4. **Cambiar una sola cosa a la vez.** Si se corrigen tres cosas juntas y da bien,
   no se aprende cuál era el problema.

## Cuando no se entiende el enunciado

Volver al enunciado y separarlo en dos preguntas: ¿qué dato de entrada tengo? y
¿qué salida se me pide? La mayoría de los bloqueos del módulo 3 vienen de confundir
el criterio (el nombre del vendedor) con el valor que se suma (los montos).

## Pedir ayuda sin recibir la respuesta

La ayuda útil no entrega el resultado: entrega el paso siguiente. Una pregunta bien
hecha tiene este formato:

> Estoy en el criterio de la función: no sé si va el nombre del vendedor o el rango
> completo. ¿Qué reviso para decidirlo?

Una pregunta mal hecha es "¿me pasas la fórmula?", porque resuelve la entrega de
hoy y deja el mismo bloqueo para el ejercicio siguiente.
