# TASK-5 — Incorporar el harness para el piloto de la fase 5

- **Estado** — `COMPLETED`.
- **Issue** — [#5 · Incorporar el harness para el piloto de la fase 5](https://github.com/ErnesGS/MiInflacion/issues/5). Asignación opcional, sin responsable asignado.
- **Rama** — `codex/fase-5-preparacion-harness`.
- **Commit base** — `24003283d6a5b967bdae8eb6f959c85b74ba3f94`.
- **Cambio a revisar** — `e16b6fb6da24f54fd4814596c0a0b6d8c7c1a23f`. [Diff del PR #4](https://github.com/ErnesGS/MiInflacion/pull/4/files)

## 1. Especificación R1

**Objetivo.** Incorporar a `main` la configuración de OpenCode, la documentación y las plantillas que necesitan los tres integrantes para ejecutar el piloto desde una versión común.

**Alcance.** Los 22 archivos del diff aprobado incluyen `AGENTS.md`, `opencode.jsonc`, los tres agentes, los cinco comandos, la documentación operativa y académica, las plantillas de tarea y PR, y la regla de `.gitignore` para los originales académicos. El workflow de CI y la prueba del Silver se conservan como comprobaciones protegidas. La validación en los tres equipos y la ejecución de la primera tarea corresponden al piloto.

| Criterio | Resultado esperado y comprobación |
| --- | --- |
| `AC-01` | El diff contiene exactamente los 22 archivos aprobados. Comparar `e16b6fb` con el commit base y comprobar que el producto, el workflow y la prueba del Silver quedan fuera del diff. |
| `AC-02` | La configuración define al Planner como principal y a Developer y Reviewer como subagentes, con los cinco comandos y los permisos acordados. Revisar `opencode.jsonc` y las definiciones Markdown. Los modelos se eligen en la configuración personal. |
| `AC-03` | Las dos plantillas permiten registrar el alcance, la evidencia por criterio, las dos aprobaciones humanas, el veredicto independiente y la CI. Comparar ambas con el flujo de trabajo y comprobar que la revisión de compañeros figura como opcional. |
| `AC-04` | La documentación describe el piloto, los enlaces internos tienen destino y el catálogo identifica cómo consultar los originales académicos en local. Verificar los enlaces y la exclusión de los PDF y el HTML mediante `.gitignore`. |
| `AC-05` | Pytest y Ruff pasan para el commit publicado. Verificar que la ejecución de GitHub Actions corresponde al PR #4 y a `e16b6fb`. |

## 2. Aprobación de la especificación

- **Aprobación explícita de R1** — José Manuel aprobó la especificación el 13 de diciembre de 2026.
- **Referencia** — Mensaje «Sí, apruebo la R1. Crea el issue de incorporación, guarda la ficha con su número y pasa al Reviewer el diff de `e16b6fb` y la CI.» La aprobación corresponde al objetivo, alcance y criterios de la sección 1 y al cambio fijado en `e16b6fb6da24f54fd4814596c0a0b6d8c7c1a23f`.
- **Publicación previa** — El usuario autorizó por separado publicar el diff aprobado y abrir el PR #4 en borrador. La R1 registra ese alcance para la revisión independiente.

## 3. Implementación y evidencias

- **Diff** — El parche se aplicó limpiamente sobre el commit base. GitHub confirma 21 archivos nuevos y un cambio en `.gitignore`. Se comprobaron 42 enlaces internos. [Archivos del PR](https://github.com/ErnesGS/MiInflacion/pull/4/files)
- **CI** — La ejecución del PR #4 generó el CSV Silver desde el INE y completó correctamente Pytest y Ruff para `e16b6fb`. [Ejecución 49148551155](https://github.com/ErnesGS/MiInflacion/actions/runs/49148551155)

## 4. Revisión independiente

- **Veredicto** — `APPROVED` para R1 y el commit `e16b6fb6da24f54fd4814596c0a0b6d8c7c1a23f`.
- **Procedencia** — Reviewer de OpenCode en solo lectura, sesión `ses_d8f2d193bffeqTXv7HirA3FCxV`, delegada por el Planner en `ses_d8f2d950affepAVmmk0QSz4N7Z`. Informe final `msg_270d631d7001ANrFbIk7dXQyzH`, recuperado de la sesión hija y atribuido al agente `reviewer`.
- **Reanudación** — El primer informe quedó `BLOCKED` porque la salida del diff se truncó y faltaban enlaces por contrastar. En la misma sesión, el Reviewer recibió el diff completo, su comparación con el parche aprobado y el listado de 42 destinos. El coordinador comprobó que ambos parches tenían el mismo SHA-256. El Reviewer contrastó los encabezados, los identificadores de los archivos y los destinos en la copia de revisión.

| Criterio | Resultado del Reviewer y evidencia |
| --- | --- |
| `AC-01` | Conforme. Contrastó los 22 encabezados y los 22 identificadores del diff con el parche aprobado. Las rutas protegidas quedan fuera del diff. Comprobó la cabecera y el árbol de trabajo limpio. |
| `AC-02` | Conforme en inspección estática. Comprobó los tres roles, los cinco comandos, los permisos declarados y la ausencia de modelos fijados en la configuración compartida. |
| `AC-03` | Conforme. Las dos plantillas registran las evidencias, las aprobaciones, el veredicto y la CI. La revisión de compañeros figura como opcional. |
| `AC-04` | Conforme. Contrastó el listado de 42 enlaces con el parche y sus destinos y encabezados. Comprobó que el catálogo indica la consulta local y que `.gitignore` excluye los originales académicos. |
| `AC-05` | Conforme mediante evidencia externa. Comprobó que la ejecución de GitHub Actions corresponde al PR #4 y al commit revisado y que Pytest y Ruff pasaron. [Ejecución 49148551155](https://github.com/ErnesGS/MiInflacion/actions/runs/49148551155) |

El Reviewer verificó localmente `HEAD` y el estado de Git en solo lectura. La coincidencia íntegra de los parches por SHA-256 la comprobó el coordinador. Pytest y Ruff se ejecutaron en GitHub Actions.

## 5. Aprobación final y cierre

- **Aprobación final de la implementación revisada** — José Manuel aprobó explícitamente el commit [`e16b6fb6da24f54fd4814596c0a0b6d8c7c1a23f`](https://github.com/ErnesGS/MiInflacion/commit/e16b6fb6da24f54fd4814596c0a0b6d8c7c1a23f) el 13 de diciembre de 2026.
- **Referencia de la aprobación** — Mensaje «Sí, apruebo la implementación revisada del commit `e16b6fb`.» en el chat de Codex.
- **Integración** — [PR #4](https://github.com/ErnesGS/MiInflacion/pull/4) integrado en `main` el 13 de diciembre de 2026 a las 20:44 (hora peninsular española), commit [`4cc8d3f4df29c61e939624c7a98078ddfcc1e6f8`](https://github.com/ErnesGS/MiInflacion/commit/4cc8d3f4df29c61e939624c7a98078ddfcc1e6f8). El contenido integrado coincide con el del commit revisado y aprobado `e16b6fb6da24f54fd4814596c0a0b6d8c7c1a23f`.
- **CI del cambio integrado** — Pytest y Ruff pasaron para el commit aprobado. [Ejecución 49148551155](https://github.com/ErnesGS/MiInflacion/actions/runs/49148551155)
- **Registro de cierre** — Esta ficha se incorpora mediante el PR de seguimiento de la rama `codex/issue-5-cierre`, limitado a `tasks/TASK-5.md`.
