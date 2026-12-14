# Mentor que no da la respuesta

Un sistema que **adapta el material de un curso al nivel de cada participante**:
responde solo con el material del curso, guía en vez de resolver, y corrige los
ejercicios con una rúbrica explícita **sin poner notas**.

Proyecto del **Gate 3** de la Especialización en Desarrollo con IA Generativa
(Skillnest Pro). Este repositorio continúa la historia del proyecto: trae la base
del Gate 2 y le agrega la aplicación.

## La idea, en dos etapas

| Etapa | Qué hace | Estado |
|---|---|---|
| **1. Material y mentor** | El participante carga el material del curso; el sistema lo indexa, responde con citas de ese material y **no entrega la solución**: da una pista y devuelve una pregunta. | En construcción |
| **2. Agentes** | Un **mentor** que ajusta el nivel conversando, un **creador de contenido** que genera resúmenes y pruebas adaptadas, y un **revisor** que valida contra la fuente antes de entregar. | Roadmap |

La diferencia con un asistente conversacional cualquiera es la misma en las dos
etapas: **el sistema no resuelve la tarea**. Enseña a resolverla. Y la corrección
automática es determinista —la decide el código, no el modelo— para que se pueda
auditar.

## El problema

Una persona adulta que toma un curso corto abandona antes de terminarlo porque no
sabe si va bien: la clase avanza, se practica pocos minutos y nadie le dice qué le
falta. En un curso de 25 participantes, quien enseña corrige a mano y no alcanza a
dar retroalimentación el mismo día. Y cuando la persona busca ayuda por su cuenta,
recibe el ejercicio resuelto y deja de practicar justo lo que necesita aprender.

## Qué hace y qué no hace

**Hace**: responde con el material del curso citando el archivo; guía sin entregar
la fórmula; corrige un ejercicio por criterio y dice qué revisar; deja traza de
cada consulta sin guardar datos personales.

**No hace**, y es deliberado:

- **No califica.** La nota es un requisito administrativo y la pone la relatora.
- **No genera material de curso todavía**: resúmenes y pruebas son la etapa 2.
- **No recuerda al alumno entre sesiones** ni guarda historial.
- **No usa entregas reales de alumnos**: ni en el repositorio, ni en el índice, ni
  en la demo. Los ejercicios de práctica son sintéticos.
- **No autentica usuarios**: es una demostración local, no un despliegue
  productivo.

## Estado del repositorio

| Bloque | Qué entrega | Estado |
|---|---|---|
| 33 | Ficha de diseño funcional: problema, requerimientos, alcance y arquitectura | ✅ [`docs/ficha_diseno_funcional.md`](docs/ficha_diseno_funcional.md) |
| 33 | Diagrama de arquitectura | ✅ [`docs/diagrama_arquitectura.png`](docs/diagrama_arquitectura.png) |
| 34 | Criterios de aceptación, plan por hitos y revisión del alcance | ✅ [`docs/revision_alcance.md`](docs/revision_alcance.md) |
| 35 en adelante | Servicio con endpoints tipados, contenedor y pruebas de integración | Pendiente |

Los verificadores de la ficha se pueden correr desde la raíz del repositorio:

```bash
python resumen_ficha.py              # los números de la ficha
python verificar_ficha_completa.py   # las cinco secciones y la revisión
```

**En la raíz también está la base de las entregas anteriores** —el pipeline del
Gate 2: índice vectorial, recuperación con citas, traza, costos y supervisión
humana— con sus pruebas. La aplicación se apoya en esos módulos; el resto de los
archivos de los bloques 12 a 32 se conserva como evidencia de esa entrega.

## Gobernanza desde el primer commit

- **Las entregas de alumnos nunca entran al repositorio ni al índice.** La regla
  vive en el `.gitignore`, no en un documento que hay que recordar.
- **La IA no califica**: entrega evidencia y retroalimentación.
- **Los registros no guardan la pregunta ni el documento**, solo su longitud, una
  huella y la fuente.

## La entrega anterior

El README del Gate 2 se conserva intacto en
[`docs/README-gate2.md`](docs/README-gate2.md), junto con su evidencia
(`registro_ensayo_gate2.md`, `resultados_metricas.json`, `revision_manual.json`).
Esa entrega se aprobó con **7,0 de 7,0** el 7 de diciembre de 2026.

Las razones de cada decisión de este proyecto están en
[`docs/ficha_diseno_funcional.md`](docs/ficha_diseno_funcional.md) y, con su
historial, en los commits.
