# Centinela del Café · Fase 1 · Línea base con un MLP

Sistema de alerta temprana de **roya** (*Hemileia vastatrix*) en hojas de café robusta para los técnicos de extensión que acompañan a pequeños productores. Proyecto del curso Deep Learning (EA-N-F-004), Maestría en Ciencia de Datos, Universidad Santo Tomás.

**Integrantes:** Jaime Andres Garcia Barros · Adrian Felipe Grateron Ramirez · Jhonatan Smith Doncel Murillo

| Fase | Contenido | Estado |
| --- | --- | --- |
| Paso 0 · Propuesta de Datos | [`propuesta-de-datos-fase1.md`](propuesta-de-datos-fase1.md) y `00_prueba_acoplamiento.ipynb` (anexos A y B) | Aprobada |
| **Fase 1** · MLP sobre rasgos tabulares de la imagen | [`01_centinela_fase1_mlp.ipynb`](01_centinela_fase1_mlp.ipynb) · [`informe/Informe_Fase1.pdf`](informe/Informe_Fase1.pdf) · [`bitacora_ia/bitacora-ia-fase1.md`](bitacora_ia/bitacora-ia-fase1.md) | Entregada |
| Fase 2 · CNN (imagen) + LSTM/GRU (NASA POWER) + fusión | — | Pendiente |

**Objetivo binario:** `y = 1` si la hoja tiene roya (niveles 1–4) y `0` si está sana. Las hojas con ácaro rojo se excluyen (otra plaga).

## Qué hace el cuaderno de la Fase 1

1. **Datos crudos:** etiquetas, polígonos de hoja de Labelbox (se descarta el correo del anotador), fecha y celular del EXIF, y duplicados exactos (SHA-256) y casi exactos (dHash).
2. **Aplanamiento de la imagen:** cada foto se recorta con el polígono de la hoja y se resume en 19 rasgos de color, lesión y textura (caché en `datos/rasgos_fase1.csv`).
3. **EDA → decisiones** (`resultados/eda_decisiones.csv`), con confusores (día, celular, cara) medidos con la V de Cramér.
4. **Partición 70/15/15 estratificada y agrupada** por planta ∪ duplicados; escalador ajustado solo con entrenamiento; líneas base de clase mayoritaria y de escalar crudo.
5. **MLP en PyTorch** (salida en logit + `BCEWithLogitsLoss`), bucle explícito, puntos de control y parada temprana con restauración del mejor estado.
6. **Experimentos:** comparación de capacidad, sobreajuste inducido (R1) y tres correcciones (Dropout, red pequeña, L2).
7. **Evaluación:** umbral elegido en validación con costo 5·FN + FP, prueba evaluada una vez, métricas por clase, *recall* por severidad y error por día y por cara.
8. **Ética** con el Marco ético para la IA en Colombia y **auditoría a la IA** (dos fallos reales, uno con métrica, y uno inducido y declarado).

## Cómo reproducir

```bash
pip install -r requirements.txt
python scripts/descargar_datos.py          # RoCoLe v2 desde el DOI (o descarga manual del .zip)
# Abrir 01_centinela_fase1_mlp.ipynb y usar «Ejecutar todo» (o:)
jupyter nbconvert --to notebook --execute --inplace 01_centinela_fase1_mlp.ipynb
python informe/generar_informe.py          # PDF a partir de resultados/resultados.json
```

El cuaderno busca RoCoLe (carpeta con `Annotations/` y `Photos/`) en `ROCOLE_DIR`, `datos/rocole`, `../RoCoLe A robusta coffee leaf images dataset` o Google Drive. No necesita internet. La primera ejecución calcula los rasgos de las 1.560 fotos (unos minutos); las siguientes usan la caché. Semilla 42 en `random`, `numpy` y `torch`, con algoritmos deterministas en CPU.

## Estructura

```
├── 00_prueba_acoplamiento.ipynb     # Paso 0: procedencia, EXIF y prueba de acoplamiento
├── 01_centinela_fase1_mlp.ipynb     # Fase 1: pasos 1 a 5 y auditoría a la IA
├── propuesta-de-datos-fase1.md      # Propuesta de Datos aprobada (con anexos)
├── scripts/descargar_datos.py       # Descarga desde la fuente primaria (el repositorio no incluye datos)
├── resultados/                      # Tablas CSV, resultados.json y figuras/
├── checkpoints/                     # Modelo final (.pt)
├── informe/                         # generar_informe.py e Informe_Fase1.pdf
└── bitacora_ia/                     # Bitácora de IA con auditoría y firmas
```

## Datos y licencias

- Parraga-Alava, J., Cusme, K., Loor, A. y Santander, E. (2019). *RoCoLe: A robusta coffee leaf images dataset* (Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2 (CC BY 4.0)
- NASA Langley Research Center. (2026). *POWER Project* [Conjunto de datos y API]. https://power.larc.nasa.gov/ (reservado para la Fase 2)

Las imágenes no se incluyen en el repositorio. No hay personas identificables: el campo `Created By` de las exportaciones de Labelbox se descarta al cargar.
