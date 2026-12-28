# TASK-19 — Unificar extracción y normalización de códigos ECOICOP

Issue: #19

- **Estado** — `AWAITING_APPROVAL`.
- **Asignación y colaboradores** — Issue sin asignar.
- **Avisos de inicio en GitHub** — [Aviso de inicio de R1](https://github.com/ErnesGS/MiInflacion/issues/19#issuecomment-8013057880), por `jpastorlledo`. Comprobar cobertura del alcance R2 en `/implement`; no duplicar el aviso.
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

- **Commit inicial de la especificación** — Pendiente de registro y comprobación con `scope`.
- **Ejecución autorizada y número de ciclo** —
- **Resumen y archivos afectados** —
- **Commit o diff que identifica el cambio**, incluidos los archivos nuevos cuando proceda —
- **Comandos y comprobaciones ejecutados, con sus resultados reales** —
- **Evidencia Docker del Developer**, si aplica —
- **Incidencias, desviaciones y correcciones** —
- **Cambios de alcance, criterios o pruebas y referencia a su nueva aprobación**, si corresponde — R2 propone adaptar solo el sintético y el ámbito de las aserciones de P-02 de `tests/test_notebook_base_ipc.py`. La aprobación definitiva se recoge en la sección 2.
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
- **Evidencia Docker del Reviewer**, si aplica —
- **Hallazgos y comprobaciones pendientes** —
- **Resultado local en REVIEWING** —
- **Autorización de publicación del borrador** —
- **Borrador y CI** —
- **Veredicto del Reviewer** — Pendiente.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** —
- **PR vinculados al issue** —
- **Revisión del PR por otros integrantes**, si se solicita —
- **Confirmación previa al merge humano** —
- **Integración** —
- **Evidencias adicionales o ficha de entrega académica**, si corresponde —
- **Aprendizajes que convenga conservar** —
