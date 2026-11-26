# Cuaderno 02 · Fase 2 multimodal

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `02_centinela_fase2_multimodal.ipynb`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Archivo: `02_centinela_fase2_multimodal.ipynb` · 48 celdas · volver a [[00 Inicio]]


## 0. Configuración

- Celdas: 1–2
- Define: `fijar_semillas`, `buscar_rocole`, `guardar_fig`, `sha256`

## 1. Datos y partición

- Celdas: 3–4
- Define: `leer_meta`

## 2. Rama A · Visión con *transfer learning*

- Celdas: 5–21
- Subsecciones: 2.2 Recorte con el polígono de la hoja · 2.3 Dos arquitecturas preentrenadas · 2.4 Extracción de características (*backbone* congelado) · 2.5 Ajuste fino del último bloque · 2.6 Evaluación única en prueba · 2.7 Grad-CAM: ¿la red mira las lesiones?
- Define: `area_y_brillo`, `recortar`, `crear_backbone`, `ClasificadorCNN`, `__init__`, `embedding`, `forward`, `a_lote`, `probabilidades_cnn`, `prob_roya`, `umbral_por_costo`, `metricas_binarias`, `extraer`, `entrenar_cabeza`, `evaluar_val`, `aumentar`, `modo_entrenamiento`, `ajuste_fino`, `grad_cam`, `clase_objetivo`
- Escribe: `a_eda_clases.png`, `a_recortes_ejemplo.png`, `a_arquitecturas.csv`, `cnn_{nombre}_fe_cabeza_{TAM}.pth`, `a_curvas_fe.png`, `a_curvas_ft.png`, `a_comparacion_val.csv`, `cnn_final.pth`, `a_prueba_vs_fase1.csv`, `a_matriz_confusion_prueba.png`, `a_errores_severidad.csv`, `a_errores_celular.csv`, `a_gradcam_prueba.csv`, `a_gradcam_galeria.png`

## 3. Rama B · Clima con RNN, LSTM y GRU

- Celdas: 23–35
- Subsecciones: 3.2 Análisis exploratorio · 3.5 Evidencia del desvanecimiento del gradiente
- Define: `descargar_serie`, `ventanas`, `tensores`, `Recurrente`, `__init__`, `embedding`, `forward`, `entrenar_rnn`, `predecir`, `errores`
- Escribe: `b_eda_serie.png`, `b_pacf.png`, `b_metricas.csv`, `b_curvas.png`, `b_prediccion_2019.png`, `b_desvanecimiento.png`, `rnn_final.pth`

## 4. Rama C · Fusión por hoja (Opción 1, D13)

- Celdas: 37–43
- Subsecciones: 4.2 Fusión, ablación y control del día
- Define: `CabezaFusion`, `__init__`, `forward`, `estandarizar`, `entrenar_fusion`
- Escribe: `c_alineacion_por_dia.csv`, `fusion_final.pth`, `c_ablacion.csv`, `c_ablacion.png`, `c_cliente.png`

## 5. Auditoría de las recomendaciones de la IA

- Celdas: 44

## 6. Resumen y exportación

- Celdas: 45–46
- Define: `limpio`
- Escribe: `resultados_fase2.json`

## Referencias

- Celdas: 47
