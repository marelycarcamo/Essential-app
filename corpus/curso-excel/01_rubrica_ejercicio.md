# Rúbrica del ejercicio — Reporte de ventas por vendedor

Este documento es la rúbrica con la que se corrige el ejercicio del módulo 3 del
curso de Excel intermedio. Se usa igual en la corrección manual de la relatora y
en la revisión automática: los criterios son los mismos y se aplican en el mismo
orden.

## El ejercicio

La hoja `Ventas` tiene una tabla de movimientos con estas columnas:

| Columna | Contenido |
|---|---|
| A | Vendedor (nombre, se repite una fila por venta) |
| B | Producto |
| C | Monto de la venta |

La tabla de movimientos va desde `A2` hasta `C41` (40 filas de datos, sin
encabezado). En la zona de resultados:

- `D2:D6` ya trae los nombres de los cinco vendedores.
- `E2:E6` debe traer el **total vendido por cada vendedor**.
- `E7` debe traer el **total general** del período.
- `F2:F6` debe traer la **comisión**, que es el 5 % del total de cada vendedor.

## Criterio 1 — Hay una fórmula, no un número

Cada celda de resultado (`E2:E6`, `E7` y `F2:F6`) debe contener una **fórmula**
que produzca el valor. Una celda con el número escrito a mano, aunque el número
sea el correcto, **no cumple** este criterio.

Por qué: un número pegado a mano es correcto una sola vez. Si mañana cambia un
monto de la tabla, el número queda viejo y nadie se entera; la fórmula se recalcula
sola. El reporte deja de ser un reporte y pasa a ser una foto.

Cómo se verifica: se abre el archivo y se mira la celda. Si al seleccionarla la
barra de fórmulas muestra un número, no hay fórmula. Si muestra un cálculo que
empieza con `=`, hay fórmula.

## Criterio 2 — El valor es el correcto

El valor que produce la fórmula (o el número escrito) debe coincidir con el total
real de la tabla, calculado a mano por la relatora.

Un valor correcto **no compensa** la falta de fórmula, y una fórmula bien escrita
que da un valor equivocado tampoco compensa el error de valor: son criterios
independientes y se informan por separado.

## Criterio 3 — La referencia apunta al rango correcto

La fórmula debe referirse al rango de la tabla completa (`A2:C41`) y no a un
pedazo de ella. Los rangos que se copian hacia abajo o hacia la derecha necesitan
referencias absolutas (`$`) en las columnas del criterio y del rango sumado.

Los errores de referencia típicos que este criterio detecta:

- El rango empieza o termina una fila corrida, por ejemplo `$C$3:$C$42` en vez de
  `$C$2:$C$41`: el total queda mal por una fila.
- Falta el `$` en el rango sumado y, al copiar la fórmula hacia abajo, el rango se
  desplaza y cada fila suma una porción distinta de la tabla.
- El rango incluye la fila de encabezado o la zona de resultados.

## Cómo se combinan los criterios

| Fórmula | Valor correcto | Referencia correcta | Diagnóstico |
|---|---|---|---|
| Sí | Sí | Sí | Correcto |
| Sí | Sí | No | La fórmula funciona de casualidad: hay que revisar el rango |
| Sí | No | No | Error de referencia |
| **No** | **Sí** | — | **Valor pegado a mano: no hay cálculo** |
| No | No | — | Sin fórmula y con valor equivocado |

La fila cuarta es la que más cuesta detectar mirando solo el resultado: el número
se ve bien, la entrega se ve impecable y no hay fórmula. Es exactamente el caso
que la corrección manual deja pasar cuando se revisa con prisa, y el motivo por el
que este curso insiste en corregir **fórmula y valor**, nunca solo el valor.

## Qué se informa al alumno

Por cada criterio se informa si cumple o no, y en los que no cumplen se indica
**qué revisar**, no la respuesta. Un ejemplo del nivel de detalle esperado:

> El total de Ana coincide, pero la celda tiene el número escrito a mano: no hay
> fórmula que lo produzca. Revisa qué función te permite sumar solo las filas que
> cumplen una condición.

## Lo que esta rúbrica no hace

No pone nota. La nota es un requisito administrativo del curso y la pone la
relatora; el sistema entrega evidencia y retroalimentación para que esa nota sea
más rápida de fundamentar.
