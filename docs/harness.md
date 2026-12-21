# MiInflación · Guía rápida del harness

En OpenCode, el Planner coordina, el Developer implementa y el Reviewer
verifica el cambio. Registra por separado **la aprobación de la especificación,
el permiso para publicar el borrador y la aprobación final del cambio**.

[Flujo paso a paso](workflow.md) · [Referencia técnica](harness-referencia.md) · [Historial y evidencias](harness-historial.md)

## Comprobación inicial del Planner

Abre OpenCode en la raíz de una [copia de confianza](harness-referencia.md#comprobación-inicial-del-planner),
sin secretos ni ediciones simultáneas. **El Planner ejecuta el `preflight`
automáticamente** con la primera petición, incluso `/status` o `/audit`.
Lo repite al reanudar o al cambiar de rama o de árbol.

Si no confirma el éxito, se detiene y comunica `BLOCKED` en el chat sin
modificar archivos. El orden depende de que el modelo siga la instrucción.
Abrir la interfaz por sí solo no activa el control.

## Tareas y comandos

Elige un issue de GitHub o propón uno con `/issue`. Para comentar, pide al
Planner, por ejemplo, «Indica en el issue 12 que empiezo la carga SQL».
En `/implement` te ofrecerá publicar el aviso si falta. También puedes hacerlo
manualmente. [Revisa y autoriza cada publicación](workflow.md#issues-y-comentarios).
El Planner comprueba si hay trabajo en curso y vincula la rama con la [ficha](../tasks/_template.md)
`tasks/TASK-<issue>.md`. El cambio se integra mediante un pull request (PR).

| En OpenCode | Qué hace el Planner |
| --- | --- |
| `/issue <objetivo>` | Busca posibles duplicados y propone un issue. Tras tu autorización lo crea y devuelve el enlace. |
| `/task <issue>` | Prepara la ficha y, tras tu aprobación y permiso puntual, registra la especificación en Git. |
| `/implement <issue>` | Verifica la aprobación y continúa desde el último paso válido de implementación, revisión o preparación del PR. |
| `/status` | Resume cambios, tareas, bloqueos y próximo hito. |
| `/audit <issue>` | Contrasta la ficha con Git, el PR y la integración continua (CI). Señala qué falta por verificar. |
| `/close <issue>` | Verifica la integración y prepara, con autorización, un segundo PR limitado a la ficha. |

### Sesión de consulta

`/status` y `/audit` son de solo lectura por instrucción. Conservan los permisos
del Planner. Para impedir técnicamente que editen o deleguen, usa el
[perfil de consulta en una sesión nueva](harness-referencia.md#sesión-de-consulta).

## Permisos por rol

Usa sesiones interactivas sin permisos guardados ni `--auto`.
«Permitir una vez» cubre solo la operación mostrada.

| Rol | Puede hacer directamente | Requiere «Permitir una vez» |
| --- | --- | --- |
| Planner | Consultar el estado y delegar al Reviewer. | Editar la ficha, delegar al Developer, hacer consultas parametrizadas y modificar Git o GitHub, incluido crear issues y añadir comentarios. |
| Developer | Leer el cambio y entregar el diff, los archivos nuevos y la evidencia. | Cada edición autorizada por la ficha y el rol. Cada invocación de pruebas. |
| Reviewer | Revisar en solo lectura y emitir un veredicto independiente. | Cada invocación de pruebas, aunque ya la haya ejecutado el Developer. |

Ningún agente puede editar archivos protegidos, ejecutar Docker directamente
ni integrar un PR. Los subagentes heredan el modelo de la sesión salvo
que el integrante les asigne uno propio.

[Matriz completa con ejemplos](harness-referencia.md#matriz-de-permisos-por-rol) · [Archivos protegidos](harness-referencia.md#archivos-protegidos-y-límites) · [Reglas del proyecto](../AGENTS.md)

### Comandos habilitados

El Planner usa [`planner_git.py`](../.opencode/planner_git.py) para preparar
ramas, índice, commits y PR. Comprueba el destino antes de autorizar cada
operación. El [catálogo de órdenes](harness-referencia.md#comandos-habilitados)
incluye las consultas para verificar el origen de los informes.

## Qué revisar antes de aprobar

### Control del alcance

Revisa la base, las rutas y las pruebas de cada criterio. Tras tu aprobación,
el Planner presenta la ficha definitiva. Comprueba esa versión antes de
autorizar `commit-spec` con «Permitir una vez». Solo registra la ficha en
tu rama local. No tienes que copiar hashes ni ejecutar comandos externos.

Antes de implementar, el Planner [verifica el primer commit](harness-referencia.md#control-del-alcance)
y la evidencia de aprobación. Las secciones 1 y 2 quedan protegidas.
Si cambia el alcance, [aprueba otra revisión](workflow.md#cambiar-una-revisión-aprobada).

### Pruebas locales en Docker

[Prepara la imagen de pruebas](harness-referencia.md#pruebas-locales-en-docker)
una vez por equipo y versión. Developer y Reviewer solicitan cada uno
`python -I -B .opencode/run_checks.py all`. Pytest y Ruff se ejecutan por separado.
Cada ejecución usa una copia desechable de solo lectura, sin red externa ni credenciales del usuario.

El Planner [verifica el origen de ambos informes y las pruebas](workflow.md#preparar-y-atribuir-la-revisión-con-pruebas)
y compara resultados, commit, huella, imagen y versiones. Ante `FAILED`,
investiga el fallo. Ante `BLOCKED` o evidencia insuficiente, detén el paso afectado.

Con la imagen R2, `all` incluye las pruebas `tests/test_notebook_*.py`.
Para aislarlas solicita `python -I -B .opencode/run_checks.py notebook`.
Comprueba el commit y la huella de referencia. [Ejemplo y entradas permitidas](harness-referencia.md#comprobaciones-de-notebooks).

### Aceptación, revisión y CI

1. **Borrador.** Tras una revisión local favorable, comprueba el diff completo y
   las evidencias antes de autorizar cada publicación. Si solo falta la CI,
   la tarea sigue en `REVIEWING` sin veredicto.
2. **Aprobación final.** Comprueba con `verify-ci` que Pytest y Ruff pasaron
   en la [CI](../.github/workflows/ci.yml) y exige `APPROVED` del Reviewer
   para ese mismo cambio. Si cambia el HEAD del PR,
   renueva las evidencias, el veredicto y la aprobación.
3. **Cierre.** La persona autorizada integra el PR. Tras `/close`, comprueba
   que el registro `COMPLETED` del segundo PR también esté en `main`.

Con `REJECTED`, el Planner delega la corrección dentro del alcance aprobado y pide
otra revisión. El límite es de **tres ciclos** por ejecución, incluido el
primero. Si la tarea sigue sin resolverse, hace falta intervención humana.
[Correcciones y reanudación](workflow.md#3-revisar-corregir-y-reanudar)

## Contexto académico

Vincula cada [requisito aplicable](requisitos_academicos.md) con su criterio
y evidencia. Distingue las exigencias oficiales de las recomendaciones y los
[acuerdos del equipo](decisiones.md). Si las fuentes discrepan, confirma cuál
rige antes de avanzar. [Fuentes y antecedentes](harness-historial.md#contexto-académico)

## Mantenimiento y seguimiento

Los cambios del harness requieren acuerdo explícito del equipo y revisión
humana por separado. Consulta el [protocolo de validación](harness-referencia.md#validación-de-los-cambios-de-permisos),
el [registro de fases](harness-historial.md#registro-de-fases), el
[seguimiento del piloto](harness-historial.md#cierre-del-piloto) y las
[comprobaciones pendientes](harness-historial.md#comprobaciones-pendientes).
