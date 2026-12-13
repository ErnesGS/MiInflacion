# Datos de MiInflación

La fuente vigente es la tabla 76125 del INE, «Índices nacionales: general y de grupos ECOICOP ver.2», de periodicidad mensual y base 2025. El cuaderno descarga el CSV oficial por HTTPS. La copia local sirve de respaldo si el INE no está disponible. [Tabla del INE](https://www.ine.es/jaxiT3/Tabla.htm?t=76125) · [CSV oficial](https://www.ine.es/jaxiT3/files/t/csv_bdsc/76125.csv)

Elaboración propia con datos extraídos del sitio web del INE. La licencia general de la información estadística del INE es CC BY 4.0, salvo indicación específica. [Aviso legal del INE](https://www.ine.es/aviso_legal/)

## Archivos de datos

| Capa | Patrón | Copia de ejemplo |
| --- | --- | --- |
| Bronze | `data/raw/ipc_nacional_AAAA-MM-DD.csv` | [Extracción del 10 de diciembre de 2026](raw/ipc_nacional_2026-12-10.csv) |
| Silver | `data/silver/ipc_nacional_grupos_AAAA-MM-DD.csv` | [Salida del 10 de diciembre de 2026](silver/ipc_nacional_grupos_2026-12-10.csv) |

El CSV que sirve el INE usa punto y coma como separador de campos y coma decimal. La copia Bronze versionada se exporta como CSV separado por comas y conserva los encabezados de origen. Tiene cuatro columnas: `Grupos ECOICOP ver.2`, `Tipo de dato`, `Periodo` y `Total`. El período de origen se expresa como `AAAAMmm`.

La fecha de los nombres Bronze y Silver corresponde al día de generación, no al período estadístico que cubren. Por ejemplo, la Silver de ejemplo se generó el 10 de diciembre de 2026 y contiene meses de enero de 2025 a octubre de 2026.

La [ficha de la actividad 1](../docs/entregas/01_python.md) conserva el EDA, la muestra de referencia y los resultados de la entrega académica.

## Qué contiene Silver

El cuaderno selecciona los grupos `01`, `02`, `04`, `07`, `09` y `11`, aplica la ventana configurada de meses, elimina las filas cuyo total está vacío y normaliza los códigos, los meses y los valores numéricos. Las cuatro medidas que conserva para esos grupos son `Índice`, `Variación mensual`, `Variación anual` y `Variación en lo que va de año`.

El CSV Silver tiene siete columnas:

| Columna | Tipo y significado |
| --- | --- |
| `codigo` | Texto. Código del grupo ECOICOP, con su cero inicial cuando corresponda. |
| `categoria` | Texto. Nombre del grupo de consumo. |
| `medida` | Texto. Índice o tasa de variación publicada por el INE. |
| `mes` | Texto con formato `AAAA-MM`. |
| `valor` | Decimal. Puntos de índice o porcentaje, según la medida. |
| `ambito` | Texto. Ámbito geográfico de la serie. |
| `base_ipc` | Entero. Base del IPC registrada para la extracción. |

La clave de Silver es (`ambito`, `codigo`, `mes`, `base_ipc`, `medida`). En la muestra versionada, `ambito` es `Nacional` y `base_ipc` es `2025`. Si se abre el CSV en una hoja de cálculo, importar `codigo` como texto para conservar el cero inicial.

La muestra tiene 528 registros: 6 grupos × 22 meses × 4 medidas, de enero de 2025 a octubre de 2026. En esa copia se comprobó que no hay valores vacíos en `valor` ni claves repetidas.

| Código | Grupo | Meses en la copia |
| --- | --- | --- |
| 01 | Alimentos y bebidas no alcohólicas | 22 |
| 02 | Bebidas alcohólicas y tabaco | 22 |
| 04 | Vivienda, agua, electricidad, gas y otros combustibles | 22 |
| 07 | Transporte | 22 |
| 09 | Actividades recreativas, deporte y cultura | 22 |
| 11 | Restaurantes y servicios de alojamiento | 22 |

## Cómo generar y verificar Silver

1. Desde la raíz del repositorio, instala las dependencias con `python -m pip install -r requirements.txt`. Selecciona ese entorno como kernel de [`notebooks/01_eda_ipc.ipynb`](../notebooks/01_eda_ipc.ipynb) e inicia el kernel con `notebooks/` como directorio de trabajo, para que las rutas de salida apunten a `data/`. La descarga usa `curl` sobre HTTPS.
2. En una sesión nueva, en la primera celda de código usa `ORIGEN_DATOS = "INE"` y `GUARDAR_DATOS_SILVER = True`. Si solo quieres regenerar Silver, mantén `GUARDAR_DATOS_RAW = False` y omite la celda de exportación Bronze (`92cee8ef`). Esa celda no forma parte de la secuencia de CI; si la ejecutas, escribe `data/raw/ipc_nacional_AAAA-MM-DD.csv` con la fecha de generación y puede sobrescribir un archivo de esa misma fecha.
3. Trabaja en una copia de prueba del repositorio. Antes de generar Silver, aparta a una carpeta fuera de `data/silver` los CSV `data/silver/ipc_nacional_grupos_????-??-??.csv` anteriores. Comprueba que no queda ninguna salida fechada previa:

   ```powershell
   (Get-ChildItem data/silver/ipc_nacional_grupos_????-??-??.csv).Count  # debe ser 0
   ```

   La CI hace lo mismo en su checkout y retira las copias fechadas antes de ejecutar el cuaderno.
4. Ejecuta las celdas que usa la CI, en orden. Preparación, descarga y filtros: `11ccc671`, `aaf9dd01`, `413fc619`, `84d10951`, `723bd18e` y `56260dca`. La descarga trae la tabla completa y `723bd18e` se queda con los seis grupos. Después, transformación y exportación: `63527f12`, `6c8b4152`, `a3a62113` y `bc138bbb`. [Workflow de referencia](https://github.com/ErnesGS/MiInflacion/blob/d1e9c84855c4fd203d529533e72a399cafe1040d/.github/workflows/ci.yml)
5. Comprueba que solo queda un candidato y ejecuta Pytest desde la raíz:

   ```powershell
   (Get-ChildItem data/silver/ipc_nacional_grupos_????-??-??.csv).Count  # debe ser 1
   python -m pytest -q tests/test_ipc_silver.py
   ```

   Pytest selecciona el CSV por el nombre del archivo, no por su fecha de modificación: si hay varias salidas, puede validar una distinta de la recién generada. La prueba comprueba el esquema, la presencia de registros, que estén presentes las cuatro medidas y la unicidad de la clave. En la evidencia, registra la ruta del CSV, su origen (`INE` o `MANUAL` y archivo de respaldo) y el resultado de Pytest. [Prueba del Silver](../tests/test_ipc_silver.py)

La celda de lectura manual (`ipc-02`) vuelve a cargar `bronze` y sustituye en memoria los datos descargados si se intercala en la secuencia de la vía INE. No la ejecutes en esa vía.

### Respaldo manual

Si falla la descarga del INE, usa la copia de `data/raw/`. En una sesión nueva, configura `ORIGEN_DATOS = "MANUAL"`, mantén `GUARDAR_DATOS_SILVER = True`, comprueba que `RUTA_RELATIVA`, en la celda `11ccc671`, apunta al Bronze de respaldo (`data/raw/ipc_nacional_2026-12-10.csv` en esta copia) y ejecuta primero las celdas de configuración e importación: `11ccc671`, `aaf9dd01` y `413fc619`. Después ejecuta la celda de lectura manual `ipc-02` en lugar de la descarga `84d10951`. Continúa con los filtros (`723bd18e` y `56260dca`) y con la transformación y exportación (`63527f12`, `6c8b4152`, `a3a62113` y `bc138bbb`). Registra el nombre del archivo de respaldo como origen del resultado.

La celda manual espera el Bronze separado por comas; no apuntes `RUTA_RELATIVA` al CSV oficial del INE con punto y coma.
