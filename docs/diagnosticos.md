# Diagnósticos de la cadena

Registro de lo que dijo cada herramienta cuando el defecto existía, y de lo que
dijo después de arreglarlo. Las fechas son del 2026-12-14.

## 1. `diagnostico.py` — paso a paso

Salida con la cadena en verde:

```
ok recuperar -> lista de 2 elemento(s), claves ['fuente', 'texto']
ok construir_prompt -> str: 'Eres tutor de un curso corto de Excel para pe'
ok generar -> str: 'Revisa el material y vuelve a intentarlo [1].'
ok empaquetar -> pareja (str, list)
ok evaluar -> diccionario con claves ['archivo', 'celdas', 'criterios', 'diagnostico', 'explicacion', 'observaciones']
```

Las cinco etapas (`recuperar`, `construir_prompt`, `generar`, `empaquetar`,
`evaluar`) devuelven lo que prometen. El paso `evaluar` usa el fixture
`tests/fixtures/entrega_pegada_a_mano.xlsx`, que es un archivo real del curso.

## 2. `verificar_parciales.py` — el conjunto

```
5 de 5 comprobaciones cumplidas
```

## 3. `verificar_defectos.py` — un defecto por componente

| Componente | Defecto | Pruebas que lo detectaron |
|---|---|---|
| recuperar | `texto` → `contenido` | 4 |
| construir_prompt | contexto vaciado | 1 |
| generar | devuelve texto vacío | 3 |
| empaquetar | repite fuentes | 1 |
| evaluar | devuelve `{}` | 4 |
| configuración | no exige la clave | 2 |

Los seis defectos quedaron detectados por las pruebas de su propio componente.

## 4. Las tres señales

Cuando algo se rompía, las tres herramientas coincidían: el registro de la traza
decía el tipo del error, `diagnostico.py` señalaba la etapa que fallaba y
`verificar_parciales.py` nombraba el componente cuyo contrato no se cumplía. El
método es ese: partir por el diagnóstico barato antes de sospechar de la cadena
completa.

## Qué quedó anotado como deuda

- `servicio/logica.py` sigue teniendo su propia versión de la recuperación y del
  armado del prompt; `servicio/cadena.py` aísla las mismas piezas para probarlas
  por partes. Unir ambas (que `logica` delegue en `cadena`) es un refactor corto
  para el bloque 40.
