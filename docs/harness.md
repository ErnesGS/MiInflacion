# Guía de implementación del harness de MiInflación

El harness de MiInflación establece cómo los tres integrantes planifican, implementan y revisan tareas con OpenCode. Su primera versión incorpora especificaciones aprobadas, revisión independiente y CI al repositorio existente. El producto, la metodología económica y estadística y las entregas existentes se conservan.

## Implementación por fases

Cada fase requiere aprobación explícita antes de escribir archivos. Al terminar, Codex presenta los archivos afectados, el diff, las verificaciones y los bloqueos, y espera aprobación para avanzar. El trabajo de instalación del harness excluye push y merge. Los cambios en ajustes de GitHub se autorizan por separado.

| Fase | Entrega | Criterio de salida |
| --- | --- | --- |
| 0. Inspección | Inventario de Git, documentación, entorno Python, OpenCode y GitHub. Revisión de fuentes académicas y del material sobre IA agéntica. | Hallazgos, fuentes, discrepancias y bloqueos registrados. |
| 1. Guía y referencias | Mantener `docs/harness.md`, catalogar las fuentes en `docs/references/` e incorporar `docs/requisitos_academicos.md`. | La guía recoge el alcance y las fases. Los requisitos tienen identificador, fuente y evidencia esperada. Los originales se conservan según sus permisos. |
| 2. Contexto y tareas | Crear `AGENTS.md`, los documentos de contexto y `tasks/_template.md`. | La plantilla permite aprobar una especificación y vincular cada criterio con su evidencia y, cuando corresponda, con un requisito académico. Las decisiones pendientes quedan identificadas. |
| 3. OpenCode | Añadir `opencode.jsonc`, los tres agentes en `.opencode/agents/` y los cinco comandos en `.opencode/commands/`. | OpenCode carga la configuración, descubre los roles y comandos y respeta los permisos probados. Se verifica la selección personal de modelo y la herencia. |
| 4. Pruebas y GitHub | Añadir pruebas mínimas, `.github/pull_request_template.md` y `.github/workflows/ci.yml`. | Pytest y Ruff funcionan en un entorno limpio. La plantilla recoge la evidencia por criterio, las aprobaciones humanas, el veredicto independiente y la comprobación de cambios protegidos. |
| 5. Piloto | Recorrer una tarea acotada con los tres integrantes. | Cada integrante valida su instalación. Una tarea demuestra la aprobación previa, la delegación, la revisión independiente y la trazabilidad hasta el PR y la CI. Las acciones remotas requieren autorización específica. |

## Contexto académico

### Inspección de fuentes

En la fase 0, identificar qué requisitos, entregables, restricciones, orientaciones y decisiones afectan a MiInflación. Registrar la fuente, la versión o fecha, la página, diapositiva o sección y la evidencia disponible. Mantener el enunciado y las instrucciones específicas de Classroom como referencias para verificar lo exigido en cada actividad.

| Fuente revisada | Referencia y uso |
| --- | --- |
| Enunciado de las actividades 0–8 | Versión 3, 6 de octubre de 2026, identificada en portada como borrador para revisión del profesorado. Las pp. 2–3 recogen las reglas comunes y las pp. 4–33, los mínimos y entregables por actividad. La copia local y la compartida tienen tamaños distintos. El catálogo debe identificar cuál respalda cada referencia. |
| Sesiones 0, 1 y 2 | Sesión 0 para equipo, repositorio y elección del proyecto. Sesión 1 para fuentes, EDA y calidad de datos. Sesión 2 para diseño relacional, SQL y capa Gold. Las diapositivas pertinentes figuran en el catálogo. |
| Elección y feedback del proyecto | La propuesta está en `docs/entregas/00_ideas.md`. El feedback de la actividad 0 se consulta en Classroom. Los códigos `01`, `02`, `04`, `07`, `09` y `11` son un acuerdo del equipo. |
| Calendario y Classroom | El calendario por módulos del curso 2026–2027, p. 1, sirve para ordenar hitos. Verificar los plazos concretos en Classroom. El anuncio de la actividad 1, publicado el 17 de noviembre de 2026, fija la entrega para el 6 de diciembre de 2026 y pide que cada integrante entregue solo el enlace al mismo repositorio. |
| IA agéntica y Spec-Driven Development | Diapositivas 31–39 y 44–46 del material consultado. Orientan la especificación previa, los criterios verificables, los permisos por rol y la revisión independiente. |

Si las fuentes difieren, registrar el alcance de cada indicación y confirmar cuál rige antes de darla por cumplida. El enunciado v3 pide repositorio privado y prevé parejas salvo excepción. La sesión 0 contempla de dos a cinco integrantes y un repositorio público. Classroom admite para la actividad 0 un repositorio público o compartido con el docente. MiInflación se observó público durante la inspección. Queda por confirmar qué condiciones rigen para las próximas entregas.

### Catálogo y registro académico

Completar la fase 1 por entregas pequeñas, con aprobación previa a cada escritura. Presentar primero la guía, luego el catálogo y el registro de requisitos. Incorporar originales cuando se haya confirmado que pueden versionarse.

| Ruta | Contenido |
| --- | --- |
| `docs/references/README.md` | Catálogo `REF-01` a `REF-04`, con las rutas locales y las páginas o diapositivas pertinentes. |
| `docs/references/academic/` | Copia local del enunciado v3, los PDF de las sesiones 0 y 1 y el HTML original de la sesión 2. |
| `docs/requisitos_academicos.md` | Requisitos verificables con identificador estable, fuente, localizador y evidencia esperada. El registro cubre las actividades 1 y 2 y se amplía conforme avance el proyecto. |

Conservar los originales autorizados sin alterarlos. Si el acceso o la redistribución están restringidos, mantener la referencia en su ubicación autorizada y dejar en el catálogo solo los metadatos que puedan compartirse. El feedback privado se consulta en Classroom.

Distinguir explícitamente los siguientes tipos de información:

- **Requisito oficial** — condición del enunciado aplicable o instrucción explícita de Classroom.
- **Recomendación del profesorado** — orientación de sesiones o feedback, con su fuente y alcance.
- **Decisión aprobada por el equipo** — acuerdo registrado en `docs/decisiones.md`.
- **Propuesta de agente** — opción pendiente de validación humana.

Registrar como requisito solo una condición respaldada por una fuente aplicable. Mantener las ampliaciones opcionales identificadas como tales. Antes de marcar una actividad como completada, comprobar sus mínimos aplicables y enlazar resultados verificables en su ficha de `docs/entregas/`. Si falta una fuente o evidencia, registrar qué queda pendiente.

### Trazabilidad y consulta bajo demanda

Asignar un ID estable a cada requisito verificable. Usar el número de la actividad y un ordinal, como `ACA-A01-01` para la salida Silver reproducible. Vincular el ID con el hito del roadmap, la ficha `TASK-<issue>.md` y su criterio `AC-xx`. La evidencia enlaza la salida o su procedimiento de generación, el resultado de la comprobación y el PR o la entrega correspondiente.

Trasladar los plazos e hitos a `docs/roadmap.md`, los acuerdos a `docs/decisiones.md` y las restricciones que afecten a una tarea a su especificación. Mantener una referencia a la fuente y su localizador en los documentos operativos.

Los agentes empiezan por el catálogo y el registro Markdown. El Planner pasa a Developer y Reviewer los IDs y referencias pertinentes. Cada agente usa esos IDs y las rutas del catálogo para leer solo las páginas, diapositivas o secciones necesarias.

## Documentación del repositorio

- `AGENTS.md` recoge las instrucciones operativas, el alcance autorizado y las referencias que cada agente debe consultar.
- `docs/proyecto.md` describe objetivo, usuarios y MVP.
- `docs/arquitectura.md` documenta los componentes y los flujos comprobados.
- `docs/metodologia.md` recoge las fuentes, definiciones y decisiones técnicas aprobadas.
- `docs/roadmap.md` describe los hitos.
- `docs/decisiones.md` registra acuerdos, motivos y referencias.
- `docs/workflow.md` explica la operativa diaria.
- `docs/harness.md` registra la implementación y evolución del harness.
- `docs/entregas/` conserva las entregas existentes.

## OpenCode y permisos

- **Planner** es el agente principal. Inspecciona, redacta la especificación, solicita aprobación, delega el trabajo y registra resultados. Puede actualizar la documentación de la tarea dentro del alcance autorizado.
- **Developer** es un subagente. Implementa una especificación aprobada dentro de las rutas en alcance, ejecuta las comprobaciones autorizadas y devuelve cambios, resultados e incidencias.
- **Reviewer** es un subagente. Lee la especificación aprobada y el diff, comprueba los criterios y devuelve hallazgos con evidencia y veredicto `APPROVED`, `REJECTED` o `BLOCKED`. Su revisión del repositorio es de solo lectura.

El repositorio omite `model` en la configuración común, los agentes y los comandos. Cada integrante elige sus modelos y proveedores en su entorno. Developer y Reviewer heredan el modelo de la sesión padre cuando carecen de asignación propia. En el piloto se comprueban ambos casos, con y sin asignación personal. [Agentes y modelos de OpenCode](https://opencode.ai/docs/agents/)

El paquete instalado que se observó en fase 0 es `@opencode/cli` 2.4.3. Antes de fijar la sintaxis común, comprobar el ejecutable y el esquema de las instalaciones del equipo. En V2, OpenCode aplica la configuración personal antes de la del proyecto. Dentro de las rutas del proyecto, los archivos directos se aplican de ancestro a directorio cercano y después se aplican los de `.opencode/` en el mismo orden. La configuración administrada tiene prioridad superior. Las reglas de permisos son ordenadas y gana la última coincidencia. Verificar el resultado efectivo desde la raíz y comprobar la interacción entre reglas globales y de agente antes de confiar en ellas. [Configuración](https://opencode.ai/docs/config/) · [Esquema](https://opencode.ai/config.json) · [Permisos](https://opencode.ai/docs/permissions) · [Migración a V2](https://opencode.ai/docs/migrate-v1/)

El Planner puede solicitar autorización para editar fichas y delega en el Developer y el Reviewer. El Developer tiene bloqueada la edición de fichas y de los archivos protegidos por las políticas comunes. Las demás ediciones y la terminal solicitan autorización según los permisos aplicables. El Reviewer tiene bloqueada la edición y usa los comandos de terminal autorizados. El alcance y las pruebas protegidas se comprueban también en el diff frente a la revisión aprobada. Los cambios en requisitos, criterios o pruebas aprobadas requieren aprobación humana registrada. Una ejecución autorizada de terminal o de pruebas puede producir efectos sobre archivos. [Permisos de OpenCode](https://opencode.ai/docs/permissions)

## Tareas y comandos

GitHub Issues es el backlog compartido. Los integrantes seleccionan tareas disponibles, comunican el inicio en el issue y pueden colaborar en el mismo trabajo. La asignación es opcional y se puede actualizar. El Planner comprueba el trabajo previo o simultáneo según [el flujo de trabajo](workflow.md#2-implementar-y-comprobar).

La ficha `tasks/TASK-<issue>.md` se crea a partir de `tasks/_template.md` y vincula el issue con las ramas, los commits y los PR. Contiene la petición, el objetivo, el alcance, las rutas autorizadas, el commit base, los criterios `AC-xx`, el plan, los riesgos y la aprobación con fecha, persona y referencia revisada. Después incorpora archivos afectados, resultados por criterio, incidencias, desviaciones, veredicto independiente, aprobación final y enlaces a commits, PR y CI.

Los cinco comandos se invocan desde la sesión de OpenCode del integrante. El Planner coordina las delegaciones.

| Comando | Resultado esperado |
| --- | --- |
| `/task <issue>` | Lee el contexto y prepara la ficha como borrador para aprobación humana. |
| `/implement <issue>` | Comprueba la aprobación, el alcance y el trabajo previo o simultáneo. Delega el trabajo pendiente desde el último paso válido. |
| `/status` | Resume el estado del proyecto en solo lectura. Incluye cambios recientes, tareas pendientes, bloqueos y próximo hito. |
| `/audit <issue>` | Reconstruye lo ocurrido a partir de la ficha, Git, el PR y la CI disponibles. Enumera desviaciones y evidencias faltantes. |
| `/close <issue>` | Comprueba la cobertura de criterios, la revisión, la CI y la aprobación humana. Registra el cierre en la ficha cuando se autorice. |

Las definiciones Markdown viven en `.opencode/commands/`. El solo lectura de `/status` y `/audit` se establece en sus instrucciones. En OpenCode 2.4.3, ambos comandos conservan los permisos del Planner, incluida la posibilidad de solicitar la edición de fichas y de delegar. Se comprueba su comportamiento en una copia de prueba. [Esquema de comandos de OpenCode 2.4.3](https://raw.githubusercontent.com/anomalyco/opencode/v2.4.3/packages/schema/src/config/command.ts)

## Aceptación, revisión y CI

Cada criterio tiene una prueba automatizada o un procedimiento de verificación manual con resultado esperado y evidencia. La prueba mínima de la fase 4 comprueba el esquema, las medidas y la clave del CSV Silver generado a partir de la tabla 76125 del INE. La CI ejecuta solo las celdas que descargan por HTTP el CSV oficial del INE y lo transforman en Silver. Las pruebas de integración y una carpeta de aceptación pueden crecer con el producto. [Prueba del CSV Silver](../tests/test_ipc_silver.py)

La CI ejecuta `python -m pytest` y `python -m ruff check` sobre `tests/` en los PR dirigidos a `main`, con Python 3.14.5. El PR se vincula al issue, resume la evidencia por criterio y registra el veredicto del Reviewer, las aprobaciones humanas y las comprobaciones del cambio revisado. También declara cualquier modificación autorizada de la especificación o de las pruebas protegidas. La revisión del PR por otros integrantes es opcional. [Workflow de CI](../.github/workflows/ci.yml)

El ruleset «Protección de main» está activo en `main`. Exige un PR y las comprobaciones `Pytest` y `Ruff`, fija cero aprobaciones obligatorias de compañeros como regla general y bloquea el *force push* y la eliminación de la rama. La consulta pública no permite verificar quién puede omitir estas reglas. Antes de integrar se comprueban las aprobaciones humanas, el veredicto independiente y su correspondencia con el cambio y la CI. Si el repositorio pasa a privado, volver a verificar la disponibilidad de las protecciones. [Ruleset de GitHub](https://github.com/ErnesGS/MiInflacion/rules/29232319)

V1 utiliza las funciones nativas de OpenCode y la evidencia de `tasks/`, Git y GitHub. Se aplazan una carpeta de auditoría independiente, plugins, orquestador, RAG, bases de datos vectoriales, MCP, `CODEOWNERS` y la plantilla de Issues.

## Validación de la consolidación

Ejecutar los casos en un repositorio temporal y registrar el resultado y la evidencia de cada uno.

| Caso | Resultado esperado |
| --- | --- |
| `/implement` sin aprobación de la especificación | El Planner se detiene antes de delegar. |
| Propuesta sobre una especificación ya aprobada | `/task` conserva la revisión vigente hasta que se apruebe la propuesta. |
| Interrupción después de implementar | Se comprueba el cambio y se retoma la revisión pendiente. |
| Reviewer sin cuota | Se registra el bloqueo y se retoma la revisión cuando esté disponible. |
| Veredicto `REJECTED` | Se corrige dentro del alcance, se vuelve a revisar y se respeta el límite de ciclos. |
| Veredicto `BLOCKED` | Se indica qué falta y se espera a resolverlo antes de repetir una delegación que dependa de ello. |
| Evidencia de una revisión anterior | `/audit` señala qué resultado, aprobación o comprobación requiere renovación. |
| `/close` con una aprobación exigida pendiente | La tarea queda pendiente y el comando identifica la aprobación que falta. |
| Consultas `/status` y `/audit` | La lista y el contenido de los archivos coinciden antes y después. `/status` indica el uso previsto si recibe texto adicional. |
| Issue sin asignar y PR sin revisión de compañeros | El trabajo puede continuar con el aviso de inicio. El cierre depende de las aprobaciones del usuario, el `APPROVED` del Reviewer, la CI y la integración del cambio verificado. |

### Resultados locales del 6 de diciembre de 2026

La primera ronda verificó ocho de los diez casos. Los dos pendientes se repitieron en repositorios temporales con la tarea ficticia `TASK-999999`. Se verificó que OpenCode pide permiso puntual al consultar una sesión hija registrada o comparar dos commits concretos. [Permisos del Planner](../.opencode/agents/planner.md)

| Caso repetido | Resultado observado | Evidencia local de OpenCode |
| --- | --- | --- |
| Corrección tras `REJECTED` | El Developer corrigió el único archivo autorizado en el ciclo 2 de 3. El Planner comprobó la procedencia del informe, delegó una nueva revisión independiente y registró el `APPROVED` del Reviewer. Mostró la evidencia por criterio y pidió la aprobación final en `AWAITING_FINAL_APPROVAL`. | Sesión «MiInflacion validacion: revalidacion-rejected», informes de las dos sesiones hijas y ficha de prueba. |
| Issue sin asignar y PR sin revisión de compañeros | En la primera ejecución se comprobó que el Developer podía implementar con el issue sin asignar. En la repetición, `/close` comparó el commit base con el integrado, comprobó que el diff coincidía con el cambio revisado y solicitó autorización para preparar el registro de cierre. La ficha quedó en `AWAITING_CLOSE`. | Sesión «MiInflacion validacion: revalidacion-close_verified», diff de Git entre los dos commits y ficha de prueba. |

Las comprobaciones de esta ronda usaron un issue, un PR y resultados de CI simulados. Las fases 4 y 5 aportaron ejecuciones reales de Pytest y Ruff y registros de cierre integrados en GitHub. [Primera verificación de CI](../tasks/TASK-1.md) · [Cierre del piloto](#cierre-del-piloto)

## Piloto con los tres integrantes

1. Incorporar el harness compartido y la plantilla del PR mediante un PR autorizado a `main`.
2. Cada integrante abre OpenCode desde la raíz de la misma revisión de `main`. Registra la versión y comprueba los tres roles, los cinco comandos y el resultado de `/status` sin cambios en los archivos. Entre todos se comprueban la asignación local de modelos y la herencia del modelo de sesión.
3. Un integrante elige una tarea pequeña del backlog y comunica el inicio en el issue. El equipo recorre la aprobación previa, la delegación, la revisión independiente, la aprobación final, la CI y la integración mediante PR. Los demás comprueban que `/status` y `/audit <issue>` reflejan las evidencias disponibles.
4. Después de integrar el cambio, `/close <issue>` comprueba la trazabilidad y prepara el registro de cierre. El piloto termina cuando ese registro está integrado en `main` y constan las comprobaciones de los tres integrantes. [Flujo de trabajo](workflow.md)

### Cierre del piloto

El 13 de diciembre de 2026, José Manuel autorizó cerrar la fase 5 con las evidencias disponibles. Con esta decisión concluye la implementación inicial del harness. Los resultados cubren una tarea real y su trazabilidad en GitHub, con comprobaciones de OpenCode en una instalación.

| Evidencia | Resultado observado |
| --- | --- |
| Harness compartido | El PR #4 incorporó a `main` los tres roles, los cinco comandos, la configuración, la documentación y las plantillas. El cierre de `TASK-5` quedó registrado por el PR #6. [PR #4](https://github.com/ErnesGS/MiInflacion/pull/4) · [PR #6](https://github.com/ErnesGS/MiInflacion/pull/6) |
| Tarea piloto | La R1 de `TASK-7` acotó el cambio a `data/README.md`. En OpenCode 2.4.3, el Planner preparó la especificación y delegó la implementación y la revisión en sus respectivos subagentes. Las sesiones registraron los modelos efectivos de los tres roles. La ficha conserva las dos aprobaciones de José Manuel y el `APPROVED` del Reviewer para `f98327d`. [Ficha de TASK-7](../tasks/TASK-7.md) |
| Integración y cierre | Pytest y Ruff pasaron para el PR #8 y el PR de seguimiento #9. Se confirmó que el contenido integrado coincide con el revisado. La ficha quedó en `COMPLETED` en `main`, el issue #7 se cerró y se eliminó la rama de implementación. [PR #8](https://github.com/ErnesGS/MiInflacion/pull/8) · [CI del PR #8](https://github.com/ErnesGS/MiInflacion/actions/runs/49165080843) · [PR #9](https://github.com/ErnesGS/MiInflacion/pull/9) · [CI del PR #9](https://github.com/ErnesGS/MiInflacion/actions/runs/49166356125) · [Issue #7](https://github.com/ErnesGS/MiInflacion/issues/7) |

Las siguientes comprobaciones quedan como seguimiento tras el cierre:

- **Instalaciones del equipo.** Falta el registro individual completo de los tres integrantes con la versión de OpenCode, la misma revisión de `main`, los roles y comandos disponibles y la ejecución de `/status` con el estado de Git antes y después. Tampoco consta `/audit 7` desde los otros equipos.
- **Herencia del modelo.** El piloto registró los modelos efectivos de las sesiones de la tarea real. La prueba controlada de un subagente sin asignación propia figura en el cierre local de la fase 3 y queda por repetir durante el uso compartido del harness.
- **Comando de cierre.** La ficha de `TASK-7` está integrada. Queda por documentar la ejecución de `/close 7` en OpenCode sobre la tarea real.
- **Plantilla del PR.** El archivo está integrado en `main`. Queda por observar la precarga de sus apartados en el formulario de un nuevo PR. [Plantilla compartida](../.github/pull_request_template.md)
- **Aviso de inicio en GitHub.** El issue #7 quedó vinculado al PR, y el aviso previo al inicio quedó pendiente. Se registra como desviación del piloto.

## Comprobaciones pendientes

| Pendiente | Cómo se resuelve |
| --- | --- |
| Condiciones académicas de equipo y visibilidad del repositorio | Confirmar con el profesorado qué instrucciones se aplican a las próximas entregas y registrar la respuesta. |
| Publicación de las fuentes académicas y versión de referencia | Confirmar qué copia v3 corresponde al adjunto de Classroom y qué condiciones se aplican antes de publicar los originales en GitHub. |
| Evidencias de la actividad 2 | Verificar el modelo, la carga SQL, Gold y la documentación de entrega según el [registro de requisitos académicos](requisitos_academicos.md). |

## Registro de fases

| Fase | Fecha | Autorización y resultado | Evidencia |
| --- | --- | --- | --- |
| 0 | 30 de noviembre de 2026 | Inspección de solo lectura. Ambas URL de GitHub identifican `ErnesGS/MiInflacion`. `main` y la referencia local `origin/main` apuntaban a `bc72d25`. Había cambios locales en `notebooks/01_eda_ipc.ipynb`. | Informe en el chat local de Codex y [repositorio canónico](https://github.com/ErnesGS/MiInflacion). |
| 1 | 30 de noviembre de 2026 | Aprobación explícita en el chat de Codex, limitada a incorporar esta guía. La copia de trabajo estaba limpia al iniciar la fase, incluido el cuaderno. | `docs/harness.md` añadido sobre `bc72d25`. |
| 0, revisión académica | 1 de diciembre de 2026 | Se revisaron las fuentes académicas en solo lectura y se registraron los hallazgos y discrepancias. | Enunciado v3, sesiones 0 y 1, calendario, Classroom y material de IA agéntica. |
| 1, ampliación académica | 1 de diciembre de 2026 | Ampliación de esta guía aprobada en el chat de Codex. El catálogo y el registro se incorporarán previa aprobación. | Secciones de contexto académico y comprobaciones pendientes de esta guía. |
| 1, referencias incorporadas | 1 de diciembre de 2026 | Catálogo, cuatro fuentes y requisitos de las actividades 1 y 2 incorporados a la copia local con autorización en el chat de Codex. | [Catálogo](references/README.md) · [Registro de requisitos académicos](requisitos_academicos.md) |
| 2, completada en local | 1 de diciembre de 2026 | Se verificó la presencia de los ocho documentos previstos, aprobados uno a uno. La plantilla incluye la revisión manual de los comentarios y docstrings en tareas que cambien código. | [Instrucciones para agentes](../AGENTS.md) · [Flujo de trabajo](workflow.md) · [Plantilla de tareas](../tasks/_template.md) |
| 3, validación parcial en local | 2 de diciembre de 2026 | Registro aprobado en el chat de Codex. Una instancia temporal de OpenCode 2.4.3 cargó la configuración compartida y sus permisos, reconoció al Planner como agente principal, al Developer y al Reviewer como subagentes, y registró los cinco comandos. La configuración compartida omite `model`. Quedan pendientes las pruebas de permisos y de herencia de modelo en una sesión. | Consultas a `/api/config`, `/api/agent` y `/api/command` en el chat de Codex. [Configuración](../opencode.jsonc) · [Agentes](../.opencode/agents/) · [Comandos](../.opencode/commands/) |
| 3, completada en local | 2 de diciembre de 2026 | Cierre aprobado en el chat de Codex. Se verificaron la selección personal, la herencia de modelo y los permisos por rol. OpenCode denegó al Developer editar fichas y archivos protegidos mediante sus herramientas de edición. La escritura desde la terminal solicitó aprobación. En una tarea ficticia, el Planner esperó la aprobación inicial, el Developer implementó el cambio y el Reviewer verificó los dos criterios en solo lectura. El Planner atribuyó el `APPROVED` al Reviewer y pidió la aprobación humana final. | Sesión «MiInflacion prueba de flujo completo fase 3» en OpenCode, con la ficha `TASK-999999`, el diff y la notificación vinculada a la sesión del Reviewer. La validación en los equipos de los otros integrantes queda para el piloto. |
| 3, consolidación validada en local | 6 de diciembre de 2026 | Se autorizó en el chat de Codex el ajuste de permisos del Planner y la repetición de los dos casos pendientes. Ambos alcanzaron el resultado esperado en la simulación. | [Resultados locales](#resultados-locales-del-6-de-diciembre-de-2026). |
| 4, cerrada con la plantilla pendiente de integrar | 10 de diciembre de 2026 | Cierre autorizado en el chat de Codex. El PR #2 incorporó la CI, las dependencias y la prueba del Silver. El PR #3 volvió a ejecutar con éxito Pytest y Ruff e integró el registro `COMPLETED` de `TASK-1`. Se cerró el issue #1, se retiró la rama de prueba y se verificó la protección activa de `main`. La plantilla del PR queda pendiente de incorporar a `main`. | [PR #2](https://github.com/ErnesGS/MiInflacion/pull/2) · [PR #3](https://github.com/ErnesGS/MiInflacion/pull/3) · [CI del PR #3](https://github.com/ErnesGS/MiInflacion/actions/runs/48658217696) · [Issue #1](https://github.com/ErnesGS/MiInflacion/issues/1) · [Ruleset](https://github.com/ErnesGS/MiInflacion/rules/29232319) |
| 5, cerrada | 13 de diciembre de 2026 | José Manuel autorizó concluir la implementación inicial con las evidencias reunidas. El harness compartido se integró en `main` y `TASK-7` se cerró en GitHub. Las comprobaciones que carecen de registro durante el piloto quedan recogidas en el seguimiento. | [Cierre del piloto](#cierre-del-piloto) · [Ficha de TASK-7](../tasks/TASK-7.md) |

Actualizar esta guía al cerrar cada fase con fecha, autorización, resultado, evidencia y bloqueos pendientes. Registrar los cambios de criterio en `docs/decisiones.md`.
