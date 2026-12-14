# Fórmulas de totales y el uso de las referencias absolutas

Material del módulo 3 del curso de Excel intermedio. Cubre las funciones que
resuelven el ejercicio del reporte de ventas y la razón por la que las
referencias llevan `$`.

## SUMA y SUMAR.SI

`SUMA` suma un rango completo:

```
=SUMA(E2:E6)
```

`SUMAR.SI` suma solo las filas que cumplen una condición. Tiene tres partes y las
tres son obligatorias:

```
=SUMAR.SI(rango_donde_busco; criterio; rango_que_sumo)
```

Para el reporte de ventas, el total de un vendedor se calcula así:

```
=SUMAR.SI($A$2:$A$41; D2; $C$2:$C$41)
```

- `$A$2:$A$41` es la columna de vendedores: ahí se busca el nombre.
- `D2` es el nombre que se busca en esta fila.
- `$C$2:$C$41` es la columna de montos: eso es lo que se suma.

El error más común es dejar el criterio fijo (`$D$2`) al copiar hacia abajo: todas
las filas terminan sumando el primer vendedor y el reporte queda con el mismo
total repetido. El criterio tiene que moverse con la fila; los rangos no.

## Qué hace el signo $ en una referencia

Una referencia tiene dos coordenadas y cada una puede ser fija o móvil:

| Escritura | Qué queda fijo al copiar | Cuándo usarla |
|---|---|---|
| `C2` | Nada: fila y columna se mueven | Cuando quieres que la referencia acompañe el desplazamiento |
| `$C2` | La columna | Rangos que se copian a la derecha |
| `C$2` | La fila | Encabezados que se leen hacia abajo |
| `$C$2` | Columna y fila | Tablas de datos que nunca deben moverse |

La regla práctica del curso: **los rangos de la tabla de datos van con `$` en las
dos coordenadas, y el criterio de la fila va sin `$`**. Con esa regla, la fórmula
se copia a las cinco filas de resultados sin retocar nada.

## Copiar una fórmula hacia abajo

Al arrastrar el controlador de relleno, Excel no copia el texto: copia la fórmula
ajustando las referencias relativas. Por eso una fórmula bien referenciada se
escribe **una vez** y se copia al resto de la columna.

Si al copiar los resultados cambian de forma rara (cada fila suma una porción
distinta de la tabla, o aparece `#REF!`), la causa está en las referencias y no
en la función.

## Comisión como porcentaje del total

La comisión es simplemente una multiplicación sobre el dato ya calculado:

```
=E2*0,05
```

Conviene dejarla en su propia columna en vez de sumarla al total: si la tasa
cambia, se ajusta en un solo lugar y el reporte se recalcula completo.

## Verificar un total antes de entregar

Tres comprobaciones que evitan la mayoría de los errores de este ejercicio:

1. **Suma de control:** el total general (`E7`) tiene que ser igual a la suma de
   la columna de montos de la tabla, hecha por otro camino. Si no coincide, algún
   rango quedó mal.
2. **Cantidad de filas:** el rango de la tabla tiene 40 filas de datos. Un rango
   de 39 o de 41 se detecta contando, no mirando el resultado.
3. **Una fórmula en cada celda:** seleccionar la columna de resultados y mirar la
   barra de fórmulas en dos celdas distintas. Si una muestra un número, esa celda
   no calcula nada.
