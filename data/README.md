# Datos de MiInflación

Este directorio contiene la muestra real del IPC nacional por grupos de consumo que usa el producto, separada en dos capas:

- `data/raw/`: copia original del INE, sin modificar.
- `data/silver/`: salida limpia y tipada, generada a partir del original.

El pipeline y el EDA están en [notebooks/01_eda_ipc.ipynb](../notebooks/01_eda_ipc.ipynb). La ficha de la fuente, el diagnóstico, las decisiones de limpieza y las conclusiones están en [docs/entregas/01_python.md](../docs/entregas/01_python.md).

Elaboración propia con datos extraídos del sitio web del INE: [www.ine.es](https://www.ine.es/). Licencia general de la información estadística del INE: CC BY 4.0, salvo indicación específica. Evidencia: [aviso legal](https://www.ine.es/aviso_legal/).

## Estructura del directorio

| Capa | Ruta | Contenido |
| --- | --- | --- |
| Bronze | [raw/ipc_nacional_2026-11-22.csv](raw/ipc_nacional_2026-11-22.csv) | Exportación del INE, sin modificar. 132 filas y 4 columnas, todo texto |
| Silver | [silver/ipc_nacional_grupos.csv](silver/ipc_nacional_grupos.csv) | Tabla tipada y ordenada. 132 filas y 7 columnas |
| Documentación | [README.md](README.md) | Este documento |

El original no se sobrescribe en ningún paso. La salida silver se puede regenerar con el cuaderno.

## Cómo obtener la muestra

La copia del repositorio ya incluye la extracción consultada el 22/11/2026. La tabla de origen es la [76125, «Índices nacionales: general y de grupos ECOICOP ver.2»](https://www.ine.es/jaxiT3/Tabla.htm?t=76125), IPC base 2025. La página consultada indicaba como última actualización el 13/11/2026.

Para reconstruir esa selección:

1. Abrir la [tabla 76125](https://www.ine.es/jaxiT3/Tabla.htm?t=76125).
2. Seleccionar los grupos 01, 02, 04, 07, 09 y 11.
3. Seleccionar el tipo de dato `Índice` y los meses `2025M01` a `2026M10`, ambos incluidos.
4. Descargar el CSV con separador punto y coma.
5. Guardarlo como `data/raw/ipc_nacional_2026-11-22.csv` sin editar sus celdas a mano.

El CSV completo de la tabla está en [https://www.ine.es/jaxiT3/files/t/csv_bdsc/76125.csv](https://www.ine.es/jaxiT3/files/t/csv_bdsc/76125.csv). El cuaderno puede leerlo desde la web y filtrarlo en memoria a los mismos grupos, la misma medida y los mismos meses.

Formato del original:

- Separador de campos: `;`
- Separador decimal: `,`
- Codificación leída en esta copia: cp1252
- Cabecera: `Grupos ECOICOP ver.2;Tipo de dato;Periodo;Total`

## Variables principales

Columnas del CSV original:

| Columna | Significado | Ejemplo |
| --- | --- | --- |
| `Grupos ECOICOP ver.2` | Código y nombre del grupo | `01 Alimentos y bebidas no alcohólicas` |
| `Tipo de dato` | Medida publicada. En esta copia, siempre el nivel del índice | `Índice` |
| `Periodo` | Mes en formato `AAAAMmm` | `2026M10` |
| `Total` | Nivel del IPC base 2025, con tres decimales y coma | `103,154` |

Columnas de la salida silver:

| Columna | Tipo | Significado | Ejemplo |
| --- | --- | --- | --- |
| `codigo` | Texto | Código ECOICOP de dos dígitos | `01` |
| `categoria` | Texto | Nombre del grupo | `Alimentos y bebidas no alcohólicas` |
| `medida` | Texto | Tipo de dato. En esta muestra, siempre `Índice` | `Índice` |
| `mes` | Texto | Mes normalizado como `AAAA-MM` | `2026-10` |
| `valor` | Decimal | Nivel del índice, con punto decimal | `103.154` |
| `ambito` | Texto | Ámbito geográfico de la serie | `Nacional` |
| `base_ipc` | Entero | Base del índice | `2025` |

`valor` está en puntos de índice. No está en euros. El gasto del hogar no está en este directorio: en el producto lo introduce el usuario y se combina con el índice mediante `gasto * índice_final / índice_inicial`.

Grupos y cobertura de la copia versionada:

| Código | Grupo | Meses |
| --- | --- | --- |
| 01 | Alimentos y bebidas no alcohólicas | 22 |
| 02 | Bebidas alcohólicas y tabaco | 22 |
| 04 | Vivienda, agua, electricidad, gas y otros combustibles | 22 |
| 07 | Transporte | 22 |
| 09 | Actividades recreativas, deporte y cultura | 22 |
| 11 | Restaurantes y servicios de alojamiento | 22 |

El IPC nacional tiene más grupos (03, 05, 06, 08, 10, 12 y 13). No están en la selección actual y quedan fuera del alcance de esta entrega.

## Comprobaciones de la copia actual:

- 132 filas = 6 grupos × 22 meses.
- 0 valores ausentes.
- 0 duplicados por `ambito + codigo + mes + base_ipc`.
- 6 códigos con 22 meses cada uno.
- `medida` siempre vale `Índice`; `ambito` siempre vale `Nacional`; `base_ipc` siempre vale `2025`.

Al abrir el CSV con una hoja de cálculo, importa `codigo` como texto para no perder el cero inicial (`01`). El resto de columnas se puede importar con sus tipos.

## Cómo generar la salida limpia

Desde la raíz del repositorio, con el entorno ya creado:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Después, abrir [notebooks/01_eda_ipc.ipynb](../notebooks/01_eda_ipc.ipynb) con el kernel del entorno y ejecutar todas las celdas en orden.

El cuaderno localiza `data/raw/ipc_nacional_2026-11-22.csv` subiendo desde el directorio de trabajo, así que funciona desde la raíz y desde `notebooks/`. Fuera del proyecto hay que asignar la ruta absoluta en `RUTA_CSV_MANUAL` antes de la celda de lectura del fichero.

Orden relevante de las celdas:

1. La celda de descarga web lee la tabla completa desde el INE y se queda con los seis grupos. Es opcional para el resultado final, porque la celda siguiente vuelve a cargar el CSV local.
2. La celda del CSV local es la que alimenta el diagnóstico y comprueba la cabecera, la codificación y el SHA-256. El original del repositorio no se sobrescribe.
3. Las celdas de tipos, nulos, duplicados y cobertura construyen `muestra`.
4. Las celdas de resumen calculan estadísticos, cambios y tasas mensuales.
5. La última celda escribe `data/silver/ipc_nacional_grupos.csv` con las columnas `codigo`, `categoria`, `medida`, `mes`, `valor`, `ambito` y `base_ipc`.

Si se sustituye el original por una extracción nueva, hay que actualizar la huella `HUELLA_REFERENCIA` del cuaderno para que el control de integridad siga siendo informativo. La estructura y los filtros no cambian.
