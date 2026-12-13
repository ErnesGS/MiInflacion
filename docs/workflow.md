# Flujo de trabajo de MiInflación

GitHub Issues es el backlog compartido de MiInflación. Cualquier integrante puede elegir una tarea disponible y colaborar con otros. Los issues pueden abrirse sin asignar. La asignación es opcional y se puede actualizar. Un issue sin asignar puede especificarse e implementarse con la aprobación correspondiente.

La ficha `tasks/TASK-<issue>.md` vincula el issue con las ramas, los commits y los PR, y conserva la especificación, las aprobaciones y las evidencias. Todo cambio a `main` se integra mediante un pull request (PR).

## 1. Preparar y aprobar la tarea

Con `/task <issue>`, el Planner identifica el issue y comprueba la rama, el estado de Git y el commit base. Prepara la ficha a partir de `tasks/_template.md` con el objetivo, el alcance, las rutas autorizadas y las especificaciones y pruebas protegidas. Si se conocen colaboradores, los registra para facilitar la coordinación.

Identifica cada criterio de aceptación como `AC-xx`. Define el resultado esperado, la comprobación y la evidencia que deberá quedar registrada. Para cada caso de prueba, indica las entradas y, cuando proceda, los casos límite y las tolerancias. Los resultados esperados se derivan de la especificación, los ejemplos de referencia o la metodología aprobada. Si corresponde, enlaza el requisito académico `ACA-…` y consulta la fuente pertinente.

El Planner presenta el plan y espera la aprobación explícita. Registra quién aprobó la especificación, cuándo y qué contenido exacto aprobó. Identifica la revisión con una versión y una referencia verificable al contenido presentado, como el commit que lo contiene o el registro de la aprobación. Añade el seguimiento fuera del bloque aprobado. Si se propone cambiar una especificación vigente, conserva esa revisión mientras se decide sobre la nueva.

## 2. Implementar y comprobar

Antes de empezar, el integrante comunica en el issue de GitHub que inicia el trabajo e indica la parte que va a abordar. Si colaboran varias personas, pueden coordinarse en el mismo issue y actualizar el aviso a medida que cambie el trabajo.

Antes de delegar o reanudar, el Planner consulta la ficha, el estado local de Git, los avisos del issue y las ramas o PR disponibles. Comprueba si hay trabajo previo o simultáneo que se solape con el alcance previsto. Si detecta un solapamiento, señala la parte afectada para coordinarla. Si alguna fuente no está disponible, indica qué pudo verificar.

Con `/implement <issue>`, el Planner comprueba que la aprobación coincide con la revisión de la ficha y que la rama, el commit base y el estado de Git permiten continuar. Si falta aprobación o hace falta cambiar el alcance, los criterios, los resultados esperados, las tolerancias o las pruebas protegidas, presenta el cambio propuesto y espera una nueva aprobación antes de delegar la parte afectada.

El Developer implementa dentro de las rutas autorizadas y desarrolla las pruebas previstas. Cuando proceda aplicar TDD, escribe primero la prueba, comprueba que detecta el problema, implementa el cambio y vuelve a ejecutarla. Conserva las comprobaciones protegidas y solicita aprobación previa para cualquier modificación justificada. Cuando corresponda una comprobación manual, registra su procedimiento, resultado esperado y evidencia.

El Developer comunica los archivos afectados, el commit o diff que identifica el cambio, los comandos ejecutados, los resultados por criterio y las incidencias. El Planner registra el informe cuando recibe el resultado de la sesión delegada y puede identificar su origen.

## 3. Revisar, corregir y reanudar

El Planner entrega al Reviewer la revisión aprobada, el commit base, el diff del cambio y las evidencias del Developer. El Reviewer trabaja en solo lectura. Comprueba los archivos modificados, incluidos los nuevos que Git aún no rastrea, y verifica que el alcance, la especificación y las pruebas protegidas se respetan. Contrasta cada criterio con el cambio y registra su propia evidencia.

Cuando corresponda, el Reviewer ejecuta las comprobaciones autorizadas de pytest y Ruff, con Ruff en modo de comprobación sin correcciones automáticas. Usa una copia de prueba cuando la ejecución pueda producir efectos sobre los archivos. Si queda pendiente una comprobación obligatoria, registra la limitación en su veredicto.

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
| `AWAITING_APPROVAL` | El Planner ha presentado la revisión del plan y espera aprobación humana. |
| `APPROVED` | La aprobación de esa revisión de la especificación está registrada. |
| `IMPLEMENTING` | El Planner ha delegado el trabajo aprobado al Developer. |
| `REVIEWING` | El Developer ha entregado el cambio y el Planner ha solicitado la revisión independiente. Un `REJECTED` puede devolver la tarea a `IMPLEMENTING` dentro del límite acordado. |
| `AWAITING_FINAL_APPROVAL` | El Reviewer ha emitido `APPROVED` y el Planner ha presentado la implementación revisada al usuario. |
| `AWAITING_MERGE` | La aprobación humana de la implementación está registrada. Quedan por confirmar los requisitos del PR o la integración. |
| `AWAITING_CLOSE` | El PR del cambio se ha integrado y queda pendiente registrar el cierre. |
| `COMPLETED` | El cambio y el registro de cierre están integrados en `main`. |
| `BLOCKED` | Falta una condición indispensable para seguir. La ficha identifica el último estado válido y qué permitirá reanudarlo. |

## 5. Integrar y cerrar

Registra por separado la aprobación explícita del usuario sobre la especificación y sobre la implementación revisada. La autorización de una herramienta de OpenCode cubre la operación solicitada. Las decisiones metodológicas, arquitectónicas o del harness que requieran acuerdo del equipo siguen su procedimiento de aprobación colectiva.

Quien desarrolla la tarea puede integrar su PR en GitHub cuando tenga permisos en el repositorio y se cumplan estas condiciones.

- La especificación está aprobada explícitamente y la implementación cumple sus criterios de aceptación.
- El Reviewer ha comprobado el cambio de forma independiente y ha emitido `APPROVED`.
- El usuario ha aprobado explícitamente la implementación revisada.
- La CI ha ejecutado satisfactoriamente pytest y Ruff.
- Las evidencias, aprobaciones y comprobaciones corresponden al cambio que se integra mediante el PR.

La revisión del PR por otros integrantes es opcional. Vincula el PR al issue e incluye la ficha, el cambio revisado, la evidencia por criterio, los resultados de CI y cualquier cambio autorizado en especificaciones o pruebas protegidas. Si un cambio posterior afecta a lo revisado, vuelve a comprobar los criterios afectados y renueva las aprobaciones que correspondan antes de integrar. Las acciones en GitHub requieren autorización explícita. Durante la incorporación del harness, el trabajo se limita a la copia local.

Tras la integración, `/close <issue>` comprueba que el cambio se integró mediante PR, que cumple los criterios obligatorios y que el `APPROVED` del Reviewer, las dos aprobaciones humanas y la CI corresponden al cambio integrado. Si GitHub integró mediante *squash* o *rebase*, contrasta el contenido pertinente aunque cambien los identificadores de los commits. Si falta evidencia o una comprobación perdió vigencia, conserva la tarea pendiente y señala qué debe resolverse.

Cuando se autorice el cierre, prepara una rama de seguimiento desde `main` actualizado y un PR que solo actualice la ficha. Registra la fecha de integración y las referencias al PR original, al commit integrado y a la CI correspondiente. El cierre queda verificado al integrarse ese registro en `main`.

## 6. Consultar el estado y auditar

- `/status` se usa sin argumentos. Resume en solo lectura los cambios recientes, las tareas, los bloqueos y el siguiente hito. Distingue lo que figura en la ficha de lo que puede corroborarse en Git o GitHub. Si recibe texto adicional, indica la forma de uso.
- `/audit <issue>` contrasta en solo lectura la revisión aprobada, el código revisado y las aprobaciones. Identifica por separado las evidencias del Developer, del Reviewer y de CI. Señala discrepancias, modificaciones posteriores y comprobaciones pendientes.

Si la tarea afecta a un hito académico, enlaza sus resultados en la ficha de entrega correspondiente. El integrante que documenta el hito actualiza el roadmap con esas evidencias. La actividad se marca como completada cuando se han comprobado sus requisitos aplicables.
