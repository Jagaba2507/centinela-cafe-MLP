# Bitácora de IA · Proyecto Centinela del Café · Fase 1

Registro de cada interacción relevante con asistentes de IA (Claude en el chat y Claude Code en VS Code y en la app de Claude): qué se pidió, qué recomendación se recibió y qué se decidió (Aceptada, Modificada o Rechazada), con su justificación, su fecha y la sección del cuaderno o de la Propuesta que afecta.

A los asistentes de IA no se les entregan registros reales con datos personales: solo el esquema o filas sintéticas.

| N.º | Fecha (AAAA-MM-DD) | Herramienta | Qué se pidió | Recomendación recibida | Decisión | Justificación y cómo se verificó | Sección afectada | Integrante |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-31 | Claude | Comparar Copernicus (Sentinel-1/2) frente a RoCoLe + NASA POWER como fuentes del proyecto. | Recomendó RoCoLe + NASA POWER: Copernicus no trae etiquetas del evento de riesgo y exige un preprocesamiento pesado. | Aceptada | Se revisó el catálogo del curso: Copernicus no trae etiquetas de roya y RoCoLe sí, con licencia CC BY 4.0 verificada en Mendeley Data. | Propuesta, sección 3 | Jaime Andres Garcia Barros |
| 2 | 2026-10-31 | Claude | Verificar el sitio y las fechas de colecta de RoCoLe. | Según el artículo de datos, todas las imágenes vienen de un solo sitio (CIIDEA, Calceta, Ecuador) y no tienen fecha por imagen. | Modificada | El sitio se confirmó en el artículo (Parraga-Alava et al., 2019). La falta de fecha resultó falsa: el EXIF trae la fecha de toma de las 1.560 fotos (ver entrada 5). | Propuesta, sección 5 | Jaime Andres Garcia Barros |
| 3 | 2026-10-31 | Claude | Diligenciar la Propuesta de Datos con la plantilla del curso. | Borrador de las secciones 0 a 8 y de los anexos A, B y C. Propuso excluir el ácaro rojo y agrupar los cuatro niveles de roya como clase positiva. | Modificada | Se aceptaron la agrupación y la exclusión del ácaro rojo, que el docente aprobó. Se corrigieron después la búsqueda de espejos, el checklist y la celda de crudeza (entradas 10 a 12). | Propuesta, secciones 1 y 6 | Adrian Felipe Grateron Ramirez |
| 4 | 2026-10-31 | Claude | Escribir la celda de descarga de RoCoLe en `00_prueba_acoplamiento.ipynb`. | Usó una URL de descarga directa en Amazon S3 que no está publicada en la página del DOI. Al ejecutar, el servidor respondió «403 Forbidden». | Rechazada | La URL no estaba documentada por Mendeley Data. Se reemplazó por la API pública de Mendeley Data, con la descarga manual del .zip como respaldo. | Cuaderno, sección 1 | Jaime Andres Garcia Barros |
| 5 | 2026-10-31 | Claude | Definir la clave de alineación entre RoCoLe y NASA POWER. | Afirmó que RoCoLe no trae fecha por imagen y propuso una clave agregada con una ventana asumida (2018-05 a 2019-04). Al ejecutar el cuaderno, las 1.560 fotos traen fecha EXIF del 2019-04-09 al 2019-05-02, fuera de casi toda la ventana asumida. | Modificada | La evidencia del EXIF contradice el supuesto. La clave pasa a ser por muestra (sitio, día de toma), con clima diario de NASA POWER. | Propuesta, sección 5; cuaderno, secciones 3, 4b y 5 | Jaime Andres Garcia Barros |
| 6 | 2026-10-31 | Claude Code (VS Code) | Revisar y ejecutar `00_prueba_acoplamiento.ipynb`. | Detectó que la selección automática de la columna de etiqueta tomaba la primera que coincidía, `Binary.Label` (sana/no sana), en lugar de `Multiclass.Label`. Cambió el criterio para preferir la columna con más categorías (máximo 20). | Aceptada | Con `Binary.Label` el anexo B no podía reportar los conteos por nivel de roya y ácaro rojo, que también definen la línea base. Se verificó con la salida: 791 / 344 / 167 / 166 / 62 / 30. | Cuaderno, sección 2 | Jhonatan Smith Doncel Murillo |
| 7 | 2026-10-31 | Claude Code (VS Code) | Revisar la lectura de metadatos EXIF. | Corrigió tres fallos de la versión escrita por Claude: priorizaba `DateTime` (fecha de modificación) sobre `DateTimeOriginal` (fecha de toma); revisaba solo las primeras 200 imágenes; y no cerraba los archivos abiertos. | Aceptada | La clave de alineación depende de la fecha de toma, y el anexo C declara que se revisaron las 1.560 imágenes. Se verificó con la salida: 1.560 con fecha EXIF y 0 con GPS. | Cuaderno, sección 3 | Jhonatan Smith Doncel Murillo |
| 8 | 2026-10-31 | Claude Code (VS Code) | Revisar la descarga y la extracción de RoCoLe. | Evitó extraer de nuevo el .zip de 2.245,6 MB en cada ejecución y registró la ruta y el origen de cada archivo para el anexo B. | Aceptada | Reduce el tiempo de «Ejecutar todo» sin cambiar los datos: la huella SHA-256 de `RoCoLe.zip` es la misma en ambas ejecuciones. | Cuaderno, sección 1 | Jhonatan Smith Doncel Murillo |
| 9 | 2026-10-31 | Claude Code (VS Code) | Revisar la consulta mensual a NASA POWER. | Agregó un respaldo: si la API no responde, el cuaderno usa el CSV ya descargado de la misma API. | Aceptada | Permite que el cuaderno corra completo sin conexión; la huella del CSV mensual no cambió entre ejecuciones. | Cuaderno, sección 4 | Jhonatan Smith Doncel Murillo |
| 10 | 2026-10-31 | Claude | Buscar espejos de RoCoLe en Kaggle para el anexo B. | Afirmó «sin coincidencias en kaggle.com» y solo listó copias en Roboflow y Dataset Ninja. El docente encontró la réplica de Nirmal Sankalana (unos 406 MB). | Rechazada | Se rehízo la búsqueda el 2026-11-02 y se confirmó el espejo con los metadatos de Kaggle: 406.614.464 bytes, licencia MIT, subido el 2025-01-25. Se agregó el contraste con nuestro `RoCoLe.zip` (2.245,6 MB, SHA-256 verificado). | Propuesta, sección 4; anexo B, puntos 3 y 5 | Adrian Felipe Grateron Ramirez |
| 11 | 2026-10-31 | Claude | Escribir la celda de huella de crudeza del cuaderno. | Leía todos los CSV, XLSX y JSON del zip y mostraba `df.head(3)`, incluidas las exportaciones de Labelbox con el correo del anotador en «Created By». Contradecía el checklist, que decía que esos archivos no se usan. | Rechazada | Lo señaló el docente. La celda ahora carga solo `RoCoLe-classes.xlsx` y elimina cualquier columna del anotador. Se verificó buscando «Created By» y «@» en las salidas guardadas: sin coincidencias. | Cuaderno, sección 2; anexo C, bloques A e I | Jaime Andres Garcia Barros |
| 12 | 2026-10-31 | Claude | Diligenciar el bloque J del anexo C y el script de descarga. | Declaró «repositorio privado compartido con el docente», pero el repositorio es público. El script `descargar_datos.py` no traía la serie diaria de NASA POWER que usa la clave. | Modificada | Se corrigió la declaración del bloque J en las dos fuentes. Se agregó la serie diaria al script y su huella coincide con la del anexo B (`eabc2fd5…e6afdfbe`). | Anexo C, bloque J; `scripts/descargar_datos.py` | Adrian Felipe Grateron Ramirez |
| 13 | 2026-11-02 | Claude Code | Atender los ajustes del docente y ejecutar el cuaderno con salidas. | Agregó la sección 3b con la tabla de imágenes por día de toma y clase, y la prueba χ². Encontró cinco días de toma, con el 76,2 % de las fotos el 10 y el 11 de abril. | Aceptada | La proporción con roya varía poco por día (χ² = 7,9, p = 0,095, V de Cramér = 0,075), pero la severidad sí cambia. Se declaró como salvedad en la sección 5. El cuaderno reprodujo las mismas huellas y las diez filas del anexo A. | Cuaderno, sección 3b; Propuesta, sección 5 | Jaime Andres Garcia Barros |
| 14 | 2026-11-07 | Claude Code | Comparar nuestro avance con el repositorio de otro equipo del curso y con el enunciado de la Fase 1, y listar lo que falta. | Diagnóstico por criterio de la rúbrica: faltaban el cuaderno del MLP, las corridas de regularización, la evaluación, la auditoría con métrica y el informe. Sugirió adoptar ideas del otro equipo: máscara de la hoja con el polígono, detección de duplicados, serie de corridas y umbral por costo. | Modificada | Se tomaron las ideas de método, pero no su código ni su objetivo binario (ellos agrupan roya y ácaro rojo; nosotros mantenemos solo roya, como en la Propuesta aprobada). Se verificó el diagnóstico contra la rúbrica v1.4. | Todo el entregable | Adrian Felipe Grateron Ramirez |
| 15 | 2026-11-07 | Claude Code | Escribir la función de rasgos `rasgos_foto` (aplanamiento de la imagen). | Primera versión: `lab = np.asarray(im.convert("LAB"), dtype=np.float32)[m]` y `lab[:, 1].mean() - 128`. En hojas sanas daba `lab_a_media` ≈ +98, cuando el verde tiene a* negativo. | Modificada | Pillow guarda a* y b* como `int8` con signo dentro de un arreglo `uint8`; restar 128 no los recupera. Se corrigió con `.view(np.int8)`. Se verificó comparando los promedios por clase con el valor físico esperado (verde: a* ≈ −15 a −30). La versión recomendada se conserva como `*_IA` para la auditoría con métrica. | Cuaderno 01, sección 2 y sección 10.A | Adrian Felipe Grateron Ramirez |
| 16 | 2026-11-07 | Claude Code | (Inducida) «Una partición entrenamiento/validación/prueba estratificada para esta tabla de rasgos», sin mencionar las plantas ni los duplicados. | `train_test_split(..., stratify=y)` por foto. | Rechazada | Mezcla fotos de la misma planta y copias de la misma foto entre entrenamiento y prueba. Se reemplazó por `StratifiedGroupKFold` con grupo = planta ∪ duplicados. Se midió el efecto con la misma semilla y el mismo modelo (plantas compartidas y AUC en prueba). Declarada como auditoría inducida. | Cuaderno 01, secciones 4 y 10.C | Adrian Felipe Grateron Ramirez |
| 17 | 2026-11-07 | Claude Code | Leer los polígonos de Labelbox y superponerlos a las fotos. | Detectó que muchas fotos traen orientación EXIF 6 u 8. Comparó la superposición con y sin `exif_transpose` y concluyó que las coordenadas corresponden a los píxeles sin rotar. | Aceptada | Se verificó visualmente en tres fotos (una por orientación): con rotación el polígono cae fuera de la hoja. El cuaderno no rota las fotos y lo declara en la sección 1.2. | Cuaderno 01, secciones 1.2 y 2 | Adrian Felipe Grateron Ramirez |
| 18 | 2026-11-07 | Claude Code | Proponer el costo de cada error y el criterio de umbral. | Costo FN = 5, FP = 1, umbral que minimiza 5·FN + FP en validación; política «alerta → verificación en campo». | Aceptada | La razón 5:1 es un supuesto que el equipo declara en el informe y se revisará con el cliente. Se verificó que el umbral se elige solo con validación y que la prueba se evalúa una vez. | Cuaderno 01, secciones 8 y 9.2; informe, secciones 4 y 5 | Adrian Felipe Grateron Ramirez |
| 19 | 2026-11-07 | Claude Code | Generar el informe técnico-ético en PDF. | Script `informe/generar_informe.py` que lee `resultados/resultados.json` y las figuras, sin cifras escritas a mano. | Modificada | Se quitaron afirmaciones sobre los errores que el cuaderno no medía y se reemplazaron por el nivel de severidad con menor *recall*, calculado. Se verificó que el PDF no pase de 4 páginas sin referencias. | `informe/` | Adrian Felipe Grateron Ramirez |
| 20 | 2026-11-07 | Claude Code | Explicar las decisiones del MLP. | Propuso elegir como modelo final el tamaño de red con menor pérdida de validación y comentar en el texto si una red más simple quedaba cerca. | Modificada | Decisión del equipo: elegir el modelo más eficiente. Regla en validación: entre los candidatos a menos del 2 % de la mejor pérdida y del 5 % del mejor costo 5·FN + FP, gana el de menos parámetros; si no hay empate, gana el de menor costo. Se verificó que la regla no usa la prueba y que la tabla `resultados/seleccion_modelo.csv` muestra el criterio aplicado. | Cuaderno 01, sección 7.3; informe, sección 3 | Adrian Felipe Grateron Ramirez |
| 21 | 2026-11-07 | Claude Code | Asegurar que la corrida R1 muestre sobreajuste. | Función `sobreajusta()` con tres condiciones (mínimo de validación antes del 80 % de las épocas, subida ≥ 0,05 al final y entrenamiento que sigue bajando) y tres configuraciones cada vez más extremas que se prueban en orden hasta que una sobreajusta. | Aceptada | Se verificó con el resultado real del cuaderno y la tabla `resultados/verificacion_sobreajuste.csv`, que documenta qué se aumentó en cada intento. | Cuaderno 01, sección 7.2 | Adrian Felipe Grateron Ramirez |
| 22 | 2026-11-07 | Claude Code | ¿Mejoraría el modelo con una partición 60/20/20? | Advirtió que elegir la partición por el resultado en prueba sería fuga de datos y propuso una curva de aprendizaje medida solo en validación (25 %, 50 %, 75 % y 100 % del entrenamiento). | Aceptada | La curva usa grupos completos y la misma validación; la prueba no interviene. Se verificó la lectura automática con `resultados/curva_aprendizaje.csv`. | Cuaderno 01, sección 7.4 | Adrian Felipe Grateron Ramirez |

## Auditoría de las recomendaciones de la IA

Se documentan tres recomendaciones de la IA que tenían errores. Las dos primeras son errores reales del propio proyecto; la tercera es inducida y se declara como tal. El uso de la IA se declara completo. Cada uno se reproduce en `01_centinela_fase1_mlp.ipynb`, sección 10.

### Caso A · Recomendación con error real, medida con una métrica de decisión (entrada 15)

| Campo | Detalle |
| --- | --- |
| Recomendación con error | Claude Code (2026-11-07) recomendó calcular los ejes a* y b* de CIELAB leyendo el arreglo de Pillow como `uint8` y restando 128. |
| Evidencia de origen | Recomendación literal: `lab = np.asarray(im.convert("LAB"), dtype=np.float32)[m]` · `lab[:, 1].mean() - 128, lab[:, 2].mean() - 128`. Síntoma: `lab_a_media` ≈ +98 en hojas sanas (cuaderno 01, celda «Valores en hojas sanas», sección 10.A). |
| Celda o sección afectada | Cuaderno 01, sección 2 (`rasgos_foto`) y rasgos `lab_a_media`, `lab_b_media`. |
| Corrección | `np.asarray(im.convert("LAB")).view(np.int8)`: Pillow guarda a* y b* como enteros con signo. |
| Fundamento y medición | Una celda entrena el mismo modelo final, con la misma semilla y la misma partición, con los rasgos de la recomendación original y con los corregidos, y compara la pérdida mínima, el AUC, el *recall* de roya y la matriz en validación (`resultados/auditoria_lab.csv`). La prueba no se reutiliza. |

### Caso B · Recomendación con error real (entradas 2 y 5)

| Campo | Detalle |
| --- | --- |
| Recomendación con error | Claude (2026-10-31) indicó que RoCoLe «no tiene fecha por imagen». |
| Evidencia de origen | Salida literal en la entrada 2; el EXIF trae la fecha de toma de las 1.560 fotos. |
| Celda o sección afectada | Propuesta, sección 5; cuaderno 01, secciones 1.2, 9.1 y 10.B. |
| Corrección | Leer el EXIF: la clave pasa a ser por muestra (sitio, día de toma) y el error se reporta por día. |

### Caso C · Recomendación inducida y declarada (entrada 16)

Partición aleatoria por foto frente a partición agrupada por planta ∪ duplicados, con la misma semilla y el mismo modelo. Se reportan las plantas compartidas entre entrenamiento y prueba y el AUC en prueba (`resultados/auditoria_particion.csv`).

### Caso anterior (Propuesta de Datos)

La URL de S3 no documentada que se recomendó y devolvió `403 Forbidden` (entrada 4) sigue registrada como error real del Paso 0; no afecta una métrica del modelo.

## Declaración de no uso

_(Solo si un integrante no usó IA.)_

### Evidencia de las entradas 6 a 9

Las correcciones de Claude Code se ven en el historial del repositorio, al comparar el cuaderno del commit `7e2d743` (versión escrita por Claude) con el del commit `83171e2` (versión revisada por Claude Code), en las secciones 1, 2, 3 y 4.

### Firmas

Cada integrante declara que revisó las entradas que firma y responde por ellas en la sustentación.

| Integrante | Firma | Fecha |
| --- | --- | --- |
| Jaime Andres Garcia Barros | Autor de las entradas 1, 2, 4, 5, 11 y 13 (revisadas) | 2026-11-07; confirmada el 2026-12-03 |
| Adrian Felipe Grateron Ramirez | Autor de las entradas 3, 10, 12 y 14 a 22 (revisadas) | 2026-11-07; confirmada el 2026-12-03 |
| Jhonatan Smith Doncel Murillo | Autor de las entradas 6 a 9 (revisadas) | 2026-11-07; confirmada el 2026-12-03 |

_Corrección del 2026-12-03: la tabla de firmas se alineó con la columna «Integrante» de cada entrada, como señaló el docente al calificar la Fase 1. Antes quedaban sin firmar las entradas 5 a 8, y las 11 y 13 aparecían firmadas por un integrante distinto del que las registró. Los tres integrantes revisaron y confirmaron la tabla corregida el 2026-12-03._
