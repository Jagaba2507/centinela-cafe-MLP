# Bitácora de IA · Proyecto Centinela del Café · Fase 3

Registro de cada interacción relevante con asistentes de IA: qué se pidió, qué recomendación se recibió y qué se decidió (Aceptada, Modificada, Rechazada o Pendiente), con su justificación, su fecha y la sección afectada.

A los asistentes de IA no se les entregan registros con datos personales: solo el esquema o filas sintéticas.

| N.º | Fecha (AAAA-MM-DD) | Herramienta | Qué se pidió | Recomendación recibida | Decisión | Justificación y cómo se verificó | Sección afectada | Integrante |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-11-30 | Claude Code (app de Claude) | Revisar la ficha de la Fase 3, el andamiaje del curso y el repositorio, y proponer un plan. | Plan por pasos de la ficha (`fase3/README.md`): ResNet-18 con AMP en Colab, CutMix, cuantización INT8 para LiteRT, `.pth` + `.keras` (pesos copiados de PyTorch) + `.onnx`, y la GRU servida por API REST. Detectó que el PR #10 quedó fuera de `main` y que el PC del equipo tiene GPU AMD sin CUDA, por lo que el entrenamiento va en Colab. | Aceptada | El equipo confirmó el 2026-11-30 las decisiones D22 a D28 (`fase3/README.md`, §3), entre ellas que la fase sigue en equipo. | `fase3/README.md` | Adrian Felipe Grateron Ramirez |
| 2 | 2026-11-30 | Claude Code (app de Claude) | Preparar los datos para Colab sin subir los 2,2 GB de RoCoLe. | `scripts/preparar_datos_fase3.py`: el mismo recorte de la Fase 2 en carpetas `train/val/test` por clase, con manifiesto y SHA-256 de cada recorte; zip de 28,6 MB. | Aceptada | Conteos iguales a la partición de las fases 1 y 2 (1.008 / 199 / 186). La CNN final de la Fase 2 sobre los recortes de prueba del zip reproduce su resultado: 88 detectadas, 1 escapada, 17 falsas alarmas, costo 22. | `scripts/`, datos de Colab | Adrian Felipe Grateron Ramirez |
| 3 | 2026-11-30 | Claude Code (app de Claude) | Implementar la Fase 3 en módulos reutilizables y un cuaderno que corra igual en Colab y en un PC sin GPU. | `src/fase3/` (datos, aumentos, modelos, entrenar, evaluar, exportar) y `03_centinela_fase3_pipeline_despliegue.ipynb`, con un modo de prueba rápida cuando no hay GPU. | Aceptada | Prueba rápida en CPU sin errores: la ResNet-18 en Keras da lo mismo que la de PyTorch (máxima diferencia 7,2e-07); el `.onnx` es un solo archivo de 42,7 MB y difiere 5,5e-07; `.pth`, `.keras`, `.onnx` y `.tflite` FP32 pasan `np.allclose` (atol 1e-4) y el INT8 da la misma clase (diferencia 0,047, 10,8 MB frente a 42,6 MB). Las cifras de entrenamiento, VRAM y latencia **no** salen de esta prueba: se toman de la corrida en Colab. | `src/fase3/`, cuaderno 03 | Adrian Felipe Grateron Ramirez |
| 4 | 2026-11-30 | Claude Code (app de Claude) | Entorno local para TensorFlow, ONNX y FastAPI. | Entorno virtual con Python 3.12 (`Entregables/venv_centinela_f3`), porque para Python 3.14 solo había una versión preliminar de TensorFlow. | Aceptada | Versiones usadas: TensorFlow 2.21, PyTorch 2.15 (CPU), onnx 1.23, ONNX Runtime 1.32, FastAPI 0.165. `requirements.txt` incluye los paquetes nuevos. En Colab se usan las versiones del entorno de Colab. | `requirements.txt` | Adrian Felipe Grateron Ramirez |
| 5 | 2026-11-30 | Claude Code (app de Claude) | Servir la rama temporal sin llevar la GRU a la tablet. | `scripts/preparar_api_fase3.py` exporta la GRU de la Fase 2 a ONNX con su normalización, y `api/app.py` la sirve con FastAPI (`/salud`, `/pronostico`), con niveles por los percentiles 75 y 90 de la humedad del sitio. | Aceptada, con una diferencia declarada | La serie de NASA POWER descargada hoy **no** tiene el mismo SHA-256 que la de la Fase 2 (d84ca1d5… frente a 8a9ffa7…): NASA POWER revisa valores recientes. La GRU reproduce sus errores de la Fase 2 (validación RMSE 2,205 y MAE 1,711 frente a 2,204 y 1,71), y ONNX difiere de PyTorch en 1,2e-07. Probado: 14 días reales (2019-03-26 a 2019-04-08) → 86,02 % «alta» para el 2019-04-09; con 13 días responde 422. | `api/`, `scripts/` | Adrian Felipe Grateron Ramirez |
| 6 | 2026-11-30 | Claude Code (app de Claude) | Informe técnico de máximo 4 páginas a partir de los resultados. | `informe/generar_informe_fase3.py` lee `resultados/fase3/resultados_fase3.json`; si solo existe el de la prueba rápida, pone la marca de agua «PRUEBA RÁPIDA — NO ENTREGAR». | Aceptada | Con el JSON de la prueba sale en 2 páginas con las tablas 1 a 5 y la marca de agua. Las cifras salen del JSON del cuaderno, no se escriben a mano. Falta generarlo con la corrida de Colab y revisar la redacción en equipo. | `informe/` | Adrian Felipe Grateron Ramirez |
| 7 | 2026-11-30 | Claude Code (app de Claude) | Referencias de la Fase 3 en Zotero y decisiones en el vault. | Cinco referencias nuevas en la colección «centinela» con clave fija (murray2021tfdata, zhang2018mixup, yun2019cutmix, micikevicius2018mixed, jacob2018quantization); D22 a D28 en el registro de decisiones y el mapa del cuaderno 03 en el vault. | Aceptada | Better BibTeX exportó `referencias/centinela.bib` con 21 entradas y las claves fijadas; falta que el equipo revise en Zotero los DOI y las páginas de las cinco nuevas; `scripts/generar_vault.py` mapea 10 secciones del cuaderno 03. | `referencias/`, `notas/` | Adrian Felipe Grateron Ramirez |
| 8 | 2026-11-30 | Claude Code (app de Claude) | Medir si el pipeline optimizado y la precisión mixta ahorran tiempo. | Primera versión: segundos por época tomados de la primera época, sin calentamiento. | Rechazada y corregida | Ver la auditoría: el método medía el arranque, no el pipeline. | Cuaderno 03, §2 y §4.1 | Adrian Felipe Grateron Ramirez |
| 9 | 2026-11-30 | Claude Code (app de Claude) en Colab desde Chrome | Ejecutar el cuaderno 03 completo en Colab con GPU. | Copiar a `MyDrive/centinela/` los dos ZIP (se habían subido al disco temporal de la sesión), ejecutar todo y guardar los resultados y los modelos exportados en Drive. | Aceptada | Tesla T4 (14,6 GB), torch 2.14.1+cu130, `prueba_rapida = false`, 8 min 34 s sin errores. Las 3 celdas auxiliares (copiar, comprimir, descargar) se quitaron del cuaderno antes del commit; el código de las 28 celdas es idéntico al del repositorio. Resultados en `resultados/fase3/resultados_fase3.json`. | Cuaderno 03, `resultados/fase3/` | Adrian Felipe Grateron Ramirez |
| 10 | 2026-11-30 | Claude Code (app de Claude) | Redactar el informe con las cifras reales. | Primera versión del texto automático de la sección 5: «la latencia se divide por 0,90». | Rechazada y corregida | Ver la auditoría, fallo 4. El texto ahora depende de los datos: si el INT8 no acelera, lo dice. También se quitó una explicación causal sin respaldo sobre CutMix. | `informe/generar_informe_fase3.py` | Adrian Felipe Grateron Ramirez |
| 11 | 2026-11-30 | Claude Code (app de Claude) | Elegir el modelo de la tablet (D23) con los resultados. | ResNet-18 con CutMix e INT8. | Aceptada (pendiente de visto bueno del equipo) | Costo en validación 39 frente a 48 de la EfficientNet-B0 de la Fase 2, decidido sin mirar la prueba. A cambio, 2,3 veces más lenta en CPU (81 frente a 35 ms). En prueba, LiteRT INT8: costo 20 (2 escapadas, 10 falsas alarmas) frente a 22 de la Fase 2 (1 y 17). | Informe, §4 y §5 | Adrian Felipe Grateron Ramirez |
| 12 | 2026-11-30 | Claude Code (app de Claude) | Presentación de la sustentación con el guion de cada integrante. | `Sustentacion_Fase3_con_guion.pptx`: 15 diapositivas con el estilo de la Fase 2 y notas del orador (qué decir, cifras, posibles preguntas y a quién pasa); 5 diapositivas por integrante. | Pendiente | El equipo revisa el reparto y el guion. Todas las cifras salen de `resultados_fase3.json`. | Sustentación | Adrian Felipe Grateron Ramirez |
| 13 | 2026-11-30 | Claude Code (app de Claude) | El texto del informe sonaba «muy IA»; reescribirlo con lenguaje más natural. | Primera persona del equipo, frases completas y explicaciones de por qué, sin las etiquetas «En pocas palabras:», «Compromiso:» ni «Decisión:». | Modificada | Lo pidió Adrian. Las cifras siguen saliendo del JSON; se corrigió además una errata («rayas» por «royas»). Sigue en 3 páginas. | `informe/` | Adrian Felipe Grateron Ramirez |

## Auditoría de las recomendaciones de la IA

### Fallo 1 · La medición de tiempos favorecía o castigaba al pipeline equivocado (entrada 8)

**Qué propuso la IA.** Para comparar el `DataLoader` base con el optimizado, y FP32 con precisión mixta, tomó los segundos de **la primera época** de cada configuración, sin calentar antes.

**Por qué estaba mal.** La primera época incluye cosas que no son el pipeline: arrancar los procesos de carga (en Windows y en Colab cada *worker* se crea desde cero) y la carga en frío de la primera corrida. Lo que se quería medir era el régimen estable, el que vive el entrenamiento de 30 épocas.

**Cómo se detectó.** En la prueba rápida en CPU, la tabla de precisión mixta mostraba **float32 en ambas filas** (sin GPU no hay FP16) y aun así una era tres veces más rápida. Dos configuraciones idénticas no pueden diferir tanto: la diferencia la ponía el orden de ejecución.

| Medición (CPU, prueba rápida) | Antes | Después |
| --- | --- | --- |
| `DataLoader` base / optimizado (s por época) | 2,46 / 7,12 | 2,38 / 2,35 |
| «FP32» / «precisión mixta», ambas en float32 (s por época) | 7,05 / 2,32 | 2,29 / 2,28 |

**Corrección.** El solapamiento usa la segunda de dos épocas; la comparación FP32 frente a precisión mixta hace una época de calentamiento y reporta la mediana sin la primera época. Con la corrección, las configuraciones equivalentes quedan iguales (diferencias menores al 2 %). Sin ella, el informe habría dicho que el pipeline optimizado era casi 3 veces más lento y que la precisión mixta aceleraba 3 veces en CPU: dos conclusiones falsas.

### Fallo 2 · El `Dataset` no funcionaba con procesos de carga (entrada 3)

La IA definió la clase `Dataset` dentro de una función. Con `num_workers > 0`, Windows (y cualquier arranque *spawn*) necesita serializar el `Dataset` con *pickle*, y una clase local no se puede serializar: el `DataLoader` optimizado fallaba al empezar. Se detectó al ejecutar el cuaderno y se corrigió moviendo la clase al nivel del módulo (`Hojas` en `src/fase3/datos.py`).

### Fallo 3 · La carga de la EfficientNet podía ignorar pesos en silencio

Para comparar con la Fase 2, la IA cargó los pesos con `strict=False`. Así, si faltaba un peso, el modelo se evaluaría con valores aleatorios sin avisar. Se agregó una comprobación: solo pueden faltar los dos *buffers* de normalización (`media`, `desv`) y no puede sobrar ninguna clave. La comprobación pasa.

### Fallo 4 · El informe decía que el INT8 aceleraba cuando era más lento (entrada 10)

La IA escribió el texto de la sección 5 suponiendo que el INT8 siempre es más rápido: «el tamaño se divide por 3,9 y la latencia por 0,90». En la corrida real de Colab, el INT8 tardó 60,2 ms frente a 54,1 ms del FP32: un 11 % **más lento**. Dividir «por 0,90» lo ocultaba en una frase que parecía una mejora. Se detectó al leer el PDF contra la Tabla 5. Ahora el texto compara las dos latencias y, si el INT8 no acelera, lo dice y aclara que la latencia que importa es la de la tablet (ARM), que no se midió.

**Lección para el equipo.** Toda cifra de tiempo o de memoria que venga de la IA se revisa con un caso de control: dos configuraciones que deberían dar lo mismo tienen que dar lo mismo.

## Firmas

| Integrante | Firma | Fecha |
| --- | --- | --- |
| Jaime Andres Garcia Barros | Andres Garcia B. | 2026/12/01 |
| Adrian Felipe Grateron Ramirez |Adrian Felipe Grateron|2026/11/30|
| Jhonatan Smith Doncel Murillo |Jhonatan Smith Doncel|2026/11/30|
