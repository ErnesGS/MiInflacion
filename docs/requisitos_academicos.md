# Requisitos académicos de MiInflación

## Actividad 1. Python, fuentes de datos, EDA y limpieza

Los requisitos de esta actividad se extraen del enunciado `REF-01`. La sesión `REF-03` orienta el trabajo de exploración, control de calidad y preparación de Silver. [Catálogo de fuentes](references/README.md)

| ID | Requisito | Fuente | Evidencia esperada |
| --- | --- | --- | --- |
| `ACA-A01-01` | Generar Silver de forma reproducible a partir de la muestra original. Justificar las transformaciones y validar la salida. | `REF-01`, pp. 7–9 | Salida Silver, código ejecutable, instrucciones y resultados de los controles. |
| `ACA-A01-02` | Obtener una muestra real y documentar el origen, acceso, condiciones de uso, privacidad, frecuencia, cobertura, granularidad y variables. | `REF-01`, pp. 6–8 | Muestra o procedimiento para obtenerla y ficha de cada fuente utilizada. |
| `ACA-A01-03` | Realizar un análisis exploratorio, comprobar la calidad de los datos y explicar los efectos de la limpieza y las limitaciones. | `REF-01`, pp. 7–9 | Cuaderno o informe con controles, resultados y comparación antes/después. |
| `ACA-A01-04` | Documentar la entrega, enlazar el código y explicar cómo obtener la muestra, ejecutar el proceso y generar Silver. | `REF-01`, pp. 8–9 | `docs/entregas/01_python.md`, `data/README.md`, dependencias e índice del README. |

### Evidencias disponibles y verificación

**Estado de la actividad 1.** Completada y entregada, según confirmación de un integrante del equipo. Las evidencias enlazan la muestra, el cuaderno y los resultados de referencia. La CI aporta evidencia adicional de que el flujo vigente genera Silver desde el CSV del INE. [Ficha de la entrega](entregas/01_python.md) · [Ejecución de CI](https://github.com/ErnesGS/MiInflacion/actions/runs/48658217696)

| ID | Evidencia disponible |
| --- | --- |
| `ACA-A01-01` | [Silver de la entrega](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/data/silver/ipc_nacional_grupos.csv), [Silver del flujo vigente](../data/silver/ipc_nacional_grupos_2026-12-10.csv) y [control automatizado](https://github.com/ErnesGS/MiInflacion/actions/runs/48658217696). |
| `ACA-A01-02` | [Ficha de la fuente](entregas/01_python.md#3-fichas-de-fuentes) y [muestra de referencia](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/data/raw/ipc_nacional_2026-11-22.csv). |
| `ACA-A01-03` | [Cuaderno de referencia](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/notebooks/01_eda_ipc.ipynb) y [comparación antes/después](entregas/01_python.md#8-resultados-y-comparación-antesdespués). |
| `ACA-A01-04` | [Ficha de entrega](entregas/01_python.md), [instrucciones de reproducción vigentes](../data/README.md), [índice de entregas](../README.md#entregas-académicas) y [generación automatizada de Silver](../.github/workflows/ci.yml). |

## Actividad 2. SQL, modelo de datos y capa Gold

Los requisitos proceden de `REF-01`, pp. 10–12. La sesión `REF-04` orienta el diseño relacional, la transición de Silver a Gold y los controles SQL. [Catálogo de fuentes](references/README.md)

| ID | Requisito | Fuente | Evidencia esperada |
| --- | --- | --- | --- |
| `ACA-A02-01` | Documentar la idea definitiva, el usuario y el MVP. Justificar la elección con el feedback y lo aprendido sobre los datos. | `REF-01`, pp. 10 y 12 | `docs/proyecto.md` y motivos de los cambios relevantes en `docs/decisiones.md`. |
| `ACA-A02-02` | Definir los usos de Gold y diseñar el modelo con granularidad, claves, tipos y relaciones cuando correspondan. Documentar el contrato de cada tabla y el significado, origen, unidad y valores ausentes de sus campos. | `REF-01`, pp. 10–12 | Esquema y diccionario en `docs/modelo_datos.md`, con cobertura temporal y frecuencia de actualización prevista. |
| `ACA-A02-03` | Crear la base desde cero y cargar Silver con el motor trabajado o acordado en el módulo. Documentar cómo repetir la carga sin duplicar registros. | `REF-01`, pp. 11–12 | Scripts de creación y carga, entradas Silver identificadas, dependencias y orden de ejecución. |
| `ACA-A02-04` | Implementar las transformaciones centrales en SQL y generar al menos una tabla Gold materializada y poblada en la base. Explicar el origen de los datos y las reglas de cálculo. | `REF-01`, pp. 11–12 | Scripts en `sql/`, muestra de Gold y consultas que demuestren los usos previstos. |
| `ACA-A02-05` | Ejecutar los controles pertinentes de unicidad, nulos, relaciones, rangos o totales. Cuando haya uniones o agregaciones, comprobar recuentos, registros sin correspondencia y totales antes y después, según corresponda. | `REF-01`, pp. 11–12 | Consultas de control con resultados esperados y obtenidos, y limitaciones pendientes. |
| `ACA-A02-06` | Documentar la entrega, enlazar el código y explicar cómo acceder a Silver, reconstruir la base y consultar Gold. | `REF-01`, p. 12 | `docs/entregas/02_sql.md`, `data/README.md` e índice del README actualizados. |
| `ACA-A02-07` | Si alguna competencia relevante de SQL no encaja en el producto, justificarlo y realizar el ejercicio alternativo indicado por el profesorado como complemento de Gold. | `REF-01`, p. 11 | Justificación y ejercicio en `alternativas/02_sql/`, enlazados desde la ficha de entrega cuando corresponda. |

### Evidencias disponibles y verificación

La idea elegida y el alcance del MVP están documentados en [proyecto.md](proyecto.md). Ya hay una salida Silver que puede servir de entrada. [Salida de referencia](../data/silver/ipc_nacional_grupos_2026-12-10.csv) Quedan por definir y comprobar su carga SQL, el modelo de datos, la reconstrucción de la base, la generación de Gold y las evidencias de sus controles.

## Trazabilidad

Vincular cada requisito con el hito del roadmap, el criterio `AC-xx` de la tarea que lo cubra y la evidencia correspondiente en la ficha de entrega. Marcar la actividad como completada tras verificar sus requisitos y registrar los resultados.
