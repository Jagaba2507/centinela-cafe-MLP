# Cuaderno 03 · Fase 3 pipeline y despliegue

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `03_centinela_fase3_pipeline_despliegue.ipynb`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Archivo: `03_centinela_fase3_pipeline_despliegue.ipynb` · 28 celdas · volver a [[00 Inicio]]


## 0. Entorno

- Celdas: 1–2

## 1. Datos en carpetas `train/val/test`

- Celdas: 4–5

## 2. Pipeline de datos: `tf.data` frente a `DataLoader`

*la GPU no debe quedarse esperando a que la CPU lea y prepare las fotos; con *prefetch*, las dos trabajan a la vez y el tiempo por época se acerca al mayor de los dos, no a su suma (Murray et al., 2021).*

- Celdas: 6–9
- Escribe: `{DIR_RES}/pipeline_tiempos.csv`, `{DIR_FIG}/pipeline_tiempos.png`, `{DIR_RES}/pipeline_solapamiento.csv`

## 3. Aumento de datos

- Celdas: 10–11
- Escribe: `{DIR_RES}/aumento_comparacion.csv`

## 4. Entrenamiento acelerado en GPU

*la precisión mixta calcula casi todo en 16 bits, así la red usa menos memoria y entrena más rápido, mientras los pesos maestros siguen en 32 bits para no perder exactitud (Micikevicius et al., 2018).*

- Celdas: 12–18
- Subsecciones: 4.4 ResNet-18 frente a la EfficientNet-B0 de la Fase 2
- Define: `EffNetFase2`, `__init__`, `forward`
- Escribe: `{DIR_RES}/amp_comparacion.csv`, `{DIR_RES}/oom.csv`, `{DIR_RES}/entrenamiento_final.csv`, `{DIR_EXP}/resnet18_centinela.pth`, `{DIR_FIG}/curvas_entrenamiento.png`, `{DIR_RES}/comparacion_validacion.csv`

## 5. Optimización para el borde: cuantización INT8

*se pasan los pesos de 32 bits a enteros de 8 bits, así el modelo ocupa cerca de la cuarta parte y corre más rápido en la tablet, a cambio de una pequeña pérdida de precisión que hay que medir (Jacob et al., 2018).*

- Celdas: 19–20
- Define: `una`
- Escribe: `{DIR_RES}/borde_int8.csv`

## 6. Exportación y verificación de consistencia

- Celdas: 21–22
- Escribe: `{DIR_RES}/consistencia_formatos.csv`

## 7. Ruta de despliegue

- Celdas: 23–24

## 8. Resumen y exportación de resultados

- Celdas: 25–26
- Define: `limpio`
- Escribe: `}.json`

## Referencias

- Celdas: 27
