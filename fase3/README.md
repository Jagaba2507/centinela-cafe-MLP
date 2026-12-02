# Centinela del Café · Fase 3 · Plan de trabajo

**En una frase:** la Fase 3 convierte el modelo de imagen de la Fase 2 en una herramienta de campo. Se entrena rápido en una GPU de Colab, se comprime para que corra sin internet en una tablet y se exporta en formatos estándar; el modelo de clima se sirve desde la nube.

Este documento es el plan. Las decisiones de la sección 3 quedaron confirmadas por el equipo el 2026-11-30, y la implementación está en `03_centinela_fase3_pipeline_despliegue.ipynb`, `src/fase3/` y `api/`.

Fuente: ficha «Actividad · Proyecto Centinela · Fase 3 (Módulo 3) — Pipeline, GPU y Despliegue» y andamiaje del curso `07-scaffold-centinela-fase3.ipynb`.

## 1. Qué se conserva de las fases anteriores

| Elemento | Detalle |
| --- | --- |
| Problema y cliente | Alerta de roya para técnicos de extensión; ahora en el rol de un equipo de MLOps de una entidad como AGROSAVIA (escenario hipotético). |
| Datos | RoCoLe v2 desde el DOI, sin ácaro rojo (D02), y NASA POWER 1981–2026 (D17). Sin Kaggle. |
| Partición | La misma de las fases 1 y 2 (`resultados/particion.csv`): 1.008 / 199 / 186 fotos, agrupada por planta ∪ duplicados. |
| Recorte | El de la Fase 2: polígono de la hoja, fondo gris, lienzo de 224 × 224, sin rotar por EXIF (D06). |
| Métrica de decisión | Costo 5·FN + FP con umbral elegido en validación (D08); macro-F1 de las tres clases como apoyo. |
| Línea base a comparar | EfficientNet-B0 con ajuste fino de la Fase 2: costo 22 en prueba (D16). |

## 2. Qué exige la ficha y cómo lo cumplimos

| Paso (peso en la rúbrica) | Qué pide | Plan |
| --- | --- | --- |
| **1. Entorno GPU** | Colab; documentar GPU (T4, L4…), VRAM y cuota; datos en `train/val/test` por clase | Una sola persona corre el cuaderno en Colab (T4). Los recortes van a Drive en un zip ya organizado (sección 4). |
| **2. Pipeline (20 %, con el paso 3)** | El mismo pipeline en `tf.data` y `DataLoader`, con *cache* y *prefetch*; comparar el tiempo de carga por época | Un módulo con las dos versiones. Se miden cuatro variantes por framework (sin optimizar, + *cache*, + *prefetch*, ambas) y se grafica el tiempo por época. |
| **3. Aumento de datos** | ≥ 4 transformaciones justificadas; Mixup o CutMix; validación con y sin aumento a 10 épocas; grilla 3 × 3 | Volteo horizontal y vertical, rotación, recorte aleatorio (`RandomResizedCrop` suave), brillo y contraste. **El tono y la saturación no se tocan**: el amarillo-naranja de la pústula es la señal (decisión de la Fase 2). Técnica avanzada: **CutMix**, que conserva lesiones locales. |
| **4. Entrenamiento GPU (20 %)** | **ResNet-18** preentrenada con precisión mixta (FP16 en la T4), VRAM antes y después, *checkpoint* cada 5 épocas, CUDA OOM documentado, curvas | ResNet-18 de `torchvision` (ImageNet) con cabeza de tres clases. Se entrena en FP32 y en FP16 (AMP + `GradScaler`) con la misma semilla; se mide `torch.cuda.max_memory_allocated` y el tiempo por época. Se provoca un OOM con un lote grande y se documenta la solución. *Checkpoints* cada 5 épocas en Drive, con reanudación. |
| **5. Compresión para el borde (20 %, con el paso 6)** | Al menos una técnica (cuantización INT8, poda o destilación) con tabla antes/después: tamaño, latencia, F1 en prueba | **Cuantización INT8 tras el entrenamiento** para LiteRT, con un conjunto representativo tomado de entrenamiento. Tabla FP32 frente a INT8 con tamaño (MB), latencia (ms/imagen) y F1 / costo en prueba, y discusión del compromiso. |
| **6. Exportación** | `.pth`, `.keras` y `.onnx`; verificar que cada formato carga y predice igual; ONNX con `np.allclose(atol=1e-4)` por la ruta estable (`torch.export`, `external_data=False`) | `.pth` (PyTorch) y `.onnx` (pasaporte portable). `.keras`: ResNet-18 en Keras con los pesos copiados de PyTorch (D25). Verificación de consistencia entre los tres formatos con lotes de 1 y 4 imágenes. |
| **7. Ruta de despliegue (20 %)** | Rama visual offline con LiteRT en la tablet; rama temporal por API REST; trade-offs; Transparencia y Beneficio Social; mitigación de FP/FN | La CNN INT8 corre en la tablet sin internet. La GRU de la Fase 2 (`checkpoints/fase2/rnn_final.pth`) se exporta a ONNX y se sirve con una API pequeña (FastAPI + ONNX Runtime) que devuelve el pronóstico de humedad. La alerta siempre lleva a verificación en campo. |
| **IA (10 %)** | Bitácora con Aceptada / Modificada / Rechazada y una auditoría con un fallo no trivial | `bitacora_ia/bitacora-ia-fase3.md`. Caso candidato del propio curso: el exportador ONNX (`dynamo`, `external_data`). |
| **Informe (10 %)** | PDF de máximo 4 páginas: pipelines, GPU, tabla Edge, ruta de despliegue, APA | Generado por script desde un `resultados_fase3.json`, como en las fases 1 y 2 (sin cifras escritas a mano). |

## 3. Decisiones del equipo (confirmadas el 2026-11-30)

| ID | Decisión | Por qué |
| --- | --- | --- |
| D22 | La Fase 3 se hace **en equipo** (los tres integrantes). | El docente lo dejó en equipo, aunque la ficha dice «Individual». |
| D23 | **ResNet-18** preentrenada en ImageNet, como pide la ficha, comparada en validación con la EfficientNet-B0 de la Fase 2. | La que va a la tablet se elige por costo en validación y latencia, nunca por la prueba. |
| D24 | Se mantienen las **tres clases** (sana / leve / moderada a severa) con alerta binaria P(leve) + P(moderada a severa). | Comparación directa con las fases 1 y 2 (misma partición, mismo costo 5·FN + FP). |
| D25 | El `.keras` es una **ResNet-18 escrita en Keras con los pesos copiados** de la entrenada en PyTorch; de ese modelo sale el LiteRT INT8. | La ficha pide dos implementaciones equivalentes; copiar los pesos garantiza que sean el mismo modelo y se verifica con `np.allclose`. |
| D26 | Aumento sin cambios de tono ni saturación; técnica avanzada: **CutMix**. | El amarillo-naranja de la pústula es la señal (Fase 2); CutMix conserva lesiones locales. |
| D27 | La normalización de ImageNet va **dentro** del modelo: la tablet le entrega la foto recortada con valores en [0, 1]. | Evita que la app reimplemente el preprocesamiento y se equivoque. |
| D28 | La rama temporal es la **GRU de la Fase 2**, exportada a ONNX y servida por una API REST (FastAPI + ONNX Runtime). | Las capas recurrentes no se exportan de forma fiable a LiteRT (ficha); en la nube basta con ONNX Runtime. |
| D29 | Por debajo del umbral la app no alerta; entre la mitad del umbral y el umbral (zona gris) pide fotografiar otra hoja de la misma planta. | Ahí caen las royas que se escapan; concreta la revisión de las hojas cercanas al umbral. Pendiente de visto bueno del equipo. |

## 4. Datos para Colab

Se entrega un zip con los recortes de la Fase 2 ya organizados, para no subir los 2,2 GB de RoCoLe:

```
centinela_fase3_recortes_224/
├── train/{sana, leve, moderada_severa}/*.png
├── val/{sana, leve, moderada_severa}/*.png
├── test/{sana, leve, moderada_severa}/*.png
└── manifiesto.csv   # archivo, planta, clase, subconjunto, SHA-256 del recorte
```

El zip no va al repositorio (las imágenes no se redistribuyen; `datos/` está en `.gitignore`). Se sube a Google Drive y el cuaderno lo descomprime en el disco local de Colab, que es más rápido que leer desde Drive.

## 5. Entregables

- [ ] `03_centinela_fase3_pipeline_despliegue.ipynb` ejecutado en Colab con todas las salidas.
- [ ] Modelos exportados: `.pth`, `.keras`, `.onnx` y el `.tflite` INT8 (LiteRT), más la GRU en ONNX para la API.
- [ ] `api/`: servicio REST de la rama temporal, con instrucciones para ejecutarlo.
- [ ] `informe/Informe_Fase3.pdf` (≤ 4 páginas).
- [ ] `bitacora_ia/bitacora-ia-fase3.md` con auditoría.
- [ ] Vault de Obsidian y Zotero al día: decisiones de la Fase 3 y referencias nuevas (Murray et al., 2021; Zhang et al., 2018; Yun et al., 2019; Micikevicius et al., 2018; Jacob et al., 2018; LiteRT).

## 6. Orden de trabajo sugerido

1. Unir `fase2-resultados` a `main` (el PR #10 quedó fuera de `main`).
2. Confirmar las decisiones de la sección 3.
3. Subir el zip de recortes a Drive.
4. Escribir el cuaderno a partir del andamiaje del curso y probarlo en CPU con pocas imágenes.
5. Ejecutarlo completo en Colab con GPU (una sola persona, por la cuota).
6. Exportar, cuantizar, montar la API y medir.
7. Informe, bitácora, vault y sustentación.
