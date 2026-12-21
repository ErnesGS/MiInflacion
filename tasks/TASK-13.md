# TASK-13 — Corregir `base_ipc` en Silver

Issue: #13

- **Estado** — `COMPLETED`.
- **Asignación y colaboradores** — Issue sin asignar.
- **Avisos de inicio en GitHub** — [`jpastorlledo`: «Voy a implementar esta tarea.»](https://github.com/ErnesGS/MiInflacion/issues/13#issuecomment-7898683050)
- **Ramas de trabajo** — R3: `issue-13-base-ipc-silver-r3`, local. R2: `issue-13-base-ipc-silver-r2`, conservada. R1: `issue-13-base-ipc-silver`, conservada.
- **Hito u objetivo relacionado** — Corregir los metadatos de Silver del IPC.
- **Requisitos académicos** — [`ACA-A01-01`](../docs/requisitos_academicos.md#actividad-1-python-fuentes-de-datos-eda-y-limpieza), generación y validación reproducibles de Silver (`AC-01` a `AC-03`).

## 1. Especificación

Revisión: R3

Rama Git: issue-13-base-ipc-silver-r3

Base Git: b9b72012a9431f5b5582a40e78cd25040853386f

### Petición y objetivo

Resolver el [issue #13](https://github.com/ErnesGS/MiInflacion/issues/13): al generar Silver desde la tabla 76125 del INE, todas las filas deben llevar `base_ipc = 2025` como entero, independientemente de la ventana temporal y de si se aplica el filtro de fechas.

### Contexto

La [tabla 76125 del INE](https://www.ine.es/jaxiT3/Tabla.htm?t=76125) publica series nacionales en base 2025. En el cuaderno, `413fc619` define `BASE_IPC = 2025`, pero `a3a62113` deriva la base del año de `FECHA_INICIO` o del mes más antiguo de Silver. La base oficial es un metadato de la fuente, distinto del mes al que el gráfico del EDA asigna 100. Véanse la [metodología](../docs/metodologia.md#2-fuente-y-grupos-seleccionados) y el [contrato Silver](../data/README.md#qué-contiene-silver).

La R2 conserva el objetivo y los resultados esperados de la R1 (`spec_commit`: `cff9849c44a9d41bd7734a1cda1f0fb3c71bd707`). Sustituye sus comprobaciones manuales P-01 a P-03 por regresiones automatizadas con el [soporte de notebooks del harness](../docs/harness-referencia.md#comprobaciones-de-notebooks).

La R3 parte de `main` tras el [PR #16](https://github.com/ErnesGS/MiInflacion/pull/16) para usar el harness actualizado. Conserva el alcance, los criterios y las pruebas de la R2 (registro `646ae33c16fb27ff4c1acd14b076e643bff5219a`). Tras aprobar y registrar la R3, recuperar primero la prueba de la R2 y después el cuaderno corregido, verificando sus huellas contra el respaldo. Obtener evidencias nuevas para esta rama.

### Alcance

- **Incluido** — Reutilizar `BASE_IPC` en `a3a62113` y documentar por qué no depende del período observado. Añadir un único archivo de regresión para P-01 a P-03.
- **Fuera de alcance** — Cambiar filtros, calendario, gráficos o salidas almacenadas no relacionadas del EDA; recalcular índices o tasas; modificar CSV versionados, CI, harness o dependencias; admitir otras fuentes o cambios de base.

Rutas Git: ["notebooks/01_eda_ipc.ipynb", "tests/test_notebook_base_ipc.py"]

- **Especificaciones y pruebas aprobadas que deben conservarse** — Esquema Silver de siete columnas, las cuatro medidas y la clave (`ambito`, `codigo`, `mes`, `base_ipc`, `medida`); no modificar `tests/test_ipc_silver.py`, el workflow ni los IDs de las celdas que ejecuta la CI.

### Criterios de aceptación

| ID | Resultado esperado | Cómo se comprueba y qué evidencia se guarda |
| --- | --- | --- |
| `AC-01` | Con filtro activo y ventana de enero a octubre de 2026, solo se conservan los meses seleccionados y todas las filas tienen `base_ipc = 2025` de tipo entero. | Ejecutar P-01; conservar el resultado de Pytest de los roles y de CI. |
| `AC-02` | Sin filtro, se conserva el dato válido anterior a 2025 junto con el de 2026, y `base_ipc = 2025` es entero en ambas filas. | Ejecutar P-02; conservar el resultado de Pytest de los roles y de CI. |
| `AC-03` | Con la ventana habitual, se mantienen las 528 filas, los valores, las cuatro medidas, las siete columnas en el mismo orden y la unicidad de la clave. | Ejecutar P-03 sobre el cuaderno actual y el de la base aprobada. Registrar `reference.commit` y `reference.sha256` en las evidencias locales y los resultados de Pytest y Ruff de la CI del PR. |
| `AC-04` | La asignación distingue la base oficial del filtro de fechas y el código de las pruebas explica las entradas y los supuestos donde haga falta. El diff respeta el alcance y conserva las comprobaciones protegidas. | El Reviewer inspecciona el comentario, la asignación y las nuevas pruebas; registra las rutas y celdas revisadas. |

### Plan y riesgos

- **Pasos de implementación** — Añadir primero las regresiones y comprobar que P-01 y P-02 detectan el fallo original. Reutilizar `BASE_IPC` como entero en `a3a62113`, sin tocar la normalización de `valor`. Volver a ejecutar las comprobaciones sobre el cambio final.
- **Riesgos, supuestos y dependencias** — Se usa el Bronze versionado de la tabla 76125 y una entrada sintética para el caso sin filtro. Las pruebas no dependen de la red ni de la fecha del equipo. La comparación P-03 exige la referencia al cuaderno de la base aprobada. Se requiere la imagen local `miinflacion-checks:r2` descrita en la guía del harness.

### Plan de pruebas

En `tests/test_notebook_base_ipc.py`, usar `ejecutar_celdas` y `BRONZE` del auxiliar protegido. Pasar una copia independiente de la entrada como `bronze` y los parámetros del filtro en cada ejecución. Usar solo celdas de importación, preparación, filtros y transformación (`aaf9dd01`, `413fc619`, `723bd18e`, `56260dca`, `63527f12`, `6c8b4152` y `a3a62113`); no ejecutar celdas de configuración, descarga o exportación. Para P-03 usar `base=True` con las mismas entradas y celdas.

| Caso y criterio | Entradas o datos de prueba | Resultado esperado y tolerancia |
| --- | --- | --- |
| `P-01` / `AC-01` | `data/raw/ipc_nacional_2026-12-10.csv` leído como texto. Filtro activo, `FECHA_INICIO = "2026M01"` y `FECHA_FIN = "2026M10"`. | 240 filas (6 grupos × 10 meses × 4 medidas), exactamente los meses `2026-01` a `2026-10`, y único valor entero `2025` en `base_ipc`. |
| `P-02` / `AC-02` | Entrada controlada en memoria con la cabecera de la tabla 76125 y dos filas de `01 Alimentos y bebidas no alcohólicas`, medida `Índice`: `2024M12` con `97,5` y `2026M01` con `102,5`. `LIMITAR_PERIODO_DATOS = False`. | Ambas filas, con meses `2024-12` y `2026-01` y valores `97.5` y `102.5`, respectivamente; único valor entero `2025` en `base_ipc`. Sin tolerancia. |
| `P-03` / `AC-03` | Mismo Bronze para el cuaderno actual y el de la base; filtro activo, `FECHA_INICIO = "2025M01"` y `FECHA_FIN = None`. Ordenar ambas salidas por la clave Silver. | 528 registros exactamente iguales, siete columnas en el mismo orden, cuatro medidas y ninguna clave duplicada. Sin tolerancia numérica para la misma entrada. |

Developer y Reviewer solicitan por separado el permiso puntual para `python -I -B .opencode/run_checks.py all` en sus sesiones. Para aislar las regresiones pueden solicitar `python -I -B .opencode/run_checks.py notebook`. El Planner coteja referencia, huellas, versiones, imagen e integridad antes de registrar resultados.

## 2. Aprobación de la especificación

Persona: José Manuel

Fecha: 2026-12-21

Revisión aprobada: R3

Referencia a la aprobación: Mensaje de José Manuel en Codex tras presentar la sección 1 de la TASK-13 R3 en issue-13-base-ipc-silver-r3. «Apruebo la especificación de la TASK-13 R3.»

## 3. Resultado de implementación

- **Commit inicial de la especificación** — c5a1c4db82c7b14224e2e72e35b9547058e08759, verificado con `scope`.
- **Ejecución autorizada y número de ciclo** — Ciclo 1 de R3. Developer y Reviewer autorizados por José Manuel en la conversación de reanudación de 2026-12-21 exclusivamente para ejecutar `python -I -B .opencode/run_checks.py all` con permisos puntuales nativos de OpenCode.
- **Resumen y archivos afectados** — Recuperados de R2: `notebooks/01_eda_ipc.ipynb` (celda `a3a62113`) y alta `tests/test_notebook_base_ipc.py` (125 líneas). `tasks/TASK-13.md` recoge el seguimiento del Planner.
- **Commit o diff que identifica el cambio**, incluidos los archivos nuevos cuando proceda — Commit de implementación publicado en el PR #17: `653daaeaeff23c19bda2f4999221b7699651bb09`; commit integrado en `main`: `9d9a18b412408fa80bcf6e2dcc46d04174dd115e`. Diff: `notebooks/01_eda_ipc.ipynb` usa `silver['base_ipc'] = BASE_IPC` con comentario explicativo y conserva `astype(int)`; alta de `tests/test_notebook_base_ipc.py` con P-01 a P-03. `review_sha256`: `1d3a4c5747271f92c421ff712cfe35b1e5fce05a03754f90d9e53ff157b3441b`; sin eliminaciones.
- **Comandos y comprobaciones ejecutados, con sus resultados reales** — Diagnóstico previo: P-01 y P-02 fallaron como se esperaba antes de recuperar el cuaderno corregido y P-03 pasó. Ciclo 1: Developer y Reviewer ejecutaron por separado `python -I -B .opencode/run_checks.py all` con resultado `PASSED`, salida `0`; Pytest `4 passed` (1.54 s Developer; 0.96 s Reviewer); Ruff `All checks passed!`; `integrity: OK`; `cleanup: OK`. Ambos JSON coinciden en HEAD, `spec_commit`, `review_sha256`, `sha256`, imagen, versiones, referencia y resultados. `reference.commit`: `b9b72012a9431f5b5582a40e78cd25040853386f`; `reference.sha256`: `690da2101cd13f710ce0f2b06869c980e5790868c84461c2328546eef765d41f`.
- **Evidencia Docker del Developer**, si aplica — Ciclo 1. JSON final: `result=PASSED`, `exit=0`, `branch=issue-13-base-ipc-silver-r3`, `head=c5a1c4db82c7b14224e2e72e35b9547058e08759`, `spec_commit=c5a1c4db82c7b14224e2e72e35b9547058e08759`, `review_sha256=1d3a4c5747271f92c421ff712cfe35b1e5fce05a03754f90d9e53ff157b3441b`, `sha256=2fe2f6fd2f3183b8eba3262e88780f0c16643e8ce5ea6ed45b4213396319a480`, `image=sha256:75e742a345855f3cf353b52ebbb1b8ddeb9f52ee90b857f02722d9f9647d475a`, `python=3.14.5`, `pytest=9.2.0`, `ruff=0.17.6`, `checks.pytest=PASSED (exit 0)`, `checks.ruff=PASSED (exit 0)`, `reference.commit=b9b72012a9431f5b5582a40e78cd25040853386f`, `reference.sha256=690da2101cd13f710ce0f2b06869c980e5790868c84461c2328546eef765d41f`, `untracked=["tests/test_notebook_base_ipc.py"]`, `deleted=[]`, `integrity=OK`, `cleanup=OK`.
- **Incidencias, desviaciones y correcciones** — Sin incidencias ni desviaciones de alcance. La salida de Pytest es agregada (`4 passed`); el Reviewer comprobó por lectura las aserciones de P-01 a P-03 y el alcance de AC-04.
- **Cambios de alcance, criterios o pruebas y referencia a su nueva aprobación**, si corresponde — Ninguno; se conservan las secciones 1 y 2, las rutas aprobadas y las pruebas protegidas.
- **Último estado válido y condición para reanudar**, si hay un bloqueo — Sin bloqueo. Revisión local favorable, CI satisfactoria y cambio integrado en `main`; ver sección 5.

## 4. Revisión independiente

| Criterio | Resultado del Developer y evidencia | Resultado del Reviewer y evidencia |
| --- | --- | --- |
| `AC-01` | CUMPLE. P-01 cubierto por `run_checks.py all` (`4 passed`, salida 0): 240 filas, meses 2026-01 a 2026-10 y `base_ipc` entero único 2025. | CUMPLE. Leyó P-01 y ejecutó `run_checks.py all` de forma independiente (`4 passed`, salida 0); mismos resultados y JSON coincidente. |
| `AC-02` | CUMPLE. P-02 cubierto por `run_checks.py all`: dos filas 2024-12 y 2026-01, valores 97.5 y 102.5, `base_ipc` entero 2025. | CUMPLE. Leyó P-02 y ejecutó `run_checks.py all` de forma independiente; sin fallos. |
| `AC-03` | CUMPLE en local. P-03 cubierto por `run_checks.py all`: 528 filas, siete columnas en orden, cuatro medidas, clave única e igualdad exacta con la base; `reference.commit=b9b72012a9431f5b5582a40e78cd25040853386f`, `reference.sha256=690da2101cd13f710ce0f2b06869c980e5790868c84461c2328546eef765d41f`. | CUMPLE. Repitió P-03 de forma independiente con la misma referencia y huellas; CI del PR #17 verificada: Pytest y Ruff `SUCCESS`. |
| `AC-04` | CUMPLE por inspección del diff: comentario en `a3a62113`, asignación `silver['base_ipc'] = BASE_IPC`, pruebas documentadas y rutas protegidas intactas. | CUMPLE. Revisó `notebooks/01_eda_ipc.ipynb` (celdas `aaf9dd01`, `413fc619`, `723bd18e`, `56260dca`, `63527f12`, `6c8b4152` y `a3a62113`), leyó íntegramente `tests/test_notebook_base_ipc.py` y comprobó alcance y pruebas protegidas. |

- **Revisión de la especificación y commit o diff comprobado** — Revisión R3, `spec_commit` `c5a1c4db82c7b14224e2e72e35b9547058e08759`, base `b9b72012a9431f5b5582a40e78cd25040853386f`. Diff de producto: cambio en celda `a3a62113` y alta de `tests/test_notebook_base_ipc.py`; `tasks/TASK-13.md` es seguimiento del Planner. Sin cambios en `tests/test_ipc_silver.py` ni en el workflow.
- **Comprobaciones independientes y resultados reales** — Developer: `run_checks.py all` `PASSED` (Pytest `4 passed` en 1.54 s; Ruff `All checks passed!`). Reviewer: `run_checks.py all` `PASSED` (Pytest `4 passed` en 0.96 s; Ruff `All checks passed!`). Ambos con `exit=0`, `integrity=OK`, `cleanup=OK`, misma imagen y versiones.
- **Evidencia Docker del Reviewer**, si aplica — Ciclo 1. JSON final independiente: `result=PASSED`, `exit=0`, `head=c5a1c4db82c7b14224e2e72e35b9547058e08759`, `spec_commit=c5a1c4db82c7b14224e2e72e35b9547058e08759`, `review_sha256=1d3a4c5747271f92c421ff712cfe35b1e5fce05a03754f90d9e53ff157b3441b`, `sha256=2fe2f6fd2f3183b8eba3262e88780f0c16643e8ce5ea6ed45b4213396319a480`, `image=sha256:75e742a345855f3cf353b52ebbb1b8ddeb9f52ee90b857f02722d9f9647d475a`, `reference.commit=b9b72012a9431f5b5582a40e78cd25040853386f`, `reference.sha256=690da2101cd13f710ce0f2b06869c980e5790868c84461c2328546eef765d41f`, `checks.pytest=PASSED (exit 0)`, `checks.ruff=PASSED (exit 0)`, `untracked=["tests/test_notebook_base_ipc.py"]`, `deleted=[]`, `integrity=OK`, `cleanup=OK`. Coincide con el cambio revisado y con la ejecución del Developer.
- **Hallazgos y comprobaciones pendientes** — Sin hallazgos ni incidencias. CI del PR #17 verificada: Pytest y Ruff `SUCCESS`.
- **Resultado local en REVIEWING** — Revisión local favorable: AC-01 a AC-04 cumplen en la verificación local y en la CI; diff dentro del alcance, sin desviaciones ni eliminaciones; CI satisfactoria.
- **Autorización de publicación del borrador** — José Manuel, 2026-12-21, mensaje «Sí» en la conversación tras presentar el resultado de la revisión local y solicitar autorización para publicar el borrador. Alcance: rama `issue-13-base-ipc-silver-r3` de `ErnesGS/MiInflacion`; archivos `notebooks/01_eda_ipc.ipynb`, `tests/test_notebook_base_ipc.py` y `tasks/TASK-13.md`; commit, publicación de la rama y apertura de PR en borrador contra `main`. Los permisos puntuales de OpenCode se solicitan por separado.
- **Borrador y CI** — PR #17: https://github.com/ErnesGS/MiInflacion/pull/17. `verify-ci` verificado: `{"pr": 17, "state": "OPEN", "draft": true, "branch": "issue-13-base-ipc-silver-r3", "head": "653daaeaeff23c19bda2f4999221b7699651bb09", "base": "b9b72012a9431f5b5582a40e78cd25040853386f", "run": 50846508002, "attempt": 1, "run_sha": "653daaeaeff23c19bda2f4999221b7699651bb09", "run_base": "b9b72012a9431f5b5582a40e78cd25040853386f", "merge_candidate": "e2b99dfbb35676d2a2439306d526566f5ff5c61a", "checks": {"Pytest": "SUCCESS", "Ruff": "SUCCESS"}, "result": "PASSED"}`. El HEAD revisado coincide con la CI y con la rama publicada.
- **Veredicto del Reviewer** — `APPROVED` para el cambio revisado en la rama `issue-13-base-ipc-silver-r3`, ciclo 1 de R3, HEAD `653daaeaeff23c19bda2f4999221b7699651bb09`, con referencia a la CI verificada del PR #17 (ejecución `50846508002`, intento `1`, Pytest y Ruff `SUCCESS`). Sin hallazgos ni pendientes.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** — José Manuel, 2026-12-21, mensaje «si» en la conversación tras presentar el veredicto `APPROVED` del Reviewer y la CI satisfactoria. Cambio revisado: HEAD `653daaeaeff23c19bda2f4999221b7699651bb09`, base `b9b72012a9431f5b5582a40e78cd25040853386f`.
- **PR vinculados al issue** — PR original #17: https://github.com/ErnesGS/MiInflacion/pull/17 (rama `issue-13-base-ipc-silver-r3`, HEAD `653daaeaeff23c19bda2f4999221b7699651bb09`, integrado en `main` mediante `9d9a18b412408fa80bcf6e2dcc46d04174dd115e`).
- **Revisión del PR por otros integrantes**, si se solicita — No solicitada; sin revisiones de compañeros.
- **Confirmación previa al merge humano** — El HEAD `653daaeaeff23c19bda2f4999221b7699651bb09` coincide con la CI satisfactoria (ejecución `50846508002`, Pytest y Ruff `SUCCESS`), el veredicto `APPROVED` y la aprobación final humana.
- **Integración** — `2026-12-21T16:38:57Z`, commit integrado `9d9a18b412408fa80bcf6e2dcc46d04174dd115e` (PR #17, base `main` `b9b72012a9431f5b5582a40e78cd25040853386f`). El diff frente a la base aprobada coincide con el cambio revisado.
- **Evidencias adicionales o ficha de entrega académica**, si corresponde — No se requiere evidencia adicional.
- **Aprendizajes que convenga conservar** — Las regresiones de notebooks con referencia a la base aprobada permiten verificar la transformación Silver en Docker sin depender de la red.
