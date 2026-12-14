# Verificación cruzada del despliegue

Revisor: Marely Cárcamo (autorrevisión, sin par disponible)
Fecha: 2026-12-14

> Nota sobre el método: el material pide un compañero con su propio repositorio para
> revisar el despliegue. No hubo par disponible, así que se hizo autorrevisión. Es
> una limitación declarada: quien revisó es quien construyó el despliegue.

## Resultado de los seis criterios

| Criterio | Qué revisa | Resultado |
|---|---|---|
| VC-1 | `compose.yaml` válido: dos servicios, imagen con versión fija y dependencia con condición | PASA |
| VC-2 | secretos fuera del repositorio y de la imagen | PASA |
| VC-3 | los servicios arrancan y llegan a sanos | PASA |
| VC-4 | el README permite arrancar sin conocer el proyecto | PASA |
| VC-5 | la tabla de casos pasa contra la API publicada | PASA |
| VC-6 | al apagar no queda ningún contenedor del proyecto | PASA |

## Hallazgos

- Hallazgo 1 (VC-1): la primera versión de `compose.yaml` usaba `env_file: .env`; en un clon sin `.env`, `docker compose config` falla y el README pide copiar `.env.example` justo antes de arrancar. La dependencia entre servicios, además, era un `depends_on` simple sin condición.
  Decisión: aceptado. Se cambió a interpolación con valor por defecto (`${DEEPSEEK_API_KEY:-}`), que valida aunque no exista `.env`; y la interfaz quedó con `condition: service_healthy`.
- Hallazgo 2 (VC-2): el buscador de secretos marcaba como valor las interpolaciones `${DEEPSEEK_API_KEY:-}` de `compose.yaml`; un informe con falsos positivos se deja de leer.
  Decisión: aceptado. Se agregó la regla de referencia: un valor que empieza con `${` no es un secreto escrito.
- Hallazgo 3 (VC-4): el README mencionaba `docs/arquitectura.md`, que no estaba en el repositorio, y un enlace al historial que tampoco existía. Un lector nuevo habría seguido un enlace roto.
  Decisión: aceptado. Se copió `docs/arquitectura.md` al repositorio y se corrigió el enlace al historial.
- Acierto: la interfaz no tiene claves ni abre el índice, y la composición la condiciona al estado sano de la API. El secreto queda en el contenedor, no en la imagen.

## Cómo se verificó

```bash
python verificar_stack.py        # 7/7: levanta, comprueba y apaga la composición
python buscar_secretos.py mentor-sin-respuesta-api:1.0.0   # 5/5, incluida la imagen
python verificar_entrega.py      # forma completa de la entrega
```
