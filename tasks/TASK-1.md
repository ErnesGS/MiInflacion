# TASK-1 — Validar la CI de MiInflación en un PR a main

- **Estado** — `COMPLETED`.
- **Issue** — [#1 · Validar la CI de MiInflación en un PR a main](https://github.com/ErnesGS/MiInflacion/issues/1).
- **PR** — [#2 · Validar Pytest y Ruff en la CI de MiInflación](https://github.com/ErnesGS/MiInflacion/pull/2). Integrado en `main`.
- **Rama** — `codex/issue-1-ci-ine`.
- **Commit base** — `346783ce3a412dcee58c2e16abbbd3a7eb9a8e01`.
- **Hito** — Fase 4, pruebas y GitHub.

## 1. Especificación

**Revisión `R1`.** Validar que un PR dirigido a `main` genera un CSV Silver nuevo desde la tabla 76125 del INE y ejecuta Pytest y Ruff como comprobaciones independientes.

### Alcance

| Archivo | Cambio |
| --- | --- |
| `.github/workflows/ci.yml` | Configura la CI y ejecuta las celdas del cuaderno que descargan los datos del INE y generan el Silver. |
| `tests/test_ipc_silver.py` | Comprueba el esquema, las medidas y la unicidad de la clave del CSV Silver fechado. |
| `requirements.txt` | Fija `pytest==9.2.0`. |

Cualquier cambio del alcance, de los criterios o de la prueba aprobada requiere una nueva aprobación. La protección de `main` y la integración del PR se gestionan por separado.

### Criterios y comprobaciones

| ID | Resultado esperado | Cómo se comprueba |
| --- | --- | --- |
| `AC-01` | Un PR dirigido a `main` activa el workflow `CI` con los trabajos Pytest y Ruff. | Comprobar el evento y los trabajos en GitHub Actions. |
| `AC-02` | Pytest valida un Silver generado en esa ejecución desde el INE. El CSV contiene registros, las siete columnas esperadas y las cuatro medidas. La clave de ámbito, grupo, mes, base y medida es única. | Confirmar que el paso de generación termina correctamente antes de `pytest -q tests` y registrar el resultado de la prueba. |
| `AC-03` | Ruff comprueba `tests/` en un trabajo independiente. | Verificar el resultado de `ruff check --output-format=github tests`. |
| `AC-04` | Los comentarios y la documentación del código explican la selección de celdas, el origen del CSV y la clave de unicidad. | El Reviewer inspecciona el diff y registra los archivos y líneas revisados. |

## 2. Aprobación de la especificación

- **Aprobación explícita de `R1`** — Concedida por el usuario en el chat de Codex el 10 de diciembre de 2026.
- **Referencia** — Mensaje «Apruebo la revisión R1 de la ficha del issue #1.» en el chat «Preparar guía del harness multiagente».
- **Contenido aprobado** — Sección 1 de esta ficha, revisión `R1`, SHA-256 `cbc4b694c71bcad31f775fdb3ff437bf389a80d27a7f39fce5e0da2244a064fb` sobre texto UTF-8 con saltos LF.

## 3. Resultado de implementación

- **Commit comprobado** — [`997384ac31280b35c1320a688f55e302a35a794a`](https://github.com/ErnesGS/MiInflacion/commit/997384ac31280b35c1320a688f55e302a35a794a).
- **Ejecución de CI** — [CI #2 en GitHub Actions](https://github.com/ErnesGS/MiInflacion/actions/runs/48640873703). La ejecución corresponde al PR #2 y al commit indicado.
- **Resultados observados** — La generación del Silver desde el INE terminó correctamente. Pytest registró `1 passed` y Ruff terminó satisfactoriamente sobre `tests/`. Hay evidencia de `AC-01`, `AC-02` y `AC-03`.
- **Incidencia y corrección** — La descarga falló en Ubuntu al verificar el certificado TLS. El trabajo de Pytest pasó a Windows y la descarga validada permitió ejecutar la prueba. Ruff se ejecutó en Ubuntu.

## 4. Revisión independiente

- **Alcance de revisión** — Los tres archivos del PR #2, la evidencia por criterio y su correspondencia con el commit comprobado.
- **Delegación en OpenCode** — Sesión del Reviewer `ses_d9e42048effeERf0oUFdfRTw6c`, vinculada a la sesión del Planner `ses_d9e427dbcffeO13UlnMndWujKo`. Se entregaron la ficha R1 aprobada, el diff del PR #2 y las evidencias de la CI #2.
- **Informe y veredicto del Reviewer** — `APPROVED` para R1 y el commit `997384ac31280b35c1320a688f55e302a35a794a`, registrado en la sesión delegada. El Reviewer confirmó que el diff coincide con el entregado y solo afecta a los tres archivos autorizados.
- **Reanudación** — El primer informe quedó `BLOCKED` hasta verificar el estado de Git. En la misma sesión, el Reviewer comprobó el estado limpio de la copia de revisión, sin archivos sin rastrear visibles para Git, y verificó que `HEAD` coincide con el commit revisado.

| Criterio | Resultado del Reviewer | Evidencia |
| --- | --- | --- |
| `AC-01` | Conforme. | Verificó en el workflow el evento de PR a `main` y los dos trabajos. La evidencia de GitHub confirma la ejecución para el cambio revisado. |
| `AC-02` | Conforme. | Inspeccionó la generación de un Silver nuevo desde el INE y las comprobaciones del esquema, las medidas y la clave. En CI, la generación terminó correctamente y pytest registró `1 passed`. |
| `AC-03` | Conforme. | Verificó el trabajo independiente de Ruff sobre `tests/` y su resultado satisfactorio en CI. |
| `AC-04` | Conforme. | Inspeccionó los comentarios del workflow y la docstring y los comentarios de la prueba sobre el origen de los datos, el archivo elegido y la clave de unicidad. |

El Reviewer comprobó el diff, el estado de Git y el commit en solo lectura. Los resultados de la descarga, pytest y Ruff proceden de la ejecución de GitHub Actions indicada en la sección 3.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** — Concedida por el usuario en el chat de Codex el 10 de diciembre de 2026 para el commit `997384ac31280b35c1320a688f55e302a35a794a`.
- **Referencia** — Mensaje «Sí, apruebo la implementación revisada del commit `997384a`.» en el chat «Preparar guía del harness multiagente».
- **Integración** — PR #2 integrado en `main` el 10 de diciembre de 2026 a las 23:01 (hora peninsular española), commit [`6f026d0b8c41e9b3c31df32211758c9f0e026343`](https://github.com/ErnesGS/MiInflacion/commit/6f026d0b8c41e9b3c31df32211758c9f0e026343). El contenido integrado coincide con el del commit revisado y aprobado `997384ac31280b35c1320a688f55e302a35a794a`.
- **CI del cambio integrado** — [Ejecución CI #2](https://github.com/ErnesGS/MiInflacion/actions/runs/48640873703). Pytest y Ruff pasaron para el cambio revisado.
- **Registro de cierre** — Integrado mediante el PR de seguimiento de la rama `codex/issue-1-cierre`, limitado a esta ficha.
