# Flujo de trabajo de MiInflación

GitHub Issues es el backlog compartido de MiInflación. Cualquier integrante puede elegir una tarea disponible y colaborar con otros. Los issues pueden abrirse sin asignar. La asignación es opcional y se puede actualizar. Un issue sin asignar puede especificarse e implementarse con la aprobación correspondiente.

La ficha `tasks/TASK-<issue>.md` vincula el issue con las ramas, los commits y los PR, y conserva la especificación, las aprobaciones y las evidencias. Todo cambio a `main` se integra mediante un pull request (PR).

## Inicio de sesión

Abre OpenCode en la raíz de una copia de confianza. Con la primera petición
o al reanudar, el Planner ejecuta `python -I -B .opencode/run_checks.py preflight`
sin intervención del usuario. Espera el éxito antes de leer, consultar Git,
editar o delegar. Tras cambiar de rama o de árbol repite el control antes de
continuar. Si falla o falta evidencia, comunica `BLOCKED` solo en el chat y
espera a que se resuelva la causa. El Planner repite el control al reanudar.

## Issues y comentarios

Con `/issue <objetivo>`, el Planner consulta el contexto y los issues abiertos
visibles con `issue-list` antes de proponer un alta. Revisa posibles coincidencias
con `issue-view`. Si encuentra una, presenta el enlace y espera una decisión.
Si la consulta falla o la lista es parcial, indica el límite. Crear el issue
no aprueba la especificación ni inicia `/task`.

Para añadir un comentario de inicio o seguimiento, indica el número y el mensaje
al Planner en lenguaje natural. El Planner consulta `issue-view <n>`, confirma
el destino y comprueba los avisos existentes. Solo añade comentarios nuevos.

Para cada publicación, muestra `ErnesGS/MiInflacion`, la operación, el número
si corresponde y el contenido íntegro, incluido el título en las altas.
Espera la aprobación explícita de esa versión y solicita «Permitir una vez»
para [la orden exacta](harness-referencia.md#publicar-issues-y-comentarios).
Si cambia el contenido o el destino, repite la aprobación. Ante una denegación,
detente. Devuelve el número y el enlace confirmado. Si el resultado es incierto,
consulta GitHub antes de proponer otro intento. Nunca repitas automáticamente.

## 1. Preparar y aprobar la tarea

Con `/task <issue>`, el Planner identifica el issue y comprueba la rama, el estado de Git y el commit base. Prepara la ficha a partir de `tasks/_template.md` con el objetivo, el alcance, las rutas autorizadas y las especificaciones y pruebas protegidas. Si se conocen colaboradores, los registra para facilitar la coordinación.

Para los subcomandos de este flujo, usa `python -I -B .opencode/planner_git.py`
desde la raíz. El Planner comprueba el trabajo previo antes de crear o cambiar
de rama. Con la copia limpia y autorización para cada operación, actualiza
`origin/main` con `fetch-main` y crea `issue-<n>-<descripcion>` con
`branch-new` cuando haga falta. Si ya hay una rama de trabajo, usa
`branch-switch` para retomarla.

Identifica cada criterio de aceptación como `AC-xx`. Define el resultado esperado, la comprobación y la evidencia que deberá quedar registrada. Para cada caso de prueba, indica las entradas y, cuando proceda, los casos límite y las tolerancias. Los resultados esperados se derivan de la especificación, los ejemplos de referencia o la metodología aprobada. Si corresponde, enlaza el requisito académico `ACA-…` y consulta la fuente pertinente.

El Planner presenta el plan y espera la aprobación explícita. Registra quién aprobó la especificación, cuándo y qué contenido exacto aprobó. Identifica la revisión con una versión y una referencia verificable al contenido presentado, como el commit que lo contiene o el registro de la aprobación. Añade el seguimiento fuera del bloque aprobado. Si se propone cambiar una especificación vigente, conserva esa revisión mientras se decide sobre la nueva.

En la sección 1 de la ficha incluye una única línea por campo. Sustituye
los ejemplos por el SHA completo del ancestro común de `origin/main` y HEAD
y las rutas exactas desde la raíz, con `/` y sin comodines. Incluye ambos
extremos de cada renombre. El auxiliar añade la ficha de la rama.

```text
Base Git: <SHA completo>
Rutas Git: ["data/README.md"]
```

### Registrar la aprobación

1. Prepara la ficha como único cambio de la rama, con el índice limpio y
   HEAD en la base. Mantén los campos de la [plantilla](../tasks/_template.md).
   Antes de aprobar, contrasta objetivo, criterios, rama, base y rutas.
2. Tras la aprobación explícita, registra en la sección 2 la persona, fecha
   ISO, revisión y referencia verificable a la conversación. Mantén la ficha
   en `AWAITING_APPROVAL` hasta confirmar el registro. Ejecuta `scope` y
   presenta la ficha definitiva, la rama, la base y el token devuelto.
3. Solicita «Permitir una vez» para `commit-spec <token>`. El Planner utiliza
   directamente el token presentado. Es la única excepción al orden de los
   commits del apartado 5. Registra solo la ficha en local. Si se deniega,
   deja el registro pendiente sin delegar. Si cambia el contenido, repite
   la presentación y renueva la aprobación afectada antes de volver a pedir permiso.
4. Confirma con `scope` que `spec_commit` coincide con el SHA devuelto,
   registra `APPROVED` y anota ese SHA en la sección 3 con permiso. Conserva
   la referencia de la decisión junto al contenido aprobado.

Al reanudar, valida con `scope` el primer commit, la rama y la revisión.
Contrasta persona, fecha, referencia y secciones protegidas con la aprobación
ya verificada y registrada. No exijas volver a abrir el chat. Git preserva el
contenido, pero no prueba quién lo autorizó. Si la constancia es insuficiente,
presenta la misma revisión para confirmación humana explícita y anótala en el
seguimiento, sin repetir el commit. Ante contradicciones o cambios de alcance,
detén la parte afectada y resuélvelos antes de delegar.

El [control del alcance](harness-referencia.md#control-del-alcance) protege
las secciones 1 y 2. El estado escrito en la cabecera puede ir por detrás del
registro si se interrumpe la sesión. Recupera el paso válido mediante `scope`.

### Cambiar una revisión aprobada

Presenta la propuesta en el chat y conserva la revisión vigente mientras se
decide. Antes del primer commit puedes actualizar el borrador con permiso
y volver a solicitar aprobación. Una vez registrado, un cambio del bloque
protegido requiere otra rama, incluso si aún no hay código de implementación.

Conserva la rama anterior y el PR existente. Con la copia limpia y autorización
para cada paso, actualiza `origin/main` y crea otra rama, por ejemplo
`issue-12-doc-r2`. Si quedan cambios sin guardar, detente para que la persona
decida cómo conservarlos. Relaciona la nueva revisión con R1, prepara R2
sobre la nueva base y repite el registro. El Developer reproduce solo lo que
siga autorizado. Repite pruebas y revisión. Cerrar el PR previo requiere
autorización separada.

Una corrección dentro de la misma especificación mantiene su rama y su registro.

## 2. Implementar y comprobar

Antes de empezar, cada integrante comunica en el issue qué parte va a abordar.
En `/implement`, también al reanudar, el Planner comprueba si existe un aviso
de la misma persona para ese alcance. Si existe, continúa sin repetirlo.
Si falta, ofrece [publicarlo con autorización](#issues-y-comentarios) o deja
que la persona lo haga manualmente. Si no puede comprobar los comentarios,
indica la verificación pendiente y evita publicar a ciegas.

Antes de delegar o reanudar, el Planner consulta la ficha, el estado local de Git, los avisos del issue y las ramas o PR disponibles. Comprueba si hay trabajo previo o simultáneo que se solape con el alcance previsto. Si detecta un solapamiento, señala la parte afectada para coordinarla. Si alguna fuente no está disponible, indica qué pudo verificar.

Con `/implement <issue>`, el Planner comprueba que la aprobación coincide con la revisión de la ficha y que la rama, el commit base y el estado de Git permiten continuar. Si falta aprobación o hace falta cambiar el alcance, los criterios, los resultados esperados, las tolerancias o las pruebas protegidas, presenta el cambio propuesto y espera una nueva aprobación antes de delegar la parte afectada.

Cada llamada al Developer requiere «Permitir una vez» en OpenCode, también
al reanudar o delegar una corrección. La persona comprueba el issue, la
revisión y la aprobación registrada en la ficha antes de conceder ese
permiso. Usa una sesión interactiva sin permisos guardados para Developer.
Si la solicitud se rechaza, deja la implementación pendiente.

El Developer implementa dentro de las rutas autorizadas y desarrolla las pruebas previstas. Cuando proceda aplicar TDD, escribe primero la prueba, comprueba que detecta el problema, implementa el cambio y vuelve a ejecutarla. Conserva las comprobaciones protegidas y solicita aprobación previa para cualquier modificación justificada. Cuando corresponda una comprobación manual, registra su procedimiento, resultado esperado y evidencia.

## 3. Revisar, corregir y reanudar

El Planner comprueba el estado real antes de delegar. Si la implementación
ya existe, conserva lo válido y retoma el paso pendiente aunque la ficha
todavía indique «No iniciada». No solapes ediciones ni repitas una delegación
activa. Al terminar el Developer, con el registro verificado y el cambio
estable, inicia automáticamente la revisión, incluso si falta su informe.

Entrega a cada rol issue, revisión, ciclo, base, `spec_commit`, criterios y
rutas. Para identificar el cambio combina estado de Git, `work-diff`,
`index-diff` del Planner y cambios ya registrados en la rama (`branch-diff`
del Reviewer). Los diffs omiten los archivos sin rastrear. Comprueba la lista
`untracked` de `identity` y lee íntegramente cada archivo nuevo autorizado con
`read`. Si una ruta está fuera de alcance, acláralo antes de continuar.
Si ya hay un PR para este cambio, retoma la CI o el veredicto pendiente
sin volver a publicar.

### Preparar y atribuir la revisión con pruebas

1. [Prepara la imagen](harness.md#pruebas-locales-en-docker) una vez por
   equipo y versión. Antes de probar, registra el inicio si procede y
   congela la ficha hasta comparar ambas entregas. Developer y Reviewer
   solicitan cada uno «Permitir una vez» en su propia delegación para
   `python -I -B .opencode/run_checks.py all`. La revisión es independiente.
   Usa `pytest`, `notebook` o `ruff` para diagnósticos o comprobaciones aisladas.
   Sigue la [referencia de notebooks](harness-referencia.md#comprobaciones-de-notebooks).
2. Cada rol entrega el resultado por criterio, el diff o commit identificado,
   archivos nuevos, incidencias, comprobaciones y JSON final con código de
   salida. **La respuesta final recibida directamente de la delegación
   terminada es el informe.** Asóciala al rol, issue, revisión y ciclo de la
   llamada. En OpenCode 2.4.3 usa el contenido de `background-result`
   completado para esa llamada. Si hay identificadores disponibles, úsalos
   para vincularla y descarta contradicciones. No exijas otra lectura,
   identificadores adicionales, cabecera literal ni modo de arranque.
   Un mensaje pegado, una notificación sin resultado o
   una huella aislada no acreditan una entrega.
3. El Planner ejecuta `python -I -B .opencode/run_checks.py identity` y
   contrasta rama, registro y `review_sha256` con los informes. Para dos
   ejecuciones de `all` sobre la misma copia comprueba también HEAD, `sha256`,
   imagen, versiones, entradas, referencia y resultados de ambos trabajos.
   Exige salida 0, `PASSED`, `integrity` y `cleanup` en `OK`. Para notebooks
   exige `reference.commit` igual a la base y la misma `reference.sha256`.
   Las órdenes parciales no acreditan una cobertura mayor. Si cambia el
   manifiesto, justifica la diferencia con el diff y la [identidad del
   contenido](harness-referencia.md#identidad-del-cambio). Investiga toda
   discrepancia sin explicar antes de avanzar.
4. Registra juntos los resultados y el último paso válido con permiso.
   Con `FAILED`, analiza y corrige el incumplimiento. Ante aislamiento,
   integridad o limpieza inciertos, detén la prueba afectada. Nunca ejecutes
   las pruebas en el host. La descarga del INE y la generación de Silver
   se verifican en CI.

### Recuperación y veredicto

Si falta una entrega, está truncada o se perdió el contexto, usa primero el
registro que ya verificaste para el mismo cambio. Si es insuficiente, solicita
al rol afectado que complete el dato o renueve su propia comprobación sin
editar. Si la delegación terminó y no puede retomarse, abre otra para esa
verificación con los permisos habituales. Conserva el ciclo y la evidencia
independiente válida. No pidas al usuario recuperar sesiones ni repitas una
orden denegada. Si el intento dirigido no resuelve la carencia, explica qué
falta y espera antes de repetirlo. Nunca publiques con evidencia obligatoria
ausente o contradictoria.

| Resultado | Actuación del Planner |
| --- | --- |
| Local favorable, solo falta CI | Mantén `REVIEWING` y solicita la autorización del borrador en ese turno. |
| `APPROVED` | Presenta los criterios y la CI del HEAD revisado. Solicita aprobación humana final de ese SHA. |
| `REJECTED` | Explica el incumplimiento. Delega la corrección autorizada y pide revisión independiente del nuevo cambio. |
| `BLOCKED` | Recupera la evidencia si está en tu mano. Si persiste el impedimento, registra la causa, el último paso válido y cómo reanudarlo. |

Cada ejecución admite **tres ciclos de implementación y revisión**, incluido
el primero. Solo una nueva corrección consume otro ciclo. Reanudar por cuota,
interrupción, recuperación de evidencia o CI conserva el actual. Al llegar
al límite con incumplimientos pendientes solicita intervención humana.

## 4. Estados de la tarea

Registra el seguimiento en la ficha fuera de las pruebas. Tras publicar,
conserva las transiciones en la conversación y prepara el resumen para el
PR y el cierre. No alteres el HEAD para documentar su propio veredicto.

| Estado | Cuándo se registra |
| --- | --- |
| `DRAFT` | El Planner está preparando la especificación. |
| `AWAITING_APPROVAL` | Falta la aprobación explícita o el registro local de la ficha. |
| `APPROVED` | Aprobación humana registrada y primer commit de especificación verificado. |
| `IMPLEMENTING` | El Planner ha delegado el trabajo aprobado al Developer. |
| `REVIEWING` | Revisión local, autorización del borrador, CI y revisión definitiva del mismo cambio. Un `REJECTED` puede devolver la tarea a `IMPLEMENTING` dentro del límite acordado. |
| `AWAITING_FINAL_APPROVAL` | El Reviewer ha emitido `APPROVED` y el Planner ha presentado la implementación revisada al usuario. |
| `AWAITING_MERGE` | La aprobación humana de la implementación está registrada. Quedan por confirmar los requisitos del PR o la integración. |
| `AWAITING_CLOSE` | El PR del cambio se ha integrado y queda pendiente registrar el cierre. |
| `COMPLETED` | El cambio y el registro de cierre están integrados en `main`. |
| `BLOCKED` | Falta una condición indispensable para seguir. La ficha identifica el último estado válido y qué permitirá reanudarlo. |

## 5. Integrar y cerrar

Registra por separado la aprobación explícita del usuario sobre la especificación y sobre la implementación revisada. La autorización de una herramienta de OpenCode cubre la operación solicitada. Las decisiones metodológicas, arquitectónicas o del harness que requieran acuerdo del equipo siguen su procedimiento de aprobación colectiva.

### Publicar el borrador y obtener evidencia

1. Tras la revisión local favorable, presenta el diff completo, la revisión
   aprobada, los resultados y lo pendiente. Solicita autorización humana
   específica para publicar ese cambio en la rama indicada y abrir o actualizar
   un PR **en borrador**. Registra persona, fecha, alcance y referencia. Si
   falta, permanece en `REVIEWING` sin publicar. Una denegación de OpenCode
   detiene la operación correspondiente.
2. Con esa autorización, usa «Permitir una vez» por operación, sin `--auto`.
   Usa `stage <archivo> …` y revisa el contenido completo del índice con
   `python -I -B .opencode/planner_git.py index-diff`. Contrasta el
   diff con lo revisado, incluida la ficha y las altas y bajas. Tras `commit <mensaje>`,
   verifica el SHA, la limpieza, `scope` e `identity`. El primer commit que
   registra exactamente el diff revisado conserva su revisión local si
   `review_sha256` coincide y solo se añadió el seguimiento autorizado.
   Si hay diferencias, resuélvelas antes de publicar. Usa `publish` y,
   si falta el borrador, `pr-create`. Nunca actualices un PR listo sin que
   la persona lo devuelva a borrador. Cada publicación requiere autorización.
3. Identifica el PR con `pr-integration` y la ejecución con `pr-checks` o
   `run-list`. Sin trabajos visibles todavía, mantén `REVIEWING`. Solicita
   permiso para `verify-ci <rama> <PR> <ejecución> <HEAD revisado>`.
   `REVIEWING` (8) es espera. Vuelve a consultar con permiso cuando haya
   novedades, sin repetir publicaciones ni iniciar otro ciclo. Con `FAILED`
   investiga. Ante una base distinta, busca la ejecución vigente. No aceptes
   datos incompatibles o incompletos. Conserva el JSON de `PASSED` con PR,
   rama, base, HEAD, ejecución, intento y trabajos. Distingue el SHA de
   Actions del checkout temporal de integración. Entrega al Reviewer el
   informe y la correspondencia del diff para cerrar los criterios de CI.
   Si el contenido coincide, conserva las pruebas locales sin repetirlas.
4. Solo con `APPROVED` y CI satisfactoria solicita la aprobación humana
   final para ese SHA. Conserva las referencias posteriores a la publicación
   en un resumen para el PR y trasládalas a la ficha con `/close`, sin alterar
   el HEAD para documentar su propia aprobación. Si cambia el HEAD, vuelve
   a `REVIEWING`, renueva la evidencia, el veredicto y la aprobación final.
   Si cambia la especificación, vuelve antes al apartado 1.

### Integración humana

`pr-create` abre un borrador con el issue y un enlace a la ficha fijado al
commit. En una rama ordinaria también incluye el SHA de especificación.
El Planner prepara los apartados de
[la plantilla del PR](../.github/pull_request_template.md) a partir de las
evidencias. La persona autorizada completa el borrador en GitHub y lo marca
listo cuando corresponda. Esa persona integra el PR cuando se cumplan estas
condiciones.

- La especificación está aprobada explícitamente y la implementación cumple sus criterios de aceptación.
- El Reviewer ha comprobado el cambio de forma independiente y ha emitido `APPROVED`.
- El usuario ha aprobado explícitamente la implementación revisada.
- La CI ha ejecutado satisfactoriamente pytest y Ruff.
- Las evidencias, aprobaciones y comprobaciones corresponden al cambio que se integra mediante el PR.

La revisión del PR por otros integrantes es opcional. Vincula el PR al issue e incluye la ficha, el cambio revisado, la evidencia por criterio, los resultados de CI y cualquier cambio autorizado en especificaciones o pruebas protegidas. Si un cambio posterior afecta a lo revisado, vuelve a comprobar los criterios afectados y renueva las aprobaciones que correspondan antes de integrar. Las acciones en GitHub requieren autorización explícita. Durante la incorporación del harness, el trabajo se limita a la copia local.

Tras la integración, `/close <issue>` consulta el PR original con
`pr-integration <PR>`. Comprueba el estado `MERGED`, la base `main` y la
presencia del SHA integrado en `mergeCommit.oid` y de la fecha `mergedAt`.
Vincula al HEAD `headRefOid` del PR la evidencia de los criterios, las dos
aprobaciones, la autorización del borrador, el `APPROVED` del Reviewer y las ejecuciones satisfactorias
de Pytest y Ruff. Repite `verify-ci` con la rama y el HEAD originales o
contrasta la evidencia conservada de ese mismo PR y su ejecución cuando
GitHub ya no exponga el commit temporal o la asociación de la rama eliminada.
Recupera el JSON de `verify-ci` del cuerpo del PR mediante `pr-view` si hace
falta. Contrástalo con la identidad del PR y los enlaces y resultados de los
trabajos en GitHub. Un texto sin corroborar no acredita la CI.
Contrasta el contenido integrado con la base aprobada,
usando el SHA integrado de la consulta. Si GitHub integró mediante *squash*
o *rebase*, contrasta el contenido pertinente aunque cambien los hashes.
Conserva en el PR y el seguimiento el SHA inicial y la referencia de aprobación.
Para tareas históricas sin commit de especificación, usa la evidencia original
y conserva las dos secciones integradas sin migrar la ficha.
Ante datos ausentes, estado o base distintos de los requeridos, o evidencia
que perdió vigencia, conserva la tarea pendiente y señala qué debe resolverse.

Si `diff <base> <integrado>` indica que falta un commit local, el Planner
solicita autorización explícita para la consulta remota y permiso puntual
para `fetch-main`. Repite la comparación después de actualizar `origin/main`.
Si no puede obtener el commit, deja el cierre pendiente.

Cuando se autorice el cierre, el Planner prepara o retoma `issue-<n>-cierre`
desde `origin/main` actualizado. El PR de seguimiento solo actualiza
`tasks/TASK-<issue>.md` con la fecha de integración devuelta en `mergedAt`
y las referencias al PR original, al commit integrado y a la CI.
Comprueba el diff de la ficha, solicita por separado autorización de
publicación y permisos puntuales de preparación y apertura. Reutiliza el
borrador si ya existe. Verifica su CI con `verify-ci` para la rama de cierre
y su propio HEAD antes de la integración humana. El
seguimiento no inicia otra tarea ni otro ciclo de cierre. La ficha de ese PR incorpora `COMPLETED`. El cierre se
confirma cuando ese registro quede en `main`. Usa `pr-close <PR>` para
cerrar un PR abierto sin integrarlo cuando una persona lo autorice.

## 6. Consultar el estado y auditar

- `/status` se usa sin argumentos. Resume en solo lectura los cambios recientes, las tareas, los bloqueos y el siguiente hito. Distingue lo que figura en la ficha de lo que puede corroborarse en Git o GitHub. Si recibe texto adicional, indica la forma de uso.
- `/audit <issue>` contrasta en solo lectura la revisión aprobada, el código revisado y las aprobaciones. Identifica por separado las evidencias del Developer, del Reviewer y de CI. Señala discrepancias, modificaciones posteriores y comprobaciones pendientes.

`/status` y `/audit` respetan el control inicial de solo lectura del Planner.
Después pueden usar `scope` en la rama ordinaria activa, las consultas
Git fijas y `issue-list`, `issue-view`,
`pr-list`, `pr-view`, `pr-integration`, `pr-checks`, `run-list` y `run-view`. `/audit` puede
solicitar permiso puntual para `diff` con dos hashes completos y `verify-ci`. Cuando una
referencia remota sea inaccesible, indícalo en el informe. El carácter de
solo lectura de ambos comandos se establece en sus instrucciones del Planner.
No delegues, edites, prepares archivos ni ejecutes pruebas. Los comandos no
cambian los permisos de una sesión ordinaria. Si necesitas imposición técnica,
usa una sesión nueva de consulta, según la [guía](harness.md#sesión-de-consulta).
Declara pendientes las consultas que esa sesión no permita.

Si la tarea afecta a un hito académico, enlaza sus resultados en la ficha de entrega correspondiente. El integrante que documenta el hito actualiza el roadmap con esas evidencias. La actividad se marca como completada cuando se han comprobado sus requisitos aplicables.
