# TASK-19 — Unificar extracción y normalización de códigos ECOICOP

Issue: #19

- **Estado** — `COMPLETED`.
- **Asignación y colaboradores** — Issue sin asignar.
- **Avisos de inicio en GitHub** — [Aviso de inicio](https://github.com/ErnesGS/MiInflacion/issues/19#issuecomment-8013057880), por `jpastorlledo`, verificado en `/implement`. Cubre la normalización y validación del issue. Por indicación de José Manuel no se publicó un comentario adicional sobre el ajuste de la prueba de R2.
- **Ramas de trabajo** — R2: `issue-19-normalizacion-codigos-r2`, local. R1: `issue-19-normalizacion-codigos`, conservada.
- **Hito u objetivo relacionado** — Corregir la carga y la normalización de grupos ECOICOP del IPC en EDA y Silver.
- **Requisitos académicos** — [`ACA-A01-01`](../docs/requisitos_academicos.md#actividad-1-python-fuentes-de-datos-eda-y-limpieza): generación y validación reproducibles de Silver (`AC-01` a `AC-04`).

## 1. Especificación

Revisión: R2

Rama Git: issue-19-normalizacion-codigos-r2

Base Git: 0f7a23c9e3d1eaa267317159698585defac02d97

### Petición y objetivo

Resolver el [issue #19](https://github.com/ErnesGS/MiInflacion/issues/19) con una extracción y normalización común de códigos ECOICOP entre EDA y Silver. Aceptar `011` como `11`, conservar el nombre de la categoría, verificar que la carga contiene los seis grupos acordados y mantener el resultado de Silver con el Bronze versionado.

### Contexto

El EDA reconoce `011` como variante de `11`, de acuerdo con la [metodología](../docs/metodologia.md#2-fuente-y-grupos-seleccionados) y la [decisión de limpieza](../docs/entregas/01_python.md#6-decisiones-de-limpieza). La ruta de CI en la base filtra por etiqueta completa antes de normalizar y puede perder esas filas. R1 (`spec_commit` `f85e4d84c42ccd9196fae2416bb69ccec410b026`) quedó `REJECTED`: Developer y Reviewer obtuvieron Ruff satisfactorio y 7 pruebas Pytest superadas, pero la exigencia de los seis grupos impidió que la regresión protegida de `base_ipc` probara dos observaciones sintéticas del grupo `01`. R2 mantiene la validación y adapta solo esa prueba para que aporte una carga completa sin cambiar su propósito.

### Alcance

- **Incluido** — Definir en `413fc619` una constante con el mapa existente (`010`→`10`, `011`→`11`, `012`→`12`, `013`→`13`) y una función común de extracción del código original, código normalizado y categoría. Reutilizarla en `723bd18e` (selección de grupos), `a3a62113` (Silver) e `ipc-04` (EDA). En `723bd18e`, seleccionar por código normalizado y por la categoría esperada. Exigir los seis grupos `01`, `02`, `04`, `07`, `09` y `11` antes del filtro de período, incluso con `LIMITAR_PERIODO_DATOS = False`. Añadir las cuatro regresiones de códigos de R1.
- **Ajuste puntual de prueba protegida** — En `tests/test_notebook_base_ipc.py` se propone modificar únicamente `test_p02_base_ipc_sin_filtro_con_mes_anterior`. Conservar las dos observaciones originales del grupo `01` y añadir una observación `Índice` en `2026M01` con total `100,0` y etiqueta oficial para cada uno de los otros cinco grupos. Mantener la llamada a Silver sin filtro de período. Aplicar las aserciones originales de cantidad, meses, valores y base a las filas del grupo `01`; conservar la comprobación de tipo entero de `base_ipc`. No cambia el propósito, los resultados esperados para `01` ni la tolerancia de la prueba.
- **Fuera de alcance** — Excepciones a la validación según el origen, el filtro de período o el tamaño de la muestra; cambios a grupos, medidas, calendario, cálculos, gráficos, esquema o datos versionados; otros cambios en pruebas existentes; cambios en `.github/workflows/ci.yml`, IDs u orden de celdas, documentación, dependencias o harness.
- **Archivos autorizados tras el registro de R2** — `notebooks/01_eda_ipc.ipynb`, alta de `tests/test_notebook_codigos_ipc.py` y modificación puntual de `tests/test_notebook_base_ipc.py` según lo anterior.

Rutas Git: ["notebooks/01_eda_ipc.ipynb", "tests/test_notebook_base_ipc.py", "tests/test_notebook_codigos_ipc.py"]

- **Especificaciones y pruebas aprobadas que deben conservarse** — Mantener las seis categorías de la metodología, el contrato de `tests/test_ipc_silver.py` y su contenido sin cambios, P-01 y P-03 de `tests/test_notebook_base_ipc.py` sin cambios y el objetivo de su P-02. Mantener la secuencia de CI: `11ccc671`, `aaf9dd01`, `413fc619`, `84d10951`, `723bd18e`, `56260dca`, `63527f12`, `6c8b4152`, `a3a62113` y `bc138bbb`.

### Criterios de aceptación

| ID | Resultado esperado | Cómo se comprueba y qué evidencia se guarda |
| --- | --- | --- |
| `AC-01` | La extracción y normalización son comunes a EDA y Silver. Ambas rutas aceptan `011 Restaurantes y servicios de alojamiento` como `11` y conservan la categoría. | P-01 y P-02 de TASK-19; resultados de los roles y de CI. |
| `AC-02` | Antes del filtro de período, la carga exige los seis grupos y un `ValueError` identifica los códigos ausentes. El Bronze versionado pasa la validación. | P-03 y P-04 de TASK-19, más inspección de la ubicación de la comprobación; resultados de los roles y de CI. |
| `AC-03` | Silver conserva el resultado exacto de la base en la ventana habitual: 528 filas, siete columnas en orden, cuatro medidas, clave única y `base_ipc = 2025` entero. Sin filtro de período, las dos observaciones originales del grupo `01` conservan meses, valores y base. | P-05 y P-06 de TASK-19; ejecutar todas las regresiones de `tests/test_notebook_base_ipc.py` y el contrato Silver. Conservar resultados de los roles, CI y referencia del notebook base. |
| `AC-04` | El diff se limita a las rutas autorizadas y el cambio en la prueba existente se limita al ajuste descrito. El código explica entradas, normalización, valores ausentes y comprobación de grupos con comentarios y docstrings donde hagan falta. | El Reviewer inspecciona el diff completo y el alta, y registra rutas, celdas y líneas revisadas. |

### Plan y riesgos

- **Pasos de implementación** — Recuperar solo el trabajo permitido de R1 en esta rama, sin trasladar la ficha ni restaurar cambios en bloque. Añadir primero las regresiones nuevas y comprobar que la P-02 y la P-03 de TASK-19 detectan en la base el defecto que motivó el issue. Completar la prueba de `base_ipc` con la cesta sintética y reproducir los cambios del cuaderno dentro del alcance. Ejecutar todas las comprobaciones sobre el cambio final. El Reviewer verifica, además, que no se ha debilitado la prueba de `base_ipc` ni añadido un bypass a la validación.
- **Riesgos, supuestos y dependencias** — Se conserva el formato de etiqueta que reconocía el EDA: código de 2 a 3 dígitos, espacio y nombre. Las cinco observaciones adicionales solo completan los grupos del sintético; no sustituyen las observaciones originales. Los tests locales usan datos sintéticos y el Bronze versionado, sin red, sobre la imagen del harness y con la referencia del notebook en la base aprobada.

### Plan de pruebas

Las pruebas nuevas usan `ejecutar_celdas` y `BRONZE` del auxiliar protegido; no ejecutan celdas de descarga, escritura ni magias.

| Caso y criterio | Entradas o datos de prueba | Resultado esperado y, si procede, tolerancia |
| --- | --- | --- |
| `P-01` / `AC-01` | DataFrame de seis filas, una por grupo, con etiqueta `011 Restaurantes y servicios de alojamiento` para `11`, medida `Índice`, período `2025M01` y total `100,0`. Ejecutar `aaf9dd01`, `413fc619` e `ipc-04`. | Seis filas en `muestra` con códigos `01`, `02`, `04`, `07`, `09`, `11`; la fila de restaurantes conserva `codigo_ine = "011"`, `codigo = "11"` y la categoría esperada. Exacto. |
| `P-02` / `AC-01` | Sintético de P-01 en la ruta Silver hasta `a3a62113`, sin filtro de período. | Seis filas, los seis códigos normalizados y la categoría esperada de `11`. Exacto. |
| `P-03` / `AC-02` | Sintético sin grupo `11`; ejecutar `aaf9dd01`, `413fc619` y `723bd18e`, antes de filtrar períodos. | `ValueError` que identifica el código ausente `11`. |
| `P-04` / `AC-02` | Bronze versionado leído como texto y ventana habitual (`LIMITAR_PERIODO_DATOS = True`, `FECHA_INICIO = "2025M01"`, `FECHA_FIN = None`). | La carga termina y Silver contiene exactamente los seis códigos y sus categorías esperadas. |
| `P-05` / `AC-03` | P-02 de `tests/test_notebook_base_ipc.py`: dos observaciones `Índice` de `01` en `2024M12` y `2026M01` con totales `97,5` y `102,5`, más las cinco observaciones adicionales; sin filtro de período. | Para `01`, exactamente dos filas: meses `2024-12` y `2026-01`, valores `97.5` y `102.5`, base `2025` en ambas y tipo entero en `base_ipc`. Sin tolerancia. |
| `P-06` / `AC-03` | P-01 y P-03 de `tests/test_notebook_base_ipc.py` sin cambios y `tests/test_ipc_silver.py` intacto. | Base entera 2025, ventana y contrato Silver vigentes e igualdad exacta frente al cuaderno de la base para la ventana habitual. |

Developer y Reviewer solicitan por separado permiso puntual para `python -I -B .opencode/run_checks.py all`. El Planner coteja el cambio, referencia de base, imagen, huellas, versiones, resultados e integridad antes de pasar a un borrador autorizado.

## 2. Aprobación de la especificación

Persona: José Manuel

Fecha: 2026-12-28

Revisión aprobada: R2

Referencia a la aprobación: Mensaje «Apruebo la sección 1» de José Manuel en la conversación, tras la presentación de `tasks/TASK-19.md` R2 con la rama `issue-19-normalizacion-codigos-r2`, la base `0f7a23c9e3d1eaa267317159698585defac02d97`, las rutas y el ajuste puntual de la prueba de `base_ipc`.

## 3. Resultado de implementación

- **Commit inicial de la especificación** — `bd2d7ef48146979d65d9662984ccd37309ffaafb`, verificado con `scope`.
- **Ejecución autorizada y número de ciclo** — Ciclo 2 (R2), delegación inicial al Developer el 2026-12-28 tras comprobar la aprobación de José Manuel y el registro de la especificación. La delegación se lanzó con el permiso puntual de OpenCode; las ediciones y comprobaciones se autorizan por separado en la sesión del Developer.
- **Resumen y archivos afectados** — `notebooks/01_eda_ipc.ipynb` centraliza la extracción y normalización de códigos (celdas `413fc619`, `723bd18e`, `ipc-04`, `a3a62113`) y exige los seis grupos antes del filtro de período. Se añade `tests/test_notebook_codigos_ipc.py` (P-01 a P-04). En `tests/test_notebook_base_ipc.py` solo cambia P-02: se añade una observación por grupo faltante y se conservan las comprobaciones originales sobre `01` y el tipo entero de la base.
- **Commit o diff que identifica el cambio**, incluidos los archivos nuevos cuando proceda — Commit de implementación publicado en el PR #20: `bf3acd9bcf7fa3193875347bb19686b0bf36c970`, sobre `spec_commit` `bd2d7ef48146979d65d9662984ccd37309ffaafb`. Commit integrado en `main`: `704ea3c79fac44c2c0a9803a60b474ba4531d285`. El diff frente a la base aprobada coincide con el revisado: `notebooks/01_eda_ipc.ipynb` (blob `784570a`), `tests/test_notebook_base_ipc.py` (blob `2545ada`), alta `tests/test_notebook_codigos_ipc.py` (blob `61e7ae5`) y seguimiento en `tasks/TASK-19.md`; `review_sha256` `007443322bbf53159df9f1d48f80cde349b85a1a12516d8ac5970c85500c715b`, sin bajas.
- **Comandos y comprobaciones ejecutados, con sus resultados reales** — Developer: diagnóstico `python -I -B .opencode/run_checks.py notebook` sobre la base más las pruebas nuevas: 5 pasan y fallan P-02 (se pierde `011`) y P-03 (no se detecta el grupo ausente), como se esperaba. Ejecución final `python -I -B .opencode/run_checks.py all`: 8 pruebas Pytest aprobadas, Ruff aprobado y salida 0.
- **Evidencia Docker del Developer**, si aplica — Ciclo 2. Informe directo «Implementar TASK-19 R2». El JSON final de `all` coincide íntegramente con el de la ejecución independiente, conservado en la sección 4.
- **Incidencias, desviaciones y correcciones** — La primera comprobación conjunta detectó Ruff `I001` en los imports del archivo nuevo; se corrigió y la comprobación final pasó. Se resolvió la regresión de `base_ipc` de R1 sin introducir excepciones a la validación.
- **Cambios de alcance, criterios o pruebas y referencia a su nueva aprobación**, si corresponde — Únicamente el ajuste del sintético y del ámbito de las aserciones de P-02 de `tests/test_notebook_base_ipc.py` autorizado en las secciones 1 y 2 de R2. Sin desviaciones.
- **Último estado válido y condición para reanudar**, si hay un bloqueo — Sin bloqueo. Revisión local favorable, CI satisfactoria y cambio integrado en `main`; ver sección 5.

## 4. Revisión independiente

| Criterio | Resultado del Developer y evidencia | Resultado del Reviewer y evidencia |
| --- | --- | --- |
| `AC-01` | P-01 y P-02 aprobadas: ambas rutas normalizan `011` a `11` y conservan la categoría. | Conforme por diff y ejecución independiente de P-01 y P-02. |
| `AC-02` | P-03 y P-04 aprobadas: la carga identifica el grupo ausente y pasa con el Bronze versionado. | Conforme: validación antes del filtro de período, sin excepciones; P-03 y P-04 aprobadas. |
| `AC-03` | P-05 y P-06 aprobadas: regresión de `base_ipc` y resultado Silver exacto respecto a la base. | Conforme: P-02 preexistente conserva meses, valores y base entera del grupo `01`; base de referencia y contrato Silver aprobados. |
| `AC-04` | Diff limitado a las tres rutas de producto, con comentarios y docstrings. | Conforme: cuatro celdas, alta y función P-02 revisadas; sin cambios de IDs, orden, gráficos, workflow o pruebas restantes. |

- **Revisión de la especificación y commit o diff comprobado** — R2, ciclo 2, base `0f7a23c9e3d1eaa267317159698585defac02d97`. Reviewer cotejó `branch-diff`, `work-diff`, las secciones de aprobación y el alta de la prueba; Planner revalidó `scope`, `identity`, estado e índice.
- **Comprobaciones independientes y resultados reales** — Reviewer: `python -I -B .opencode/run_checks.py all`, 8 pruebas Pytest aprobadas, Ruff aprobado, salida 0. Coinciden con Developer la rama, HEAD, registro, `review_sha256`, `sha256`, imagen, versiones, entradas, referencia y resultados; ambos informes acreditan integridad y limpieza `OK`. Referencia de notebook igual a la base aprobada.
- **Evidencia Docker del Reviewer**, si aplica — Ciclo 2, informe directo «Revisar TASK-19 R2». JSON final, idéntico al de la ejecución separada del Developer:

```json
{"check":"all","result":"PASSED","exit":0,"reference":{"commit":"0f7a23c9e3d1eaa267317159698585defac02d97","sha256":"2a47b5b9467ccd83f2b6282c9829f4b3199e0535cd1b7137df25b7ed9ba0e465"},"branch":"issue-19-normalizacion-codigos-r2","head":"bd2d7ef48146979d65d9662984ccd37309ffaafb","spec_commit":"bd2d7ef48146979d65d9662984ccd37309ffaafb","review_sha256":"33ea95d186ce5c8b08eaec669c7c8abbbd28f7ee230e1aa7ae550884909b9946","sha256":"1d6480474688f5bf1d6c8de0bbb648fef24dbf26bcb9a3f4ec9b9865f06a17be","image":"sha256:75e742a345855f3cf353b52ebbb1b8ddeb9f52ee90b857f02722d9f9647d475a","python":"3.14.5","pytest":"9.2.0","ruff":"0.17.6","checks":{"pytest":{"exit":0,"result":"PASSED","inputs":[".opencode/notebook_checks.py","baseline/01_eda_ipc.ipynb","data/raw/ipc_nacional_2026-12-10.csv","data/silver/ipc_nacional_grupos_2026-12-10.csv","notebooks/01_eda_ipc.ipynb","tests/test_ipc_silver.py","tests/test_notebook_base_ipc.py","tests/test_notebook_codigos_ipc.py"]},"ruff":{"exit":0,"result":"PASSED","inputs":["tests/test_ipc_silver.py","tests/test_notebook_base_ipc.py","tests/test_notebook_codigos_ipc.py"]}},"untracked":["tests/test_notebook_codigos_ipc.py"],"deleted":[],"integrity":"OK","cleanup":"OK"}
```

### Revalidación tras restaurar el cuaderno (ciclo 2)

El diff normalizado del cuaderno coincide con el revisado (`9d9393a..784570a`), sin cambios de salidas, contadores o metadatos. La prueba base mantiene `f378868..2545ada` y el alta de códigos se leyó íntegramente. El nuevo aviso de Git sobre LF y CRLF explica por qué, aun recuperando el mismo diff, cambiaron las huellas de la copia local. Developer y Reviewer ejecutaron de nuevo `python -I -B .opencode/run_checks.py all` por separado y sin cambios intermedios: 8 pruebas Pytest aprobadas y Ruff aprobado, salida 0, integridad y limpieza `OK`. El Planner cotejó `identity`, rama, registro, HEAD, el manifiesto, la imagen, las versiones y la referencia de base. Este resultado sustituye al anterior para la huella restaurada.

JSON final coincidente de las entregas directas «Revalidar las pruebas de R2» y «Verificar el cuaderno restaurado»:

```json
{"check":"all","result":"PASSED","exit":0,"reference":{"commit":"0f7a23c9e3d1eaa267317159698585defac02d97","sha256":"2a47b5b9467ccd83f2b6282c9829f4b3199e0535cd1b7137df25b7ed9ba0e465"},"branch":"issue-19-normalizacion-codigos-r2","head":"bd2d7ef48146979d65d9662984ccd37309ffaafb","spec_commit":"bd2d7ef48146979d65d9662984ccd37309ffaafb","review_sha256":"007443322bbf53159df9f1d48f80cde349b85a1a12516d8ac5970c85500c715b","sha256":"48c0fccd262752c2f1500e7f8f5e65a579d0e1d7463fa6c17d30915c6cddb7de","image":"sha256:75e742a345855f3cf353b52ebbb1b8ddeb9f52ee90b857f02722d9f9647d475a","python":"3.14.5","pytest":"9.2.0","ruff":"0.17.6","checks":{"pytest":{"exit":0,"result":"PASSED","inputs":[".opencode/notebook_checks.py","baseline/01_eda_ipc.ipynb","data/raw/ipc_nacional_2026-12-10.csv","data/silver/ipc_nacional_grupos_2026-12-10.csv","notebooks/01_eda_ipc.ipynb","tests/test_ipc_silver.py","tests/test_notebook_base_ipc.py","tests/test_notebook_codigos_ipc.py"]},"ruff":{"exit":0,"result":"PASSED","inputs":["tests/test_ipc_silver.py","tests/test_notebook_base_ipc.py","tests/test_notebook_codigos_ipc.py"]}},"untracked":["tests/test_notebook_codigos_ipc.py"],"deleted":[],"integrity":"OK","cleanup":"OK"}
```

- **Hallazgos y comprobaciones pendientes** — Sin hallazgos ni incumplimientos. CI del PR #20 verificada: Pytest y Ruff `SUCCESS`.
- **Resultado local en REVIEWING** — Favorable para `AC-01` a `AC-04` en la huella restaurada `007443322bbf53159df9f1d48f80cde349b85a1a12516d8ac5970c85500c715b`; CI satisfactoria y revisión definitiva `APPROVED`.
- **Autorización de publicación del borrador** — José Manuel, 2026-12-28, mensaje «Si» en respuesta a la solicitud de publicar la versión restaurada, revisada con `review_sha256` `007443322bbf53159df9f1d48f80cde349b85a1a12516d8ac5970c85500c715b`. Destino: `ErnesGS/MiInflacion`, rama `issue-19-normalizacion-codigos-r2`, PR en borrador hacia `main` vinculado al issue #19. No autoriza integrar. Los permisos puntuales de OpenCode son independientes.
- **Borrador y CI** — PR #20: https://github.com/ErnesGS/MiInflacion/pull/20. `verify-ci` verificado antes del merge: `{"pr": 20, "state": "OPEN", "draft": true, "branch": "issue-19-normalizacion-codigos-r2", "head": "bf3acd9bcf7fa3193875347bb19686b0bf36c970", "base": "0f7a23c9e3d1eaa267317159698585defac02d97", "run": 52388550041, "attempt": 1, "run_sha": "bf3acd9bcf7fa3193875347bb19686b0bf36c970", "run_base": "0f7a23c9e3d1eaa267317159698585defac02d97", "merge_candidate": "20c5d4f9115c14bb8c1a880424619a96d1a4479c", "checks": {"Pytest": "SUCCESS", "Ruff": "SUCCESS"}, "result": "PASSED"}`. La ejecución corresponde al HEAD revisado y a la base aprobada; Pytest (job `162046925676`) y Ruff (job `162046925233`) figuran en `SUCCESS` en la misma ejecución. La evidencia conservada se contrastó tras el merge con `pr-checks 20` y `run-view 52388550041`, que mantienen ambos trabajos en `SUCCESS`.
- **Veredicto del Reviewer** — `APPROVED` para el HEAD `bf3acd9bcf7fa3193875347bb19686b0bf36c970` de la rama `issue-19-normalizacion-codigos-r2`, PR #20 en borrador hacia `main`, tras verificar `AC-01` a `AC-04` y la CI satisfactoria (ejecución `52388550041`, intento `1`, Pytest y Ruff `SUCCESS`). Sin hallazgos ni pendientes.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** — José Manuel, 2026-12-29, mensaje «Ya está integrado el PR» en la conversación, tras la solicitud de aprobación final del HEAD `bf3acd9bcf7fa3193875347bb19686b0bf36c970`; el PR #20 se integró en `main` el mismo día.
- **PR vinculados al issue** — PR original #20: https://github.com/ErnesGS/MiInflacion/pull/20 (rama `issue-19-normalizacion-codigos-r2`, HEAD `bf3acd9bcf7fa3193875347bb19686b0bf36c970`, integrado en `main` mediante `704ea3c79fac44c2c0a9803a60b474ba4531d285`).
- **Revisión del PR por otros integrantes**, si se solicita — No solicitada; sin revisiones de compañeros.
- **Confirmación previa al merge humano** — El HEAD `bf3acd9bcf7fa3193875347bb19686b0bf36c970` coincide con la CI satisfactoria (ejecución `52388550041`, Pytest y Ruff `SUCCESS`), el veredicto `APPROVED` del Reviewer y la aprobación final humana. El diff integrado coincide con el revisado.
- **Integración** — `2026-12-29T18:50:02Z`, commit integrado `704ea3c79fac44c2c0a9803a60b474ba4531d285` (PR #20, base `main` `0f7a23c9e3d1eaa267317159698585defac02d97`). El diff entre el commit integrado y el HEAD revisado está vacío.
- **Evidencias adicionales o ficha de entrega académica**, si corresponde — No se requiere evidencia adicional.
- **Aprendizajes que convenga conservar** — El aviso de finales de línea de Git puede cambiar `review_sha256` sin cambiar el diff; conviene conservar ambas evidencias y revalidar sobre la huella final.
