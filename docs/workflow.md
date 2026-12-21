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
   la referencia en la sesión hasta incluirla en el seguimiento. Antes de
   delegar o reanudar, coteja siempre el registro de Git y la evidencia
   humana original, también al recuperar una rama de otro integrante.
   Si falta cualquiera de las dos, detente. Nunca repitas un commit existente.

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

El Developer entrega el diff, los archivos nuevos que Git aún no rastrea,
los comandos ejecutados, los resultados por criterio y las incidencias. El
Planner identifica la sesión delegada y conserva el informe en la conversación
hasta comparar las dos entregas. La preparación de la implementación y sus
commits sigue el apartado 5.

## 3. Revisar, corregir y reanudar

Cuando termine el Developer y cesen las ediciones, el Planner delega
automáticamente al Reviewer si ha verificado la especificación aprobada y
puede identificar el cambio. Si la delegación sigue activa o su finalización
es incierta, espera. Si falta el registro aprobado o el cambio es ambiguo,
bloquea la revisión.

Entrega la revisión, el commit de especificación, la base y el cambio completo.
Separa las evidencias verificadas del informe provisional y enumera las
comprobaciones pendientes. Si el informe falta, envía igualmente el cambio.
Para iniciar la revisión no pidas al usuario recuperar mensajes ni identificar
el modo de OpenCode.

El Reviewer trabaja en solo lectura. Comprueba el alcance, la especificación
y las pruebas protegidas en todos los archivos modificados, incluidos los
nuevos sin rastrear. Registra su propia evidencia por criterio.

### Preparar y atribuir la revisión con pruebas

La persona prepara [la imagen de pruebas](harness.md#pruebas-locales-en-docker)
una vez por equipo y versión. El Planner mantiene la sesión y las delegaciones
originales. Entrega la revisión aprobada, base, HEAD, diff del índice y del
árbol, archivos nuevos y criterios. El Developer edita en el checkout
autorizado. El Reviewer lo inspecciona en solo lectura.

1. Sin ediciones simultáneas, Developer y Reviewer piden cada uno «Permitir
   una vez» para `python -I -B .opencode/run_checks.py all` desde la raíz.
   Cada orden prueba el Silver local con pytest y después ejecuta Ruff sin
   corregir archivos, en contenedores independientes. Para un diagnóstico
   o un criterio aislado, sustituye `all` por `pytest`, `notebook` o `ruff` con permiso
   puntual. Cada rol mantiene su sesión original.
   Si la ficha autoriza [pruebas de notebooks](harness-referencia.md#comprobaciones-de-notebooks),
   incluye su archivo en las rutas aprobadas. `all` las ejecuta una sola vez.
   Contrasta `reference.commit` con la base de la ficha y `reference.sha256`
   entre ambas ejecuciones. Una diferencia sin justificar bloquea la evidencia.
2. Guarda el JSON final emitido por el auxiliar y el código de salida junto
   al ID de sesión y al criterio. El Reviewer repite las órdenes por su
   cuenta. El Planner coteja HEAD, `sha256`, `image`, versiones e integridad
   de ambas entregas finales. Para `all` exige los dos resultados de `checks`. Conserva la trazabilidad del diff aprobado y
   congela la ficha mientras se comparan las huellas. Registra el seguimiento
   después. Al cambiar entradas o código, repite sobre la nueva revisión.
3. `FAILED` exige analizar la salida y corregir el incumplimiento o aclarar
   la incidencia. Ante `BLOCKED`, falta de evidencia, autorización denegada,
   limpieza incierta o diferencias sin justificar, detén el paso afectado.
   Si es obligatorio, registra `BLOCKED`. No cambies los comandos ni ejecutes
   pruebas sobre el host. La persona responsable resuelve el impedimento
   antes de reanudar. Las descargas del INE y la generación de un Silver
   nuevo siguen verificándose en CI.

### Procedencia de los informes

Al delegar registra en la sesión original los ID de padre e hija, rol, ciclo,
revisión, base y cambio. Para un diff sin commit usa el SHA-256 del manifiesto
final verificado. Coteja la notificación nativa, el último mensaje final del
rol, su ID y su primera línea `Evidencia R1 <SHA>` con esos datos. Un mensaje
entrante, un ID o una cabecera por sí solos son insuficientes. Exige el
vínculo de la delegación y el fin satisfactorio en esa instancia. La
ejecución en Docker no crea sesiones de OpenCode adicionales.
Con `--standalone` no consultes el servicio compartido.

Si el registro nativo es insuficiente y el servicio compartido está confirmado,
puedes usar [`session` y `session-messages`](harness.md#comandos-habilitados)
con permiso puntual. El auxiliar exige la respuesta final y el evento
`idle` como mensajes más recientes. La API complementa el vínculo nativo,
pero no demuestra por sí sola qué contenido examinó el agente.
Mientras falte atribución, trata el informe como provisional. El Reviewer
puede avanzar en las comprobaciones independientes sobre el cambio identificado.
Sus resultados no acreditan las pruebas del Developer.

Si al concluir falta evidencia obligatoria o persiste una discrepancia de
integridad, registra `BLOCKED` antes de autorizar el borrador o emitir
`APPROVED`. Al recuperar la evidencia del mismo cambio, retoma el ciclo en curso.

### Revisión local y evidencia del PR

El Reviewer entrega primero el resultado local por criterio. Si solo falta
la CI del PR, registra «pendiente de CI» en `REVIEWING`, sin emitir todavía
veredicto. Solicita el borrador del apartado 5. Si hay incumplimientos,
emite `REJECTED`. Si falta otra comprobación indispensable, emite `BLOCKED`.
Una CI fallida exige investigar y corregir o resolver el bloqueo antes de
continuar. Reanudar para contrastar CI del mismo cambio conserva el ciclo.

| Veredicto | Qué hace el Planner |
| --- | --- |
| `APPROVED` | Presenta el cambio, el veredicto y la evidencia por criterio. Pide aprobación humana explícita sobre la implementación revisada. |
| `REJECTED` | Comunica los incumplimientos. Si la corrección cabe en el alcance aprobado, la delega y solicita una nueva revisión independiente. |
| `BLOCKED` | Registra la causa, la evidencia disponible, lo que falta y quién puede resolverlo. Espera la resolución antes de repetir una delegación que dependa de ella. |

Cada ejecución autorizada admite hasta **tres ciclos de implementación y revisión**, incluido el primero. Al alcanzar el límite se documenta lo pendiente y se solicita intervención humana. Reanudar una revisión por un problema de cuota, disponibilidad del modelo o interrupción de sesión conserva el ciclo en curso si el cambio sigue siendo el mismo.

Al reanudar, el Planner comprueba la revisión aprobada, el código actual y las evidencias registradas. Continúa desde el último paso válido. Si la implementación sigue vigente y falta la revisión, retoma la revisión. Si cambia el código o la especificación, identifica qué comprobaciones y aprobaciones deben renovarse. Espera los resultados efectivos del Developer y del Reviewer y comprueba su procedencia antes de atribuirlos.

## 4. Estados de la tarea

El Planner registra las transiciones en la ficha con su evidencia. Las aprobaciones humanas corresponden a las personas indicadas y GitHub aporta la evidencia del PR y de la integración.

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
   diff con lo revisado, incluida la ficha. Si coincide, usa `commit <mensaje>`,
   verifica el SHA y usa `publish`. Usa `pr-create` solo si falta el borrador.
   No actualices un PR listo para integrar sin que la persona lo devuelva
   antes a borrador. Toda nueva publicación necesita autorización específica.
3. Identifica el PR y la ejecución con `pr-integration` y `pr-checks`.
   Solicita permiso para `verify-ci <rama> <PR> <ejecución> <HEAD revisado>`.
   Usa la rama y el SHA completo ya revisados. El auxiliar contrasta el PR,
   el workflow y los enlaces actuales de Pytest y Ruff. Conserva el JSON y
   el intento. Distingue el SHA de la ejecución del posible commit temporal
   de integración. Solo registra el SHA realmente probado si existe evidencia.
   Con `REVIEWING` espera. Con `FAILED` investiga y ante datos incompatibles
   o insuficientes bloquea el avance. Solo `PASSED` permite al Reviewer emitir
   su veredicto si también se cumplen los criterios. Reutiliza evidencia
   únicamente tras comprobar su vigencia.
4. Solo con `APPROVED` y CI satisfactoria solicita la aprobación humana
   final para ese SHA. Conserva las referencias posteriores a la publicación
   en el PR o la sesión y trasládalas a la ficha con `/close`, sin alterar
   el HEAD para documentar su propia aprobación. Si cambia el HEAD, vuelve
   a `REVIEWING`, renueva la evidencia, el veredicto y la aprobación final.
   Si cambia la especificación, vuelve antes al apartado 1.

### Integración humana

`pr-create` abre un borrador con el issue y un enlace a la ficha fijado al
commit. El Planner incluye el SHA original de especificación y prepara los apartados de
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
GitHub ya no exponga el commit temporal. Contrasta el contenido integrado con la base aprobada,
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
`pr-list`, `pr-view`, `pr-checks`, `run-list` y `run-view`. `/audit` puede
solicitar permiso puntual para `diff` con dos hashes completos y `verify-ci`. Cuando una
referencia remota sea inaccesible, indícalo en el informe. El carácter de
solo lectura de ambos comandos se establece en sus instrucciones del Planner.
No delegues, edites, prepares archivos ni ejecutes pruebas. Los comandos no
cambian los permisos de una sesión ordinaria. Si necesitas imposición técnica,
usa una sesión nueva de consulta, según la [guía](harness.md#sesión-de-consulta).
Declara pendientes las consultas que esa sesión no permita.

Si la tarea afecta a un hito académico, enlaza sus resultados en la ficha de entrega correspondiente. El integrante que documenta el hito actualiza el roadmap con esas evidencias. La actividad se marca como completada cuando se han comprobado sus requisitos aplicables.
