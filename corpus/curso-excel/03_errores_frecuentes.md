# Errores frecuentes al armar un reporte con fórmulas

Material del módulo 3 del curso de Excel intermedio. Reúne los errores que más
aparecen en las entregas del ejercicio y qué revisar en cada caso.

## El valor correcto escrito a mano

Es el error que menos se ve y más importa. La celda muestra el número correcto y
la entrega parece perfecta, pero al seleccionar la celda la barra de fórmulas
muestra un número: no hay cálculo.

Por qué pasa: se calcula el total por fuera (sumando con la calculadora o mirando
una tabla dinámica de prueba), se escribe el resultado y se sigue adelante. El
reporte queda correcto hoy y equivocado en cuanto cambie cualquier monto.

Cómo se detecta sin abrir cada celda: seleccionar la columna de resultados y
presionar `Ctrl + G` → *Especial* → *Constantes*. Excel selecciona las celdas que
no tienen fórmula. Si aparece alguna celda de la zona de resultados, ahí está el
problema.

Por qué no basta con el valor: si el total está escrito, no se puede saber de qué
filas salió. La revisión de la relatora no puede reconstruir el cálculo sin
rehacerlo a mano.

## #REF! al copiar una fórmula

Aparece cuando una referencia apunta a una celda que se borró o a un rango que
quedó fuera de la hoja al desplazarse. La causa habitual es copiar una fórmula
cuyas referencias relativas se movieron más allá del borde de la hoja o de la
tabla.

Qué revisar: la fórmula de esa celda, coordenada por coordenada, contra el rango
real de la tabla. Corregir el `#REF!` a mano sin entender qué se desplazó suele
dejar el mismo error una columna más allá.

## #N/A en un SUMAR.SI o en una búsqueda

`#N/A` significa que el valor buscado no existe en el rango donde se busca. En
este ejercicio casi siempre es una de estas tres cosas:

- El nombre del criterio tiene un espacio de más o distinta tilde que en la tabla
  (`"Ana "` no encuentra `"Ana"`).
- El rango de búsqueda no incluye la tabla completa.
- Se está buscando en la columna equivocada: el criterio va sobre la columna de
  vendedores, no sobre la de productos.

## Totales que no cuadran por una fila

El rango empieza o termina corrido: `$C$3:$C$42` en vez de `$C$2:$C$41`. El
resultado queda desplazado y el error es pequeño, del orden de una fila de datos,
así que no salta a la vista.

Cómo se detecta: el total general no coincide con la suma de control de la
columna de montos. La diferencia es exactamente el monto de la fila que quedó
fuera o de la que se contó dos veces.

## La columna entera en vez de la tabla

Referirse a `A:A` o `C:C` funciona hoy y falla mañana: en cuanto se agregue una
fila de subtotal o un título arriba de la tabla, la fórmula empieza a contar cosas
que no corresponden. La tabla del ejercicio tiene límites conocidos (`A2:C41`) y
conviene escribir esos límites.

## El criterio fijo al copiar hacia abajo

Si el criterio quedó como `$D$2` y la fórmula se copia, las cinco filas buscan al
mismo vendedor. El síntoma es inconfundible: los cinco totales son iguales, o
cuatro de ellos son cero.

Qué revisar: que el criterio de la fila no tenga `$` en el número de fila, y que
los rangos de la tabla sí lo tengan.

## Verificación final antes de entregar

- `Ctrl + G` → *Especial* → *Constantes* sobre la zona de resultados: no debe
  quedar ninguna celda seleccionada.
- El total general coincide con una suma de control de la columna de montos.
- La fórmula de la primera fila, copiada hacia abajo, da resultados distintos por
  fila (si son iguales, el criterio está fijo).
