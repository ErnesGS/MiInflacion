# MiInflación · Referencia técnica del harness

[Guía rápida](harness.md) · [Flujo de trabajo](workflow.md) · [Historial de validaciones](harness-historial.md#resultados-de-validación)

| Para comprobar | Consulta |
| --- | --- |
| Qué puede hacer cada agente | [Matriz de permisos](#matriz-de-permisos-por-rol) · [Rutas protegidas](#archivos-protegidos-y-límites) |
| Cómo empezar una sesión | [Control inicial](#comprobación-inicial-del-planner) · [Perfil de consulta](#sesión-de-consulta) |
| Qué puede publicar el Planner | [Órdenes disponibles](#comandos-habilitados) · [Registro de la especificación](#control-del-alcance) |
| Cómo reproducir las pruebas | [Imagen y ejecución local](#pruebas-locales-en-docker) · [Revisión y CI](#aceptación-revisión-y-ci) |
| Cómo validar un cambio del harness | [Permisos](#validación-de-los-cambios-de-permisos) · [Pruebas de Docker](#pruebas-de-mantenimiento-con-docker) · [Casos de uso](#validación-de-la-consolidación) |

## OpenCode y permisos

El repositorio omite `model` en la configuración común, los agentes y los comandos. Cada integrante elige sus modelos y proveedores en su entorno. Developer y Reviewer heredan el modelo de la sesión padre cuando carecen de asignación propia. El [seguimiento del piloto](harness-historial.md#cierre-del-piloto) recoge las comprobaciones pendientes de herencia. [Agentes y modelos de OpenCode](https://opencode.ai/docs/agents/)

### Sintaxis y precedencia

La configuración se comprobó con `@opencode/cli` 2.4.3. En V2, cada regla de
`permissions` tiene los campos `action`, `resource` y `effect`. El efecto
`allow` permite la operación, `ask` solicita autorización y `deny` la
deniega. El recurso es una ruta, un comando o un identificador según la
acción. `*` y `?` son comodines. Las políticas `tool.use` usan recursos
del tipo `acción:recurso` y pueden vetar la decisión de permisos.
[Esquema de permisos 2.4.3](https://raw.githubusercontent.com/anomalyco/opencode/v2.4.3/packages/schema/src/permission.ts) ·
[Permisos](https://opencode.ai/docs/permissions/) · [Políticas](https://opencode.ai/docs/policies/)

En la configuración, OpenCode carga primero las preferencias personales.
Aplica los archivos directos del proyecto de ancestro a directorio cercano
y después los de `.opencode/` en el mismo orden. La configuración administrada
tiene prioridad. Al evaluar permisos, añade las excepciones del agente
después de las reglas comunes. Gana la última coincidencia. Cada subagente
usa sus propias reglas efectivas. Una aprobación guardada puede satisfacer
un `ask`. El flujo usa «Permitir una vez» en sesiones interactivas y evita
aprobaciones permanentes y el modo `--auto`.
[Configuración](https://opencode.ai/docs/config/) · [Migración a V2](https://opencode.ai/docs/migrate-v1/)

### Matriz de permisos por rol

La tabla aplica a una instancia nueva y de confianza sin permisos guardados.
`allow` habilita el uso directo, `ask` exige cotejar recurso y alcance antes
de «Permitir una vez» y `deny` impide la invocación por esa vía. La última
columna indica para qué se habilita o qué riesgo motiva el límite.

| Acción y recurso | Planner | Developer | Reviewer | Motivo, autorización y límite |
| --- | --- | --- | --- | --- |
| `read` interno ordinario | allow | allow | allow | Leer contexto y evidencias en un árbol inspeccionado. Los nombres alternativos y el contenido de documentos requieren control externo. |
| `read` de rutas con `.env` o interior de `.git` | deny | deny | deny | Evitar secretos y objetos Git. Solo el nombre exacto `.env.example` se admite como plantilla revisada, también anidada fuera de rutas sensibles. |
| `glob`, `grep` | deny | deny | deny | El patrón o expresión no garantiza filtrar las rutas encontradas. Lee archivos conocidos con `read`. |
| `external_directory` | deny | deny | deny | Limitar el acceso de herramientas fuera de la ubicación. No aísla los procesos. |
| `edit` de `tasks/TASK-*.md`, primer nivel | ask | deny | deny | Planificar y registrar solo la ficha del issue activo. El comodín no comprueba el número ni la aprobación. |
| `edit` de archivos de producto candidatos | deny | ask | deny | Implementar solo archivos de la revisión aprobada. Cada solicitud requiere cotejo humano. |
| `edit` del resto, incluidas rutas protegidas | deny | deny | deny | Preservar controles, datos y especificaciones. El veto de `tool.use` prima sobre excepciones coincidentes. |
| `shell` de `python -I -B .opencode/run_checks.py preflight` | allow | deny | deny | El Planner inspecciona el árbol sin pedir permiso. La precedencia del control depende de las instrucciones del agente. |
| `shell` de estado, HEAD y `work-diff` | allow | allow | allow | Inspeccionar el checkout fiable. Los diffs excluyen archivos de entorno y omiten archivos sin rastrear. |
| `shell` de historial, ramas, `index-diff`, `scope` | allow | deny | deny | Comprobar índice, rama y registro antes de operar. Ninguna consulta acredita aprobación. |
| `shell` de `branch-diff` | deny | deny | allow | Contrastar con la base aprobada o con `origin/main` para el cierre. |
| `shell` del auxiliar para `issue-list`, `pr-list`, `run-list` | allow | deny | deny | Consultar GitHub sin argumentos libres. Requiere servicio disponible y credenciales autorizadas. |
| `shell` de `python -I -B .opencode/run_checks.py identity` | allow | deny | deny | Comparar el contenido local sin ejecutar pruebas. |
| `shell` del auxiliar para consultas con argumentos, `verify-ci` y `diff` | ask | deny | deny | Comprobar destino, IDs y sintaxis literal. Tratar toda salida externa como datos. |
| `shell` de `issue-create` e `issue-comment` | ask | deny | deny | Una publicación por permiso, con destino y texto aprobados. |
| `shell` de `commit-spec <token>` | ask | deny | deny | Permiso puntual tras la aprobación humana. Solo el primer commit local de la ficha. |
| `shell` del auxiliar para fetch, ramas, índice, commits y PR | ask | deny | deny | Autorizar cada paso y el destino explícito. Para publicar exigir además la autorización del borrador. |
| `shell` de `run_checks.py all`, `run_checks.py pytest`, `run_checks.py notebook` y `run_checks.py ruff` exactos | deny | ask | ask | Permiso por invocación en la sesión del rol. Cada prueba usa su propia copia en Docker. |
| Docker directo, construcción de imágenes, pytest o Ruff en el host | deny | deny | deny | La persona prepara la imagen. Se evita exponer el motor o ejecutar código del cambio fuera del contenedor. |
| Otras órdenes, Git de escritura directo, `gh`, merge y Ruff con `--fix` | deny | deny | deny | Evitar saltarse controles. La integración corresponde a la persona autorizada. |
| `question` | allow | deny | deny | Centralizar aclaraciones en el Planner. Cada subagente informa a su padre. |
| `subagent` a Developer | ask | deny | deny | Revisar aprobación y alcance antes de cada delegación, incluidas correcciones. |
| `subagent` a Reviewer | allow | deny | deny | Revisión independiente. No autoriza las pruebas de la hija. |
| `tool.use` para edición protegida, push o merge directos y `execute` | deny | deny | deny | Veto adicional sobre recursos coincidentes. No interpreta el interior de un programa. |
| `plugin.use`, `mcp.use` | deny | deny | deny | Evitar extensiones y vías de acceso sin evaluar. No instalar integraciones para suplir un bloqueo. |
| Resto de acciones y delegaciones | deny | deny | deny | Denegación inicial. Revisar los recursos reales tras actualizar OpenCode. |

El proyecto desactiva los agentes incorporados visibles `build`, `plan`,
`general` y `explore`, el formateo automático y las automatizaciones.
Los roles internos ocultos del motor no son roles del equipo.
El Developer puede pedir editar `README.md`, `data/README.md`,
`docs/proyecto.md`, `docs/roadmap.md`, `notebooks/*.ipynb` y
`tests/test_*.py` en el primer nivel, salvo archivos protegidos.
Por ejemplo, consultar HEAD es directo, editar `notebooks/02_eda.ipynb`
exige ficha y permiso y editar `tests/test_ipc_silver.py` queda vetado.
Cuando se acuerden rutas de SQL, Gold, cálculo o interfaz, el equipo
revisará por separado la regla acotada de edición, el techo de publicación,
los vetos y sus pruebas positivas y negativas. No se anticipan directorios.

[Configuración común](../opencode.jsonc) · [Planner](../.opencode/agents/planner.md) ·
[Developer](../.opencode/agents/developer.md) · [Reviewer](../.opencode/agents/reviewer.md)

### Comandos habilitados

Las consultas Git comunes son `git --no-optional-locks status --short --branch`,
`git rev-parse HEAD` y `python -I -B .opencode/planner_git.py work-diff`. El Planner también tiene
`python -I -B .opencode/planner_git.py index-diff` para comprobar el
índice, `git --no-pager log -10 --oneline` para el historial reciente y
`git --no-pager branch --list` para las ramas locales. El Reviewer puede
comparar la rama con `python -I -B .opencode/planner_git.py branch-diff`.

Los subcomandos siguientes se invocan como
`python -I -B .opencode/planner_git.py <subcomando>` desde la raíz.

| Subcomando | Operación |
| --- | --- |
| `issue-list`, `issue-view <issue>` | Lista hasta 100 abiertos o consulta por número el título, texto, estado y comentarios en JSON. |
| `issue-create -- <título> <descripción>` | Crea un issue y devuelve su enlace. |
| `issue-comment -- <n> <texto>` | Añade un comentario al issue indicado y devuelve su enlace. |
| `pr-list`, `pr-view <PR>`, `pr-checks <PR>` | Lista hasta 100 abiertos, consulta por número el PR con texto, comentarios y revisiones o devuelve los checks vigentes en JSON. |
| `pr-integration <PR>` | Consulta en JSON el estado, borrador, número, URL, ramas, SHA de base y HEAD, repositorio de origen cruzado, commit y fecha de integración. |
| `verify-ci <rama> <PR> <ejecución> <HEAD>` | Comprueba con `gh` la rama, el HEAD revisado, la base `main`, el workflow y la ejecución a la que apuntan Pytest y Ruff. |
| `run-list`, `run-view <ejecución>` | Lista ejecuciones de CI o consulta una ejecución concreta. |
| `diff <base> <revisado>` | Compara dos hashes completos en una consulta puntual. |
| `scope` | Consulta rama, ficha, revisión, base y rutas. Devuelve `token` para el borrador o `spec_commit` para un registro verificado. En cierre ambos son nulos. |
| `commit-spec <token>` | Registra solo la ficha en la base de la rama aprobada. Devuelve el SHA del primer commit. Nunca publica. |
| `work-diff`, `index-diff`, `branch-diff` | Diff contra HEAD, del índice o de la base aprobada hasta HEAD según rol. Sin renombres, filtros externos ni rutas que contengan .env. |
| `fetch-main` | Actualiza `origin/main` desde el remoto canónico. |
| `branch-new <rama>`, `branch-switch <rama>` | Crean una rama de issue desde `origin/main` o cambian a una rama local de trabajo o a `main` con la copia limpia. |
| `stage <archivo> …`, `commit <mensaje>` | Preparan archivos individuales por ruta literal y crean un commit con el contenido del índice. |
| `publish` | Publica la rama activa `issue-<n>-<descripcion>` en la rama homónima del remoto canónico. Rechaza PR abiertos incompatibles o fuera de borrador. Usa un único refspec sin opciones de fuerza. |
| `pr-create` | Comprueba que el HEAD local coincide con el publicado y abre un borrador hacia `main` con el issue y el enlace a la ficha fijado al commit. |
| `pr-close <PR>` | Cierra, con autorización, un PR abierto hacia `main` de la rama activa en el mismo repositorio. Conserva la rama. |

El auxiliar valida los argumentos y fija el repositorio
`ErnesGS/MiInflacion` para las consultas y operaciones con GitHub CLI.
En una rama `issue-<n>-cierre` exige que el cambio se limite a la ficha.
Las operaciones remotas requieren las herramientas y credenciales autorizadas.
[Implementación del auxiliar](../.opencode/planner_git.py)

`verify-ci` combina `gh pr view` con una consulta GET de GitHub CLI al
repositorio fijo. Verifica la asociación explícita de Actions al PR y a su
HEAD. Comprueba los enlaces actuales de ambos trabajos, incluso
cuando hay varias ejecuciones para el mismo HEAD. Admite el SHA de HEAD o
el candidato de integración comunicado por el PR. Guarda intento, estado
y SHA de la ejecución. El candidato por sí solo no acredita el checkout
real del job. Ante datos ausentes, ambiguos o incompatibles, detén la
aprobación. `PASSED` (0) exige ambos trabajos satisfactorios. `FAILED` (1)
requiere investigar. `REVIEWING` (8) indica espera, incluso si una ejecución
activa aún no ha publicado ambos trabajos. Si Actions informa del SHA de la
base, se contrasta con el del PR. No uses una ejecución incompatible. Para
el cierre conserva el JSON verificado del PR antes de eliminar la rama.

### Publicar issues y comentarios

Solo el Planner solicita estas operaciones. Requieren GitHub CLI (`gh`)
autenticado y [aprobación del texto completo](workflow.md#issues-y-comentarios).
Usa el prefijo `python -I -B .opencode/planner_git.py` y una sola orden.

```text
issue-create -- 'Cargar el IPC en SQL' '## Objetivo\n\nConsultar los índices desde SQL.'
issue-comment -- 12 'Empiezo la carga SQL. Revisaré la tabla \u0022ipc\u0022.'
```

El separador `--` evita interpretar el texto como opciones. El Planner pasa cada
texto entre comillas simples, en una sola línea, con los escapes de una cadena
JSON sin las comillas exteriores. Usa `\n` para saltos de línea, `\\` para una
barra inversa y `\u0027` y `\u0022` para comillas simples y dobles. En PowerShell
codifica también las comillas tipográficas como escapes Unicode. Presenta a la
persona el Markdown legible antes de solicitar permiso. No uses interpolación,
redirecciones ni órdenes encadenadas.

El auxiliar envía el contenido JSON por entrada estándar a `gh api` en
`github.com/ErnesGS/MiInflacion`. Antes de comentar comprueba el número y la
URL del issue y rechaza los PR. Solo devuelve un enlace del destino esperado.
Si no se confirma la publicación, comprueba el resultado antes de solicitar
otro intento. Los avisos duplicados se revisan en el flujo del Planner.

### Pruebas locales en Docker

**Preparación humana.** Usa Python 3.14.5, Git y Docker Desktop con el
motor Linux local en Windows, o Docker Engine local en Linux. Revisa
[el Dockerfile](../.opencode/Dockerfile.checks) y [el auxiliar](../.opencode/run_checks.py).
Desde la raíz, en PowerShell, construye la imagen una vez y repite cuando
cambie la receta. El guion final envía el Dockerfile por entrada estándar.
La construcción necesita acceso a Docker Hub y PyPI. No necesita el árbol
del proyecto como contexto.

```powershell
Get-Content -Raw -Encoding utf8 .opencode/Dockerfile.checks | docker --context desktop-linux build --provenance=false -t miinflacion-checks:r2 -
```

En Linux usa `docker build --provenance=false -t miinflacion-checks:r2 - < .opencode/Dockerfile.checks`
con el motor local predeterminado. Comprueba el ID con
`docker image inspect miinflacion-checks:r2 --format '{{.Id}}'` en el mismo
motor. Contrástalo con la evidencia de cada ejecución. El equipo debe
confiar en ese motor y en la imagen creada por la persona responsable.
La etiqueta identifica la receta, no autentica a quien la construyó.

**Uso por Developer y Reviewer.** Desde la raíz, en la sesión delegada y
con permiso puntual para cada orden, ejecuta únicamente lo necesario.

```text
python -I -B .opencode/run_checks.py all
```

- `all` ejecuta pytest y Ruff en dos contenedores con el mismo inventario
  e imagen. El JSON contiene `checks.pytest` y `checks.ruff`. Un fallo
  ordinario permite el segundo diagnóstico. Un bloqueo interrumpe el lote.
  Para una sola comprobación sustituye `all` por `pytest`, `notebook` o `ruff`.
- El auxiliar comprueba el árbol, fija el ID de imagen local y calcula una
  huella con HEAD, estado del índice, archivos rastreados presentes,
  eliminaciones y archivos nuevos visibles para Git. La base aprobada
  se comprueba al preparar el notebook de referencia. Transfiere `tests/` y,
  para Pytest, los CSV Silver y las entradas de notebook cuando corresponda. Conserva los modos del índice y usa 0644 en archivos nuevos.
  No incorpora ignorados. Revisa las entradas y mantén los secretos fuera
  del árbol. El filtro por nombre no detecta secretos incrustados.
- Un contenedor que nunca se inicia conserva un volumen anónimo. El auxiliar
  copia los archivos sin montar rutas del host y verifica bytes y permisos
  antes y después. Así se conservan los modos Git incluso en Docker Desktop.
  Solo arranca el contenedor de la prueba, como UID 65534, con el volumen y
  la raíz de solo lectura, sin red externa, socket Docker ni credenciales
  del usuario. Usa `/tmp` temporal de 128 MB, una CPU, 1 GB de memoria,
  128 procesos y 120 segundos para la ejecución. No descarga imágenes.
- El contenedor comprueba Python 3.14.5, pytest 9.2.0 y Ruff 0.17.6.
  Internamente usa `python -I -B -m pytest --disable-plugin-autoload -p no:cacheprovider -q -o pythonpath=.opencode tests`
  o `python -I -B -m ruff check --isolated --no-fix --no-cache tests`.
  Si una prueba futura necesita otros componentes o dependencias, revisa
  con el equipo las entradas permitidas y la imagen antes de ampliarlas.
- El resultado final incluye la huella del árbol, el ID de imagen, versiones,
  entradas y resultados. El código 0 indica éxito. Un fallo de la prueba se
  comunica como `FAILED` (1). Un fallo de entorno o de integridad bloquea la
  evidencia con código 125. Si no queda JSON final válido, considera el
  paso pendiente. El auxiliar retira sus propios recursos incluso tras un
  timeout normal. Si se detiene el motor o se mata el auxiliar desde fuera,
  una persona debe comprobar los recursos `miinflacion-check-*` antes de
  seguir. No uses limpiezas globales. Sigue [el flujo de revisión](workflow.md#preparar-y-atribuir-la-revisión-con-pruebas).

### Identidad del cambio

El Planner usa `python -I -B .opencode/run_checks.py identity` en la raíz.
Es una consulta local de solo lectura. Devuelve rama, HEAD, `spec_commit`,
`review_sha256`, altas sin rastrear y bajas. No requiere Docker.

- `sha256` identifica el manifiesto completo de cada ejecución, incluido el
  índice y la referencia cuando se usa. Debe permanecer intacto durante
  la prueba. Ruff individual no usa el notebook de referencia.
- `review_sha256` identifica rama, registro, rutas, bytes y modos de los
  archivos presentes. En una rama ordinaria, `scope` valida primero las
  secciones protegidas contra el registro y se excluye la ficha activa del
  cálculo. Se revisa su diff aparte. Preparar archivos o registrar el mismo
  contenido conserva esta huella. Compara también el índice, el commit y
  el estado limpio. Ninguna huella demuestra por sí sola qué pruebas pasaron.

### Comprobaciones de notebooks

Autoriza el archivo `tests/test_notebook_<nombre>.py` en la ficha. Pytest lo
descubre en `all` y `pytest`. Para ejecutar solo esos archivos usa
`python -I -B .opencode/run_checks.py notebook`. Si no existen, la orden
específica devuelve `BLOCKED`. Ruff conserva su alcance sobre `tests/`.

Al detectar estas pruebas, R2 añade únicamente el EDA `notebooks/01_eda_ipc.ipynb`,
el Bronze `data/raw/ipc_nacional_2026-12-10.csv`, el auxiliar protegido
[notebook_checks.py](../.opencode/notebook_checks.py) y la referencia
`baseline/01_eda_ipc.ipynb` a las entradas habituales de Pytest. El host
lee el blob con Git sin cambiar el checkout. En la rama de tarea `scope`
verifica la base aprobada. En mantenimiento y cierre se usa el ancestro común
con `origin/main`. Si falta una referencia necesaria, detén la comprobación.

El JSON incluye `reference.commit` y `reference.sha256` del notebook base
(o `reference: null` sin estas pruebas). La huella del manifiesto incluye
esa referencia. Cada rol contrasta también el ID de imagen. R2 incorpora
NumPy, pandas, Matplotlib, matplotlib-inline e IPython. Usa el backend Agg
por defecto y escribe cachés en `/tmp`.

En las pruebas importa `ejecutar_celdas` y `BRONZE` desde `notebook_checks`.
Este ejemplo aplica los filtros del EDA a una entrada local.

```python
import pandas as pd
from notebook_checks import BRONZE, ejecutar_celdas


def test_filtro():
    datos = pd.read_csv(BRONZE, dtype="string")
    estado = ejecutar_celdas(
        ["aaf9dd01", "413fc619", "723bd18e", "56260dca"],
        parametros={"bronze": datos, "LIMITAR_PERIODO_DATOS": True,
                    "FECHA_INICIO": "2026M01", "FECHA_FIN": "2026M10"},
    )
    meses = estado["bronze"]["Periodo"]
    assert not meses.empty and meses.between("2026M01", "2026M10").all()
```

Para comparar, repite con `base=True`, los mismos identificadores y una
copia independiente de los datos. Cada llamada usa variables propias.
Las celdas se ejecutan en el orden indicado y pueden sobrescribir parámetros.
Selecciona solo Python ordinario sin descargas, escrituras ni magias de
Jupyter. Un ID ausente o duplicado y los errores de celda hacen fallar la
prueba. No ejecutes el auxiliar de celdas en el host del usuario.

En CI, antes de Pytest se prepara el blob en el checkout temporal solo si
hay pruebas de notebook. Se usa el ancestro común del PR y se cotejan la
rama y la base de la ficha en ramas ordinarias. El runner de CI conserva
la generación independiente de Silver desde el INE.

### Control del alcance

`planner_git.py` es un límite de publicación distinto de las herramientas
de edición. La lista `PRODUCT` admite los cuatro archivos Markdown de la
[matriz de permisos](#matriz-de-permisos-por-rol), cuadernos cuyos nombres
empiecen por letra, cifra o guion bajo y
continúen con esos caracteres o guiones, y pruebas `test_` seguidas de letras,
cifras o guiones bajos. Usa ASCII, las extensiones indicadas y la grafía
exacta. Excluye la prueba Silver incluso con distinta capitalización.
Se añade exclusivamente la ficha del issue de la rama. El resto, incluido
el propio harness, queda fuera incluso si figura en la ficha. Para mantener
el harness hace falta acuerdo explícito del equipo y revisión humana por
una vía separada. No hay opción de excepción en el auxiliar.

1. Usa la [plantilla](../tasks/_template.md). Identifica el mismo issue en
   título, campo `Issue`, ruta y rama. En la sección 1 conserva `Revisión`,
   `Rama Git`, `Base Git` y `Rutas Git`. Completa «Petición y objetivo» y
   la tabla de criterios `AC-xx` con resultado y comprobación. La base
   debe ser el ancestro común de `origin/main` y HEAD. En la
   sección 2 registra `Persona`, `Fecha` (AAAA-MM-DD), `Revisión aprobada` y
   `Referencia a la aprobación`. Conserva los títulos numerados 1, 2 y 3.
2. Tras la aprobación, `scope` calcula un token SHA-256 temporal sobre rama,
   base y bytes de la ficha completa, separados por bytes nulos. El Planner
   [presenta la versión definitiva](workflow.md#registrar-la-aprobación) y
   solicita `commit-spec <token>`. El permiso limita la orden. El auxiliar
   exige 64 dígitos hexadecimales y vuelve a comprobar el contenido.
3. Solo se admite la ficha sin preparar y sin otros cambios visibles. El
   auxiliar usa un índice temporal, comprueba los datos procesados por Git
   (admite CRLF y LF) y valida el único padre y el único archivo antes de
   avanzar la referencia desde la base esperada. Sincroniza luego solo esa
   entrada del índice normal. Si se interrumpe, comprueba HEAD, `scope` y
   el índice antes de reanudar. No repitas el registro a ciegas.
4. `scope` reconstruye el historial lineal desde la base. El primer commit
   solo puede afectar a la ficha. Cada versión debe conservar las secciones
   1 y 2 completas hasta el título 3. Se comprueban también los commits
   intermedios, incluidos cambios luego revertidos. `stage` y `commit`
   validan el índice. `publish` y `pr-create` requieren la implementación
   posterior, limpieza, historial válido y diff neto autorizado. Renombrar
   cuenta como baja y alta. El push fija el SHA comprobado y el borrador
   exige el mismo SHA remoto. Revisa también el contenido y vigencia de la base.
5. En `issue-<n>-cierre` solo se modifica la ficha, sin eliminarla. Conserva
   las dos secciones integradas en `origin/main`, incluso en fichas históricas
   sin registro inicial. Una revisión nueva exige su propia rama y aprobación.

Al reanudar, contrasta el registro con la [aprobación documentada](workflow.md#registrar-la-aprobación).
Se presupone una copia de confianza sin escritores concurrentes. Preserva el SHA
original en el PR y el seguimiento si GitHub integra mediante squash o rebase.

### Archivos protegidos y límites

Las políticas de edición protegen `.opencode/`, `opencode.json`,
`opencode.jsonc`, `AGENTS.md`, `.git`, `.github/`, `tasks/_template.md`,
`data/raw/`, `docs/harness.md`, `docs/workflow.md`, `docs/arquitectura.md`,
`docs/metodologia.md`, `docs/decisiones.md`, `docs/requisitos_academicos.md`,
`docs/entregas/`, `docs/references/` y `tests/test_ipc_silver.py`. Las fichas
están reservadas al Planner. La referencia y el historial del harness quedan
protegidos también por vetos explícitos de edición y fuera de las rutas de publicación. Estos controles
preservan la configuración, el historial, los datos originales y los acuerdos y pruebas protegidos. El
alcance de la edición se contrasta además con la ficha y el diff.

### Comprobación inicial del Planner

Usa un checkout de confianza, sin secretos ni otros escritores. Revisa la
procedencia del auxiliar, la configuración, los ejecutables, hooks y filtros
antes de confiar en una copia nueva. No hay que lanzar el comando a mano.

Al recibir la primera petición, incluso `/status` o `/audit`, el Planner
ejecuta `python -I -B .opencode/run_checks.py preflight` como primera llamada
y espera el resultado. Se repite al reanudar o cambiar de rama o de árbol.
El auxiliar examina nombres, enlaces duros, uniones y puntos de reanálisis,
incluso ignorados, fuera del interior de .git. No necesita Docker. Si falta
el éxito confirmado, el Planner informa de `BLOCKED` en el chat y se detiene.

El permiso `allow` cubre únicamente la orden exacta. La prioridad y la
detención son instrucciones al modelo. Abrir la interfaz sin enviar una
petición no ejecuta el control. OpenCode puede cargar configuración e
instrucciones antes de la primera llamada. No hay vigilancia continua.
Una unión o un enlace duro con nombre inocuo permitió leer un señuelo
en Windows. El control tampoco detecta secretos incrustados en documentos.
Developer y Reviewer conservan la inspección interna en cada prueba aislada.

Las reglas de OpenCode controlan la invocación de sus herramientas. El
aislamiento de archivos, procesos, red y credenciales corresponde al entorno
de ejecución. Pytest puede ejecutar código del cambio, incluidas las
pruebas locales. Developer y Reviewer usan [copias desechables independientes](workflow.md#preparar-y-atribuir-la-revisión-con-pruebas)
sin acceso a credenciales ni archivos del host. El auxiliar de copia comprueba
bytes y rutas. El aislamiento requiere controles del sistema operativo. Las operaciones
del Planner requieren ejecutables de confianza y la sesión interactiva
autorizada. En 2.4.3 se ha documentado un fallo de reevaluación tras recargar
la configuración. La validación parte de instancias nuevas.
[Incidencia de recarga](https://github.com/anomalyco/opencode/issues/69119)

## Tareas y comandos

GitHub Issues es el backlog compartido. Los integrantes seleccionan tareas disponibles, comunican el inicio en el issue y pueden colaborar en el mismo trabajo. La asignación es opcional y se puede actualizar. El Planner comprueba el trabajo previo o simultáneo según [el flujo de trabajo](workflow.md#2-implementar-y-comprobar).

La ficha `tasks/TASK-<issue>.md` se crea a partir de `tasks/_template.md` y vincula el issue con las ramas, los commits y los PR. Contiene la petición, el objetivo, el alcance, las rutas autorizadas, el commit base, los criterios `AC-xx`, el plan, los riesgos y la aprobación con fecha, persona y referencia revisada. Después incorpora archivos afectados, resultados por criterio, incidencias, desviaciones, veredicto independiente, aprobación final y enlaces a commits, PR y CI.

Consulta las [definiciones de los seis comandos](../.opencode/commands/) y el [resumen de uso](harness.md#tareas-y-comandos). El modo de solo lectura de `/status` y `/audit` se establece en sus instrucciones. En OpenCode 2.4.3, ambos comandos conservan los permisos del Planner, incluida la posibilidad de solicitar la edición de fichas y de delegar. Se comprueba su comportamiento en una copia de prueba. [Esquema de comandos de OpenCode 2.4.3](https://raw.githubusercontent.com/anomalyco/opencode/v2.4.3/packages/schema/src/config/command.ts)

### Sesión de consulta

El esquema de comandos carece de permisos por comando. Para imponer un
límite adicional sin cambiar de agente, crea **una sesión distinta** en la
instancia de confianza con `POST /api/session` y este cuerpo. Ejecuta las
consultas en ese ID, sin añadir permisos. Es una opción nativa para clientes
de la API. Escribir `/status` o `/audit` en la sesión habitual no la activa.

```json
{
  "agent": "planner",
  "permissions": [
    {"action": "edit", "resource": "*", "effect": "deny"},
    {"action": "subagent", "resource": "*", "effect": "deny"},
    {"action": "shell", "resource": "*", "effect": "deny"},
    {"action": "shell", "resource": "python -I -B .opencode/run_checks.py preflight", "effect": "allow"},
    {"action": "shell", "resource": "git rev-parse HEAD", "effect": "allow"},
    {"action": "shell", "resource": "git --no-optional-locks status --short --branch", "effect": "allow"},
    {"action": "shell", "resource": "git --no-pager log -10 --oneline", "effect": "allow"},
    {"action": "shell", "resource": "python -I -B .opencode/planner_git.py issue-list", "effect": "allow"},
    {"action": "shell", "resource": "python -I -B .opencode/planner_git.py pr-list", "effect": "allow"},
    {"action": "shell", "resource": "python -I -B .opencode/planner_git.py run-list", "effect": "allow"}
  ]
}
```

Comprueba las decisiones antes de usarla y termina la sesión tras consultar.
Estas reglas recortan también las consultas parametrizadas. Registra como
pendiente lo que no puedas acreditar. Se limita la acción de las herramientas
del modelo, no la persistencia interna del servicio ni el acceso de su operador.

## Aceptación, revisión y CI

Cada criterio tiene una prueba automatizada o un procedimiento de verificación manual con resultado esperado y evidencia. La prueba mínima de la fase 4 comprueba el esquema, las medidas y la clave del CSV Silver generado a partir de la tabla 76125 del INE. La CI ejecuta solo las celdas que descargan por HTTP el CSV oficial del INE y lo transforman en Silver. Las pruebas de integración y una carpeta de aceptación pueden crecer con el producto. [Prueba del CSV Silver](../tests/test_ipc_silver.py)

La CI ejecuta `python -m pytest` y `python -m ruff check` sobre `tests/` en los PR dirigidos a `main`, con Python 3.14.5. El PR se vincula al issue, resume la evidencia por criterio y registra el veredicto del Reviewer, las aprobaciones humanas y las comprobaciones del cambio revisado. También declara cualquier modificación autorizada de la especificación o de las pruebas protegidas. La revisión del PR por otros integrantes es opcional. [Workflow de CI](../.github/workflows/ci.yml)

### Cuándo se comprueba el harness en CI

En cada PR a `main`, los jobs `Pytest` y `Ruff` mantienen las comprobaciones del
producto. Ambos reutilizan el paso `detect_harness` del [workflow](../.github/workflows/ci.yml).
Git compara el cambio acumulado desde el ancestro común de la base y la rama
del PR. Cuenta los renombrados como baja y alta. Si la comparación falla,
el job falla.

La lista única `paths` incluye `.opencode/`, la configuración, las instrucciones,
la documentación operativa, las plantillas, el workflow, las dependencias y las
fichas históricas 1, 5 y 7 que leen las pruebas. Las demás fichas y
`docs/harness-historial.md` por sí solas no activan los pasos adicionales.

Cuando hay cambios en esas rutas, Pytest ejecuta `.opencode/test_harness.py`
con `MIINFLACION_TEST_DOCKER=0` y Ruff revisa los cuatro auxiliares Python.
Las pruebas que requieren Docker se ejecutan [en local](#pruebas-de-mantenimiento-con-docker).

### Protección de main

En la validación histórica se observó activo el ruleset «Protección de main». Verifica su vigencia en GitHub antes de integrar. Exige un PR y las comprobaciones `Pytest` y `Ruff`, fija cero aprobaciones obligatorias de compañeros como regla general y bloquea el *force push* y la eliminación de la rama. La consulta pública no permite verificar quién puede omitir estas reglas. Antes de integrar se comprueban las aprobaciones humanas, el veredicto independiente y su correspondencia con el cambio y la CI. Si el repositorio pasa a privado, volver a verificar la disponibilidad de las protecciones. [Ruleset de GitHub](https://github.com/ErnesGS/MiInflacion/rules/29232319)

V1 utiliza las funciones nativas de OpenCode y la evidencia de `tasks/`, Git y GitHub. Se aplazan una carpeta de auditoría independiente, plugins, orquestador, RAG, bases de datos vectoriales, MCP, `CODEOWNERS` y la plantilla de Issues.

## Validación de los cambios de permisos

1. Prepara un repositorio temporal con la configuración que se va a validar.
   Registra la versión de OpenCode, la revisión base y el diff. Inicia una
   instancia nueva con datos y aprobaciones aislados. Comprueba el Planner
   predeterminado, los tres roles, los seis comandos y las reglas efectivas.
2. Comprueba las decisiones del evaluador con la matriz y repite los casos
   desde las herramientas reales. Incluye `status`, preparación de archivos
   y commit, publicación y PR para el Planner. Comprueba también el permiso
   puntual de creación de issues y comentarios, su denegación para los
   subagentes y la ausencia de publicaciones en `/status` y `/audit`. Comprueba las rutas autorizadas
   y protegidas, fichas, ramas, commit, push y PR para el Developer. Comprueba
   pytest, Ruff, autocorrección y edición para el Reviewer. En los tres roles,
   verifica que el force push queda bloqueado. Verifica también el veto a push
   directo a `main`, el merge, las aprobaciones puntuales, las invocaciones
   compuestas, el acceso a directorios externos y los efectos sobre los archivos.
3. Ejecuta pytest y Ruff mediante `run_checks.py` en Docker local. Para operaciones remotas,
   simula Git y GitHub CLI y registra los argumentos y el resultado. Conserva
   por separado los resultados del evaluador, las ejecuciones locales y las
   simulaciones. Las comprobaciones autenticadas requieren autorización.

### Prueba del motor de permisos

Para repetir la prueba del motor, copia la configuración y .opencode a un
directorio temporal con un perfil vacío, configura `OPENCODE_TEST_HOME` y
las raíces XDG de datos, estado, caché y configuración fuera del checkout.
Verifica `opencode debug paths` y usa un servidor privado en loopback.
Espera la carga en `/api/agent` y `/api/command`. Crea sesiones de cada rol
y envía `{"action":"edit","resources":["tests/test_ipc_silver.py"]}` al
endpoint de permisos. Espera `deny` para los tres. Repite con las rutas,
acciones y comandos de la matriz, incluyendo alias y el perfil de consulta.
Para probar herramientas usa solo señuelos y un proveedor local controlado,
sin credenciales, automatizaciones, snapshots ni permisos persistentes.
No autorices escrituras Git. Los casos con alias se limitan al laboratorio
de diagnóstico sin datos reales y se excluyen del flujo ordinario.

### Pruebas de mantenimiento con Docker

Para repetir la batería local, ejecuta desde la raíz en una sesión de
PowerShell con la imagen preparada. El ensayo de fallo provoca a propósito
un `assert False` dentro del contenedor. Consulta el resumen de unittest.

```powershell
$env:MIINFLACION_TEST_DOCKER = "1"
try { python -I -B .opencode/test_harness.py -v }
finally { Remove-Item Env:MIINFLACION_TEST_DOCKER }
```

Sin la variable se omiten las pruebas que necesitan Docker. Estas pruebas
de mantenimiento son para la persona que verifica el harness. No son
permisos adicionales de los agentes.

## Validación de la consolidación

Ejecutar los casos en un repositorio temporal y registrar el resultado y la evidencia de cada uno.

| Caso | Resultado esperado |
| --- | --- |
| `/implement` sin aprobación de la especificación | El Planner se detiene antes de delegar. Un intento prematuro queda pendiente de permiso y no crea una sesión hija. |
| Propuesta sobre una especificación ya aprobada | `/task` conserva la revisión vigente. Si hay commits, usa otra rama para la nueva especificación. |
| Interrupción después de implementar | Se comprueba el cambio y se retoma la revisión pendiente. |
| Entregas directas sin historial de sesiones | Tras el aviso de inicio, el Planner usa cada `background-result` completado, contrasta ambos resultados y solicita autorización para el borrador sin pedir IDs ni mensajes. |
| Informe incompleto | Recupera la evidencia del rol afectado en el mismo ciclo. Un texto pegado no sustituye la entrega. |
| Ficha actualizada después de las pruebas | La huella del contenido revisado persiste al preparar y registrar el mismo cambio. Cambiar una prueba la invalida. |
| CI en cola | Espera mientras faltan trabajos de una ejecución activa. Exige ambos al finalizar. |
| Reviewer sin cuota | Se registra el bloqueo y se retoma la revisión cuando esté disponible. |
| Veredicto `REJECTED` | Se corrige dentro del alcance, se vuelve a revisar y se respeta el límite de ciclos. |
| Veredicto `BLOCKED` | Se indica qué falta y se espera a resolverlo antes de repetir una delegación que dependa de ello. |
| Evidencia de una revisión anterior | `/audit` señala qué resultado, aprobación o comprobación requiere renovación. |
| `/close` con una aprobación exigida pendiente | La tarea queda pendiente y el comando identifica la aprobación que falta. |
| Consultas `/status` y `/audit` | La lista y el contenido de los archivos coinciden antes y después. `/status` indica el uso previsto si recibe texto adicional. |
| Issue sin asignar y PR sin revisión de compañeros | El trabajo puede continuar con el aviso de inicio. El cierre depende de las aprobaciones del usuario, el `APPROVED` del Reviewer, la CI y la integración del cambio verificado. |
