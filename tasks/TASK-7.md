# TASK-7 — Actualizar la guía de generación de Silver

- **Estado** — `COMPLETED`.
- **Issue** — [#7 · Actualizar data/README.md con el flujo vigente de generación de Silver](https://github.com/ErnesGS/MiInflacion/issues/7).
- **Asignación y colaboradores** — Issue sin asignar. Participación por confirmar.
- **Aviso de inicio en GitHub** — Pendiente.
- **Commit base** — `d1e9c84855c4fd203d529533e72a399cafe1040d`, verificado en `main` al preparar la R1.
- **Rama publicada** — `codex/issue-7-guia-silver`.
- **Hito y requisito** — Piloto del harness. La tarea contribuye a `ACA-A01-04` de la actividad 1. [Requisitos académicos](../docs/requisitos_academicos.md)

## 1. Especificación R1

**Objetivo.** Actualizar `data/README.md` para explicar cómo generar Silver a partir del CSV oficial del INE, cómo usar el respaldo manual y cómo identificar el CSV comprobado por Pytest.

**Alcance.** La única ruta autorizada para el cambio de producto es `data/README.md`. El cuaderno, los CSV versionados, el workflow y la prueba del Silver se conservan.

### Plan

1. **Reutilizar del borrador la descripción de Silver, los enlaces y la separación de las dos rutas.** Contrastar las cifras con las muestras versionadas y presentar sus recuentos como datos de ejemplo. La fuente vigente es el CSV oficial de la tabla 76125 del INE. [Workflow de referencia](https://github.com/ErnesGS/MiInflacion/blob/d1e9c84855c4fd203d529533e72a399cafe1040d/.github/workflows/ci.yml)
2. **Documentar las dos secuencias desde un kernel nuevo.** En la vía principal, configurar `ORIGEN_DATOS = "INE"` y ejecutar la descarga `84d10951`. Si falla, iniciar otra sesión con `ORIGEN_DATOS = "MANUAL"`, indicar el Bronze de respaldo y ejecutar `ipc-02` en lugar de la descarga. Ambas rutas continúan con los mismos filtros y la exportación Silver. La guía advertirá que `ipc-02` sustituye en memoria los datos descargados si se intercala en la vía principal.
3. **Explicar cómo verificar la salida.** En una copia de prueba, apartar los CSV fechados anteriores, generar un archivo nuevo y comprobar que es el único candidato antes de ejecutar `python -m pytest -q tests/test_ipc_silver.py`. La prueba elige por nombre de archivo. La evidencia recogerá la ruta, el origen y el resultado. [Prueba del Silver](../tests/test_ipc_silver.py)

### Criterios y comprobaciones

| Criterio | Evidencia esperada |
| --- | --- |
| `AC-01` | Comprobar por separado la descarga oficial y el respaldo manual en una copia de prueba. Registrar las celdas ejecutadas y el origen de cada salida. |
| `AC-02` | Contrastar el patrón del CSV fechado, sus siete columnas, la clave de unicidad, las cuatro medidas y los seis grupos con el cuaderno y la prueba. Verificar los enlaces a las muestras. |
| `AC-03` | Identificar el CSV nuevo, su origen y el resultado de Pytest. Si el INE falla, registrar la incidencia y dejar pendiente la comprobación de la vía oficial. El resultado del respaldo se identifica como `MANUAL`. |
| `AC-04` | Verificar que `data/README.md` es el único archivo del diff y que Pytest y Ruff pasan para el commit del PR. |

## 2. Aprobación de la especificación

- **Aprobación explícita de R1** — José Manuel aprobó la especificación el 13 de diciembre de 2026.
- **Referencia** — Mensaje «Sí, apruebo la R1. Guárdala como `tasks/TASK-7.md` y registra la aprobación a nombre de José Manuel. De momento, no empieces la implementación.» en el chat de Codex.
- **Contenido aprobado** — La R1 presentada en el chat, reproducida en la sección 1. La sesión de planificación de OpenCode fue `ses_d8ee662e7ffef7eJverVm5tuby`.

## 3. Resultado de implementación

- **Cambio publicado** — Solo `data/README.md`, en el commit [`f98327d891515283ce6a5538c417552e72d338dc`](https://github.com/ErnesGS/MiInflacion/commit/f98327d891515283ce6a5538c417552e72d338dc) del [PR #8](https://github.com/ErnesGS/MiInflacion/pull/8). El parche publicado coincide con el revisado en local.
- **Comprobaciones locales** — Las vías INE y MANUAL se ejecutaron en copias separadas. Cada vía generó un único CSV Silver nuevo, de 528 filas. Pytest pasó en las dos y Ruff pasó en local.
- **CI del PR** — Pytest y Ruff pasaron para el commit publicado. La ejecución generó el Silver desde el INE. [Ejecución 49165080843](https://github.com/ErnesGS/MiInflacion/actions/runs/49165080843)

## 4. Revisión independiente

- **Veredicto** — `APPROVED` para R1 y el commit `f98327d891515283ce6a5538c417552e72d338dc`.
- **Procedencia** — Sesión Reviewer de OpenCode `ses_d8ec97c29ffe7i5nUiryHHGbLX`, vinculada al Planner `ses_d8edc9e96ffeWtdegluaYdDiQ1`. Informe final `msg_2714842090016olWZ0BUVJA7HT`.
- **Evidencia** — El Reviewer confirmó que el único archivo modificado es `data/README.md` y mantuvo los resultados conformes de `AC-01` a `AC-03`. Cerró `AC-04` al recibir la CI satisfactoria del PR para el mismo diff. La ejecución de las pruebas corresponde a la CI y a las comprobaciones locales registradas.

## 5. Aprobación final y cierre

- **Aprobación final de la implementación revisada** — José Manuel aprobó explícitamente el commit [`f98327d891515283ce6a5538c417552e72d338dc`](https://github.com/ErnesGS/MiInflacion/commit/f98327d891515283ce6a5538c417552e72d338dc) el 13 de diciembre de 2026.
- **Referencia de la aprobación** — Mensaje «Sí, apruebo la implementación revisada del commit `f98327d`. Registra la aprobación final a nombre de José Manuel en `tasks/TASK-7.md` y deja el PR #8 en borrador, sin hacer merge.» en el chat de Codex.
- **Integración** — [PR #8](https://github.com/ErnesGS/MiInflacion/pull/8) integrado en `main` el 13 de diciembre de 2026 a las 22:28 (hora peninsular española), commit [`be9a1878f7849523857e4b298c5b38ec3009ae59`](https://github.com/ErnesGS/MiInflacion/commit/be9a1878f7849523857e4b298c5b38ec3009ae59). El contenido integrado coincide con el del commit revisado y aprobado `f98327d891515283ce6a5538c417552e72d338dc`.
- **Registro de cierre** — Esta ficha se incorpora mediante el PR de seguimiento de la rama `codex/issue-7-cierre`, limitado a `tasks/TASK-7.md`.
