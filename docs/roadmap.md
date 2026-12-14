# Hoja de ruta de MiInflación

## 1. Situación actual

El alcance del MVP y los seis grupos del IPC acordados se describen en la [definición del proyecto](proyecto.md) y en la [metodología](metodologia.md).

La **actividad 1 — Python, fuentes de datos, EDA y limpieza** está **completada y entregada**, según confirmación de un integrante del equipo. [Ficha de la entrega](entregas/01_python.md) · [Evidencias por requisito](requisitos_academicos.md)

El siguiente hito académico es la **actividad 2 — SQL y capa Gold**. El punto de partida es el Silver generado a partir del CSV oficial del INE. Quedan por definir el modelo de datos y la carga SQL, y por verificar que Gold se pueda reconstruir y consultar con los controles correspondientes. [Salida Silver de referencia](../data/silver/ipc_nacional_grupos_2026-12-10.csv) · [Flujo de Silver](../data/README.md)

## 2. Hitos académicos y del producto

| Actividad | Hito para MiInflación | Evidencia principal |
| --- | --- | --- |
| 0. Ideas de producto | Documentar las propuestas y la elección de MiInflación a partir del feedback. | `docs/entregas/00_ideas.md` y registro de la decisión. |
| 1. Python | Completada y entregada. | [Ficha de fuentes, EDA y salida Silver](entregas/01_python.md). |
| 2. SQL | Siguiente hito. Construir una capa Gold que se pueda consultar y reconstruir. | Modelo de datos, scripts SQL, tabla Gold poblada y controles. |
| 3. Estadística | Responder dos preguntas que ayuden a tomar decisiones sobre el producto. | Análisis reproducible, resultados, incertidumbre y limitaciones. |
| 4. Machine Learning | Evaluar si un modelo aporta valor para una pregunta concreta. | Comparación con un baseline, evaluación y decisión justificada. |
| 5. Visualización | Construir un frontal con datos Gold que permita resolver dos tareas de usuario. | Prototipo funcional y resultado de una prueba con otra persona. |
| 6. LLM en el producto | Integrar y evaluar una función de lenguaje vinculada a una tarea del usuario. | Función en el frontal, fuentes, límites y resultados de evaluación. |
| 7. MLOps | Preparar una versión reproducible del MVP para su ejecución y despliegue. | Instrucciones, ejecución en entorno limpio, pruebas y automatización. |
| 8. Big Data y Cloud | Evaluar con cifras si el producto necesita escalar y seguir la vía aplicable. | Comparación y decisión documentada, con implementación o caso alternativo según corresponda. |

La integración final y la preparación de la defensa consolidan el producto y las evidencias del recorrido. El calendario por módulos orienta la planificación. Los plazos concretos se verifican en Classroom.

## 3. Seguimiento

Cada hito se enlaza con su ficha en `docs/entregas/` y, conforme se incorporen al registro académico, con sus identificadores `ACA-…`. Las tareas concretas se gestionan mediante GitHub Issues y sus fichas `TASK-<issue>.md`.

Actualizar la hoja de ruta cuando cambie un plazo, una dependencia, el alcance de un hito o la evidencia disponible. Marcar un hito como completado después de verificar sus requisitos aplicables. La incorporación del harness se sigue en `harness.md`.
