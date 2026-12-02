# Centinela del Café · Fase 1 · Línea base con un MLP

Sistema de alerta temprana de **roya** (*Hemileia vastatrix*) en hojas de café robusta para los técnicos de extensión que acompañan a pequeños productores. Proyecto del curso Deep Learning (EA-N-F-004), Maestría en Ciencia de Datos, Universidad Santo Tomás.

**Integrantes:** Jaime Andres Garcia Barros · Adrian Felipe Grateron Ramirez · Jhonatan Smith Doncel Murillo

| Fase | Contenido | Estado |
| --- | --- | --- |
| Paso 0 · Propuesta de Datos | [`propuesta-de-datos-fase1.md`](propuesta-de-datos-fase1.md) y `00_prueba_acoplamiento.ipynb` (anexos A y B) | Aprobada por el docente |
| **Fase 1** · MLP sobre rasgos tabulares de la imagen | [`01_centinela_fase1_mlp.ipynb`](01_centinela_fase1_mlp.ipynb) · [`informe/Informe_Fase1.pdf`](informe/Informe_Fase1.pdf) · [`bitacora_ia/bitacora-ia-fase1.md`](bitacora_ia/bitacora-ia-fase1.md) · [`presentacion_fase1.html`](presentacion_fase1.html) | Entregada |
| Fase 2 · CNN (imagen) + LSTM/GRU (NASA POWER) + fusión | [`02_centinela_fase2_multimodal.ipynb`](02_centinela_fase2_multimodal.ipynb) · [`informe/Informe_Fase2.pdf`](informe/Informe_Fase2.pdf) · [`informe/Visualizaciones_Cliente_Fase2.pdf`](informe/Visualizaciones_Cliente_Fase2.pdf) · [`fase2/README.md`](fase2/README.md) · [`bitacora_ia/bitacora-ia-fase2.md`](bitacora_ia/bitacora-ia-fase2.md) · [`Sustentacion_Fase2_con_guion.pptx`](Sustentacion_Fase2_con_guion.pptx) | Resuelta; falta la revisión final del equipo y las firmas |
| Fase 3 · Pipeline, GPU y despliegue en el borde | [`03_centinela_fase3_pipeline_despliegue.ipynb`](03_centinela_fase3_pipeline_despliegue.ipynb) · [`src/fase3/`](src/fase3/) · [`api/`](api/README.md) · [`fase3/README.md`](fase3/README.md) · [`bitacora_ia/bitacora-ia-fase3.md`](bitacora_ia/bitacora-ia-fase3.md) · [`informe/Informe_Fase3.pdf`](informe/Informe_Fase3.pdf) · [`Sustentacion_Fase3_con_guion.pptx`](Sustentacion_Fase3_con_guion.pptx) · [modelos exportados](https://github.com/Jagaba2507/centinela-cafe-MLP/releases/tag/fase3-modelos) | Ejecutada en Colab (Tesla T4); falta la revisión del equipo y las firmas |

**Objetivo binario:** `y = 1` si la hoja tiene roya (niveles 1–4) y `0` si está sana. Las hojas con ácaro rojo se excluyen (otra plaga).

## Resultados de la Fase 1

En hojas nuevas, el modelo detectó 83 de 89 hojas con roya (*recall* 0,933) y dio 31 falsas alarmas en 97 hojas sanas, con umbral 0,22 elegido en validación.

Una regla simple de color («¿hay píxeles color pústula?») empata con el MLP en validación (costo 77 frente a 74) y en prueba fue mejor (costo 35 frente a 61; AUC 0,958 frente a 0,937). Superar a ambos en el nivel 1 de roya es la meta de la Fase 2.

## Resultados de la Fase 2

La CNN (EfficientNet-B0 con ajuste fino) detectó en prueba 88 de 89 hojas con roya y 42 de 43 de nivel 1, con 17 falsas alarmas en 97 hojas sanas: costo 22, frente a 61 del MLP y 35 de la regla de color.

Para el clima, la GRU pronostica la humedad de mañana mejor que ARIMA y que la persistencia. La fusión no supera a la imagen sola: con fotos de solo cinco días, el clima funciona como una etiqueta del día, y así se declara. El detalle está en `notas/03 Resultados/Resultados de la Fase 2.md`.

## Resultados de la Fase 3

Ejecución en Colab con una Tesla T4 el 2026-12-02 (9 min, con un corte de sesión simulado en la época 10 y reanudación desde el checkpoint). La ResNet-18 con aumento y CutMix tuvo costo 34 en validación, frente a 48 de la EfficientNet-B0 de la Fase 2, y es la que va a la tablet (D23). Cuantizada a INT8 para LiteRT pesa 10,8 MB en vez de 42,6 MB, con el mismo costo en prueba (11): detecta 87 de 89 hojas con roya y 41 de 43 de nivel 1, con 1 falsa alarma en 97 hojas sanas. Una corrida anterior con la misma receta dio costo 20 en prueba, así que la diferencia con la Fase 2 (22) no la presentamos como una mejora del modelo. En la CPU de Colab el INT8 no fue más rápido (62 frente a 52 ms de mediana); la latencia en la tablet queda por medir.

La precisión mixta bajó la VRAM máxima un 32 % (1.049 → 717 MB, del 7,0 % al 4,8 % de la GPU) y permitió el doble de lote antes del CUDA OOM (2.048 frente a 1.024). Los formatos `.pth`, `.keras`, `.onnx` y `.tflite` FP32 dan la misma salida (`np.allclose`, atol 1e-4). El detalle está en `notas/03 Resultados/Resultados de la Fase 3.md`.

Los modelos exportados (`.pth`, `.keras`, `.onnx` y `.tflite` FP32 e INT8) están en el release [fase3-modelos](https://github.com/Jagaba2507/centinela-cafe-MLP/releases/tag/fase3-modelos), con sus huellas SHA-256.

## Qué hace el cuaderno de la Fase 1

1. **Datos crudos:** etiquetas, polígonos de hoja de Labelbox (se descarta el correo del anotador), fecha y celular del EXIF, y duplicados exactos (SHA-256) y casi exactos (dHash).
2. **Aplanamiento de la imagen:** cada foto se recorta con el polígono de la hoja y se resume en 19 rasgos de color, lesión y textura (caché en `datos/rasgos_fase1.csv`).
3. **EDA → decisiones** (`resultados/eda_decisiones.csv`), con confusores (día, celular, cara) medidos con la V de Cramér.
4. **Partición 70/15/15 estratificada y agrupada** por planta ∪ duplicados; escalador ajustado solo con entrenamiento; líneas base de clase mayoritaria y de escalar crudo.
5. **MLP en PyTorch** (salida en logit + `BCEWithLogitsLoss`), bucle explícito, puntos de control y parada temprana con restauración del mejor estado.
6. **Experimentos:** comparación de capacidad, sobreajuste inducido (R1) y tres correcciones (Dropout, red pequeña, L2).
7. **Evaluación:** umbral elegido en validación con costo 5·FN + FP, prueba evaluada una vez, métricas por clase, *recall* por severidad y error por día y por cara.
8. **Ética** con el Marco ético para la IA en Colombia y **auditoría de las recomendaciones de la IA** (dos errores reales, uno medido con métrica, y uno inducido y declarado).

## Cómo reproducir

```bash
pip install -r requirements.txt
python scripts/descargar_datos.py          # RoCoLe v2 desde el DOI (o descarga manual del .zip)
# Abrir 01_centinela_fase1_mlp.ipynb y usar «Ejecutar todo» (o:)
jupyter nbconvert --to notebook --execute --inplace 01_centinela_fase1_mlp.ipynb
python informe/generar_informe.py          # PDF a partir de resultados/resultados.json
```

**Fase 3 (Colab con GPU T4).** `python scripts/preparar_datos_fase3.py` deja `datos/centinela_fase3_recortes_224.zip`; se sube a `MyDrive/centinela/` junto con el ZIP del repositorio y se ejecuta `03_centinela_fase3_pipeline_despliegue.ipynb` en Colab (Entorno de ejecución → GPU T4). El cuaderno escribe `resultados/fase3/resultados_fase3.json` y `python informe/generar_informe_fase3.py` arma el PDF. Sin GPU, el cuaderno entra en prueba rápida (pocas imágenes y épocas) y sus salidas llevan el sufijo `_prueba`: sirven para verificar el código, no se entregan.

La API de la rama temporal: `uvicorn api.app:app --port 8000` (ver [`api/README.md`](api/README.md)).

El cuaderno busca la carpeta de RoCoLe (con `Annotations/` y `Photos/`) en `ROCOLE_DIR`, `datos/rocole`, `../RoCoLe A robusta coffee leaf images dataset` o Google Drive. No necesita internet.

La primera ejecución calcula los rasgos de las 1.560 fotos en unos minutos; las siguientes usan la caché. La semilla es 42 en `random`, `numpy` y `torch`, con algoritmos deterministas en CPU.

Si PyTorch no está instalado, abre `instalar_entorno.ipynb` y ejecútalo una vez.

## Estructura

```
├── 00_prueba_acoplamiento.ipynb     # Paso 0: procedencia, EXIF y prueba de acoplamiento
├── 01_centinela_fase1_mlp.ipynb     # Fase 1: pasos 1 a 5 y auditoría a la IA
├── 02_centinela_fase2_multimodal.ipynb  # Fase 2: ramas A (CNN), B (RNN/LSTM/GRU) y C (fusión)
├── 03_centinela_fase3_pipeline_despliegue.ipynb  # Fase 3: pipelines, aumento, AMP, INT8, exportación y ruta
├── propuesta-de-datos-fase1.md      # Propuesta de Datos (con anexos)
├── scripts/descargar_datos.py       # Descarga desde la fuente primaria (el repositorio no incluye datos)
├── scripts/generar_figura1.py       # Figura 1 (tamaño del efecto y señal por severidad) sin ejecutar el cuaderno
├── scripts/generar_vault.py         # Notas automáticas del vault de Obsidian (código, resultados, referencias)
├── scripts/verificar_ajustes_fase1.py  # Verificación de los ajustes del 2026-11-14
├── scripts/preparar_datos_fase3.py   # Recortes 224 × 224 en train/val/test por clase y zip para Colab
├── scripts/preparar_api_fase3.py    # Exporta la GRU de la Fase 2 a ONNX para la API (y verifica sus errores)
├── src/figuras.py                   # Funciones de figuras compartidas por cuaderno y scripts
├── src/fase3/                       # Fase 3: datos, aumentos, modelos, entrenar, evaluar y exportar
├── api/                             # Fase 3: API REST (FastAPI + ONNX Runtime) de la GRU
├── resultados/                      # Tablas CSV, resultados.json y figuras/
├── checkpoints/                     # Modelo final de la Fase 1 (.pt) y pesos de la Fase 2 (fase2/*.pth)
├── informe/                         # Generadores e informes en PDF de cada fase
├── bitacora_ia/                     # Bitácoras de IA (fases 1, 2 y 3)
├── fase2/ · fase3/                  # Planes y decisiones de cada fase
├── notas/                           # Vault de Obsidian: decisiones, mapas del código, referencias
└── referencias/centinela.bib        # Referencias para importar en Zotero (Better BibTeX)
```

**Trazabilidad.** Abre esta carpeta como vault de Obsidian y empieza en `notas/00 Inicio.md`. Las instrucciones para Zotero están en `notas/Cómo usar este vault.md`.

## Datos y licencias

- Parraga-Alava, J., Cusme, K., Loor, A. y Santander, E. (2019). *RoCoLe: A robusta coffee leaf images dataset* (Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2 (CC BY 4.0)
- NASA Langley Research Center. (2026). *POWER Project* [Conjunto de datos y API]. https://power.larc.nasa.gov/ (rama temporal de la Fase 2)

Las imágenes no se incluyen en el repositorio. No hay personas identificables: el campo `Created By` de las exportaciones de Labelbox se descarta al cargar.

**Presentaciones.** Los archivos `Sustentacion_Fase*_con_guion.pptx` llevan el guion de cada integrante en las notas del orador (se ven en modo presentación).
