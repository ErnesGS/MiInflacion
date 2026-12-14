# Actividad 1. Python, fuentes, EDA y limpieza

Documento central de la entrega. Recoge la idea candidata, los datos que necesita el producto, la ficha de las fuentes, el EDA, el diagnóstico, las decisiones de limpieza, la validación, la comparación antes/después y las conclusiones de viabilidad. El análisis se ha hecho con una muestra real del INE y el pipeline ejecutable está en el cuaderno enlazado.

## Enlaces y evidencias

Los enlaces a la muestra, al cuaderno y a las dependencias fijan la revisión de referencia de esta ficha. Para el flujo actual de generación de Silver, consulta las [instrucciones de datos](../../data/README.md).

| Elemento | Enlace |
| --- | --- |
| Definición del producto | [README.md](../../README.md) |
| Cuaderno ejecutable | [notebooks/01_eda_ipc.ipynb](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/notebooks/01_eda_ipc.ipynb) |
| Bronze | [data/raw/ipc_nacional_2026-11-22.csv](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/data/raw/ipc_nacional_2026-11-22.csv) |
| Silver | [data/silver/ipc_nacional_grupos.csv](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/data/silver/ipc_nacional_grupos.csv) |
| Instrucciones de reproducción de referencia | [data/README.md](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/data/README.md) |
| Dependencias | [requirements.txt](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/requirements.txt) |
| Ficheros excluidos del repositorio | [.gitignore](../../.gitignore) |

## 1. Idea candidata

- **Nombre:** *MiInflación*.
- **Detalles:** Explicados en [README.md](../../README.md)

## 2. Datos necesarios

| Información | Uso en el producto | Situación |
| --- | --- | --- |
| Grupo de consumo | Une el gasto del hogar con un índice oficial | Seis grupos, con código y nombre |
| Tipo de dato | Confirma que la cifra es un nivel de índice y no una tasa ya publicada | Constante `Índice` en la muestra |
| Mes | Define el periodo de comparación | `2025-01` a `2026-10`, 22 meses |
| Valor del índice | Numerador y denominador de la variación de cada grupo | Columna `Total` del CSV, exportada como `valor` |
| Ámbito y base | Interpretan el índice (España, base 2025) | Metadatos de la tabla 76125 |
| Gasto mensual del hogar | Peso de cada grupo en la cesta | Pendiente: lo aporta el usuario, no el INE |

La variación de un grupo entre el mes inicial `0` y el mes `t` es `índice_t / índice_0 - 1`. El coste estimado de la cesta es la suma de `gasto_grupo * índice_t / índice_0`. Para calcularlo hacen falta índices positivos en los dos meses y una correspondencia explícita entre la categoría del formulario y el código ECOICOP.

Grupos presentes en la muestra, con 22 meses cada uno:

| Código | Categoría |
| --- | --- |
| 01 | Alimentos y bebidas no alcohólicas |
| 02 | Bebidas alcohólicas y tabaco |
| 04 | Vivienda, agua, electricidad, gas y otros combustibles |
| 07 | Transporte |
| 09 | Actividades recreativas, deporte y cultura |
| 11 | Restaurantes y servicios de alojamiento |

El IPC nacional tiene más grupos (03 vestido y calzado, 05 muebles y hogar, 06 sanidad, 08 información y comunicaciones, 10 enseñanza, 12 seguros y servicios financieros y 13 cuidado personal y otros). No forman parte de la selección actual y quedan fuera del alcance de esta entrega.

## 3. Fichas de fuentes

### INE, tabla 76125 (IPC base 2025)

#### Origen y acceso

| Campo | Información |
| --- | --- |
| Proveedor | Instituto Nacional de Estadística (INE) |
| Operación | Índice de Precios de Consumo (IPC), base 2025 |
| Tabla | 76125, «Índices nacionales: general y de grupos ECOICOP ver.2» |
| Página de la tabla | [Tabla 76125](https://www.ine.es/jaxiT3/Tabla.htm?t=76125) |
| Resultados nacionales | [INEbase, base 2025](https://www.ine.es/dynt3/inebase/index.htm?capsel=12766&padre=12764) |
| CSV completo | [76125.csv](https://www.ine.es/jaxiT3/files/t/csv_bdsc/76125.csv) |
| Método de esta muestra | Descarga manual del CSV separado por punto y coma |
| Formato | CSV, separador `;`, decimal `,`, codificación cp1252 |
| Fichero versionado | [data/raw/ipc_nacional_2026-11-22.csv](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/data/raw/ipc_nacional_2026-11-22.csv) |
| Fecha de consulta documentada | 22/11/2026 |
| Última actualización indicada en la tabla | 13/11/2026 |
| Método previsto de actualización | API JSON del INE (Implementada) |

Los pasos para repetir la descarga de la selección están en [data/README.md](../../data/README.md). El CSV completo de la tabla se puede filtrar en memoria a los seis grupos, la medida `Índice` y los meses de la ventana.

#### Condiciones de uso

El INE establece como licencia general para su información estadística la **Creative Commons Reconocimiento 4.0 Internacional (CC BY 4.0)**, salvo indicación específica. Evidencia: [aviso legal del INE](https://www.ine.es/aviso_legal/).

Con esa licencia, la muestra se puede copiar, transformar y publicar en el repositorio para este proyecto, incluso con fines comerciales, siempre que se respeten estas condiciones:

- Citar al INE como fuente.
- Indicar la fecha de actualización cuando conste en el original.
- No desnaturalizar el sentido de la información.
- No sugerir que el INE patrocina o respalda el producto.

Atribución propuesta por el INE para datos transformados: «Elaboración propia con datos extraídos del sitio web del INE: www.ine.es».

#### Protección y privacidad

Cada fila es un agregado nacional. El fichero no contiene personas, compras, direcciones ni identificadores personales. No hay información sensible ni confidencial en las columnas utilizadas. Puede versionarse el CSV de `data/raw/` junto con el código.

Los presupuestos del hogar, cuando existan, se introducirán en la aplicación y no se incorporan a esta fuente ni a este repositorio. El cuaderno no usa credenciales. La clave de API queda fuera del repositorio.

#### Frecuencia y cobertura

| Campo | Información |
| --- | --- |
| Periodicidad del IPC | Mensual |
| Publicación | El mes estadístico aparece en el mes siguiente |
| Periodo de la muestra | Enero de 2025 a octubre de 2026, 22 meses consecutivos |
| Ámbito | España, conjunto nacional |
| Población de referencia del IPC | Personas que residen en viviendas familiares en España |
| Cobertura de categorías | 6 de 13 grupos ECOICOP ver.2 |
| Metodología | [IPC base 2025 (PDF)](https://www.ine.es/metodologia/t25/metodologia_IPC_base_2025.pdf) |

#### Granularidad y variables

Una fila es el valor del índice de un grupo ECOICOP para un mes y un ámbito. No representa una transacción ni un consumidor. La clave de observación es `ámbito + código ECOICOP + mes + base`.

| Campo original | En la muestra | Tipo en el análisis | Unidad |
| --- | --- | --- | --- |
| `Grupos ECOICOP ver.2` | Código de dos dígitos y nombre | `codigo`, `categoria` | Clasificación ECOICOP ver.2 |
| `Tipo de dato` | Siempre `Índice` | `medida` | Nivel del índice |
| `Periodo` | `AAAAMmm`, por ejemplo `2025M01` | `mes` | Mes |
| `Total` | Decimal con coma y tres cifras | `valor` (`Float64`) | Puntos de índice |

`Total` es un índice, no un precio en euros. Un valor de 103 significa un nivel de 103 puntos respecto a la base 2025. Los valores originales usan tres decimales y coma decimal.

### API JSON del INE (no utilizada en esta entrega)

| Campo | Información |
| --- | --- |
| Proveedor | Instituto Nacional de Estadística (INE) |
| Documentación | [INE, obtener datos de una tabla mediante API](https://www.ine.es/dyngs/DAB/es/index.htm?cid=1102) |
| Endpoint de referencia | `https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/76125` |
| Formato | JSON |
| Estado | Configurada; no se usa en esta entrega |

## 4. Código y reproducción

El pipeline completo está en [notebooks/01_eda_ipc.ipynb](https://github.com/ErnesGS/MiInflacion/blob/2fa1b046d8910b0f6d5246946630ff06ee91b63a/notebooks/01_eda_ipc.ipynb). El cuaderno se ejecuta de principio a fin y produce la tabla de análisis `muestra`; la última sección escribe la capa silver. No hay pasos manuales ocultos ni se sobrescribe el original de `data/raw/`.

Correspondencia entre las secciones del cuaderno y el trabajo pedido:

| Sección del cuaderno | Contenido |
| --- | --- |
| 1. Fuente y reproducción | Ficha resumida, licencia, pasos de descarga y localización del CSV |
| Lectura web del INE | Descarga opcional del CSV completo y filtrado a los seis grupos |
| Lectura del archivo local | Carga del original versionado, control de cabecera, codificación y SHA-256 |
| 2. Inspección, tipos y formatos | Diagnóstico de tipos, separación de código y nombre, normalización de mes y valor |
| 3. Nulos y controles de calidad | Ausencias, marcas `..`, valores ilegibles, índices no positivos y nombres inesperados |
| 4. Duplicados y cobertura mensual | Claves repetidas, conflictos y calendario esperado de 6 × 22 combinaciones |
| 5. Distribución y evolución | Resumen numérico, series del índice y reescalado a enero de 2025 = 100 |
| 6. Variación mensual y atípicos | Tasas mensuales, criterio de Tukey y conservación de movimientos válidos |
| 7. Resultados y conclusiones | Comparación de etapas y lectura de viabilidad |

## 5. EDA y diagnóstico

El diagnóstico reproducible está en las secciones 2 a 7 del cuaderno. Se conserva el texto original durante la lectura para distinguir celdas vacías, marcas de ausencia y valores ilegibles antes de convertir tipos.

| Control | Resultado en la muestra |
| --- | --- |
| Dimensiones | 132 filas, 4 columnas |
| Tipos al leer | Las cuatro columnas llegan como `string` |
| Codificación | cp1252 |
| Celdas ausentes | 0 |
| Filas exactas duplicadas | 0 |
| Claves repetidas (ámbito, grupo, mes, base) | 0 |
| Claves con valores en conflicto | 0 |
| Periodo fuera de `AAAAMmm` | 0 |
| `Total` ilegible o no finito | 0 |
| Índice cero o negativo | 0 |
| Nombre de grupo distinto del esperado para su código | 0 |
| Meses por grupo | 22 de 22, de 2025-01 a 2026-10, sin huecos |
| Combinaciones con registro | 132 de 132 |
| Combinaciones con índice apto | 132 de 132 |
| Tasas mensuales calculables | 126 de 126 (el primer mes de cada grupo no tiene tasa) |

Resumen del índice por grupo en la ventana:

| Código | Categoría | Mínimo | Máximo | Media | Cambio 2025-01 a 2026-10 |
| --- | --- | --- | --- | --- | --- |
| 01 | Alimentos y bebidas no alcohólicas | 98,847 | 103,154 | 101,016 | +4,36 % |
| 02 | Bebidas alcohólicas y tabaco | 98,780 | 103,685 | 101,544 | +4,68 % |
| 04 | Vivienda, agua, electricidad, gas y otros combustibles | 97,964 | 109,037 | 101,828 | +9,08 % |
| 07 | Transporte | 98,445 | 110,635 | 102,693 | +10,98 % |
| 09 | Actividades recreativas, deporte y cultura | 96,927 | 106,198 | 100,987 | +6,27 % |
| 11 | Restaurantes y servicios de alojamiento | 96,723 | 106,550 | 102,074 | +9,86 % |

La tasa mensual es `100 * (índice del mes / índice del mes anterior - 1)`. El mínimo observado es -4,77 % en el grupo 09, en 2025-09. El máximo es +4,49 % en el grupo 04, en 2026-06.

Los gráficos de las secciones 5 y 6 muestran el nivel oficial (base 2025), la misma serie reescalada con enero de 2025 = 100 y la variación mensual por grupo. El reescalado hace comparables los grupos dentro de la ventana del producto.

## 6. Decisiones de limpieza

El original de `data/raw/` no se modifica. El cuaderno aplica estos pasos en memoria, en este orden. Cada uno responde a un problema visto en la lectura o a un control que debía quedar registrado.

| Paso | Decisión | Motivo |
| --- | --- | --- |
| Carga | Leer el CSV como texto, con separador `;` y cp1252 si UTF-8 falla | Conservar celdas vacías, marcas del INE y valores ilegibles antes de convertir |
| Espacios | Recortar espacios exteriores y tratar la cadena vacía como ausente | Evitar códigos o meses que fallen por un espacio |
| Grupo | Separar código y nombre. Aceptar `011` como código 11 | El campo del INE mezcla código y etiqueta; controla la presentación con tres dígitos |
| Periodo | Aceptar solo `AAAAMmm` y convertirlo a periodo mensual | El texto `2025M01` no se puede ordenar ni restar como fecha |
| Valor | Aceptar un decimal con coma y convertirlo a número. Tratar `..`, `...` y `…` como ausentes | Pasar de texto a `Float64` sin inventar valores |
| Alcance | Conservar los seis grupos, la medida `Índice` y los meses 2025-01 a 2026-10 | Es la selección que usa el producto |
| Duplicados | Controlar claves y valores duplicados | De haber conflictos, no elegir ni promediar por defecto |
| Atípicos | Conservar las 10 tasas fuera de los límites del RIC | Son movimientos posibles del índice, no errores de formato |
| Imputación | No sustituir valores | No hay ausencias; inventar un mes rompería la serie oficial |
| Borrado de filas | No eliminar filas de la selección | Los 132 registros pasan los controles de formato y de dominio |

## 7. Validación

| Etapa | Observaciones |
| --- | --- |
| Exportación leída | 132 filas y 4 columnas |
| Filas que pasan los filtros | 132 |
| Combinaciones únicas con registro | 132 |
| Combinaciones con índice apto | 132 |
| Tasas mensuales calculables | 126 |
| Silver exportada | 132 filas y 7 columnas |
| Nulos en silver | 0 |
| Duplicados en silver | 0 |
| Códigos con 22 meses | 6 de 6 |

Reglas de dominio comprobadas: meses dentro de `2025-01`–`2026-10`, un único registro por `ámbito + código + mes + base`, índice finito y positivo, y nombre de grupo coherente con su código. El SHA-256 del original coincide con la huella de referencia del cuaderno, de modo que la muestra versionada es la esperada.

## 8. Resultados y comparación antes/después

| | Original (`data/raw`) | Silver (`data/silver`) |
| --- | --- | --- |
| Fichero | `ipc_nacional_2026-11-22.csv` | `ipc_nacional_grupos.csv` |
| Filas | 132 | 132 |
| Columnas | 4 | 7 |
| Codificación | cp1252 | UTF-8 con BOM |
| Separador | `;` | `,` |
| Decimal | Coma | Punto |
| Periodo | `2025M01` (texto) | `2025-01` |
| Tipos | Todo texto | Código, categoría, medida y ámbito como texto; mes como texto normalizado; valor como decimal; base como entero |
| Nulos | 0 | 0 |
| Duplicados | 0 | 0 |
| Filas eliminadas | 0 | 0 |
| Valores sustituidos | 0 | 0 |
| Problemas abiertos | Texto sin tipo y cobertura parcial de grupos | Cobertura parcial, serie corta e índice agregado |

## 9. Conclusiones y viabilidad

La muestra sirve para el núcleo del prototipo: comparar, mes a mes y con datos oficiales, la evolución de los seis grupos de gasto elegidos entre enero de 2025 y octubre de 2026. El proyecto es viable con esta fuente porque el acceso es público, la licencia permite reutilizar y transformar, la frecuencia mensual encaja con el producto y la calidad de la muestra es alta (sin nulos, duplicados ni formatos inválidos).

Atribución: elaboración propia con datos extraídos del sitio web del INE, [www.ine.es](https://www.ine.es/). Licencia general de la información estadística del INE: CC BY 4.0, salvo indicación específica.
