# TASK-13 — Corregir `base_ipc` en Silver

Issue: #13

- **Estado** — `AWAITING_APPROVAL`.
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

- **Commit inicial de la especificación** — Anota el SHA verificado por `scope` después de registrar la ficha.
- **Ejecución autorizada y número de ciclo** —
- **Resumen y archivos afectados** —
- **Commit o diff que identifica el cambio**, incluidos los archivos nuevos cuando proceda —
- **Comandos y comprobaciones ejecutados, con sus resultados reales** —
- **Evidencia Docker del Developer**, si aplica — Ciclo y JSON final con HEAD, `sha256`, `review_sha256`, imagen y resultados.
- **Incidencias, desviaciones y correcciones** —
- **Cambios de alcance, criterios o pruebas y referencia a su nueva aprobación**, si corresponde —
- **Último estado válido y condición para reanudar**, si hay un bloqueo —

## 4. Revisión independiente

| Criterio | Resultado del Developer y evidencia | Resultado del Reviewer y evidencia |
| --- | --- | --- |
| `AC-01` | Pendiente. | Pendiente. |
| `AC-02` | Pendiente. | Pendiente. |
| `AC-03` | Pendiente. | Pendiente. |
| `AC-04` | Pendiente. | Pendiente. |

- **Revisión de la especificación y commit o diff comprobado** —
- **Comprobaciones independientes y resultados reales** —
- **Evidencia Docker del Reviewer**, si aplica — Ciclo, JSON final independiente y correspondencia con el cambio revisado.
- **Hallazgos y comprobaciones pendientes** —
- **Resultado local en REVIEWING** — Criterios, diff, incidencias y CI pendiente.
- **Autorización de publicación del borrador** — Persona, fecha, referencia, rama y cambio autorizado. Separar de los permisos puntuales de OpenCode.
- **Borrador y CI** — Al cerrar, conserva el enlace del PR y el JSON de `verify-ci` con HEAD, base, ejecución, intento y trabajos. Indica el SHA probado si se conoce.
- **Veredicto del Reviewer** — Pendiente. Registrar `APPROVED`, `REJECTED` o `BLOCKED` y la referencia al informe.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** — Persona, fecha, referencia al cambio revisado y a la aprobación.
- **PR vinculados al issue** — Referencias a los PR y a las revisiones del cambio que cubren.
- **Revisión del PR por otros integrantes**, si se solicita — Referencia y observaciones.
- **Confirmación previa al merge humano** — El HEAD coincide con la CI, el veredicto y la aprobación final.
- **Integración** — Fecha y commit integrado.
- **Evidencias adicionales o ficha de entrega académica**, si corresponde —
- **Aprendizajes que convenga conservar** —
