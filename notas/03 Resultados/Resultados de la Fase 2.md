# Resultados de la Fase 2

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `resultados/fase2/resultados_fase2.json y sus CSV`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Ejecución del cuaderno 02: 2026-11-14T21:40:12 · semilla 42 · dispositivo cpu · clases sana, leve, moderada_severa · recorte 224 px · volver a [[00 Inicio]] · discusión en [[Rama A · CNN]], [[Rama B · LSTM y GRU]] y [[Rama C · Fusión]]

## Rama A · CNN

### Arquitecturas

| Arquitectura | Parámetros (M) | Capas conv./lineales | Embedding | ms por foto (CPU) | Top-1 ImageNet (%) |
| --- | --- | --- | --- | --- | --- |
| resnet50 | 23,51 | 53 | 2048 | 89,7 | 80,86 |
| efficientnet_b0 | 4,01 | 81 | 1280 | 40,0 | 77,69 |

### Extracción de rasgos (FE) frente a ajuste fino (FT), en validación

| arquitectura | estrategia | parametros_entrenables | macro_f1_val | recall_leve_val | auc_roya_val | umbral_val | costo_val | segundos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| resnet50 | FE | 6147 | 0,787 | 0,723 | 0,922 | 0,39 | 74 | 133,248 |
| efficientnet_b0 | FE | 3843 | 0,737 | 0,745 | 0,912 | 0,27 | 78 | 73,752 |
| resnet50 | FT | 14970883 | 0,789 | 0,681 | 0,941 | 0,23 | 52 | 1592,409 |
| efficientnet_b0 | FT | 3159583 | 0,831 | 0,745 | 0,947 | 0,17 | 48 | 1226,515 |

**Modelo elegido:** efficientnet_b0 · FT, umbral 0,17 (menor costo 5·FN + FP en validación).

### Prueba frente a la Fase 1 (alerta binaria)

| modelo | exactitud | auc | recall_roya | precision_roya | VP | FN | FP | VN | costo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CNN efficientnet_b0 · FT (u=0.17) | 0,903 | 0,995 | 0,989 | 0,838 | 88 | 1 | 17 | 80 | 22 |
| MLP C_16x8 (u=0.22) | 0,801 | 0,937 | 0,933 | 0,728 | 83 | 6 | 31 | 66 | 61 |
| Escalar crudo pct_amarillo_naranja (u=0.0001) | 0,855 | 0,958 | 0,978 | 0,777 | 87 | 2 | 25 | 72 | 35 |
| Clase mayoritaria (sana) | 0,522 | 0,5 | 0,0 | 0,0 | 0 | 89 | 0 | 97 | 445 |

### Alerta por nivel de severidad (prueba)

|  | fotos | alertas | tasa | tasa_mlp_fase1 |
| --- | --- | --- | --- | --- |
| sana (tasa de FP) | 97 | 17 | 0,175 | 0,32 |
| roya nivel 1 (recall) | 43 | 42 | 0,977 | 0,884 |
| roya nivel 2 (recall) | 24 | 24 | 1,0 | 0,958 |
| roya nivel 3 (recall) | 18 | 18 | 1,0 | 1,0 |
| roya nivel 4 (recall) | 4 | 4 | 1,0 | 1,0 |

### Tres clases en prueba

| Clase | Precisión | Recall | F1 | Fotos |
| --- | --- | --- | --- | --- |
| sana | 0,979 | 0,959 | 0,969 | 97 |
| leve | 0,652 | 0,698 | 0,674 | 43 |
| moderada_severa | 0,756 | 0,739 | 0,747 | 46 |

### Grad-CAM (prueba): ¿la red mira la hoja?

| Clase | Fracción de la atención dentro de la hoja | Fracción del lienzo que es hoja | Concentración (veces) |
| --- | --- | --- | --- |
| sana | 0,549 | 0,191 | 2,94 |
| leve | 0,678 | 0,238 | 2,92 |
| moderada_severa | 0,596 | 0,248 | 2,47 |

![[resultados/fase2/figuras/a_gradcam_galeria.png]]

## Rama B · Clima

- Serie NASA POWER: 1981-01-01 a 2026-10-31 (16740 días, sin faltantes; SHA-256 `8a9ffa7bf353…`).
- Cortes en orden temporal: entrenamiento 1981-01-01 a 2012-02-27; validacion 2012-02-28 a 2018-12-31; prueba 2019-01-01 a 2026-10-31.
- Ventana de referencia: 14 días · ARIMA(2,0,2) elegido por AIC · celda elegida: **GRU** · parámetros: RNN 4.609, LSTM 18.241, GRU 13.697.

### Pronóstico de la humedad de mañana (RMSE / MAE en puntos de humedad, MAPE en %)

| Tramo | Modelo | RMSE | DE RMSE | MAE | DE MAE | MAPE % | DE MAPE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| prueba | ARIMA(2,0,2) | 2,535 |  | 1,94 |  | 2,756 |  |
| prueba | GRU | 2,32 | 0,007 | 1,786 | 0,005 | 2,539 | 0,008 |
| prueba | LSTM | 2,335 | 0,009 | 1,797 | 0,008 | 2,552 | 0,01 |
| prueba | Persistencia (mañana = hoy) | 2,684 |  | 2,057 |  | 2,92 |  |
| prueba | RNN | 2,377 | 0,016 | 1,838 | 0,014 | 2,608 | 0,016 |
| validacion | ARIMA(2,0,2) | 2,415 |  | 1,867 |  | 2,723 |  |
| validacion | GRU | 2,204 | 0,002 | 1,71 | 0,004 | 2,5 | 0,005 |
| validacion | LSTM | 2,215 | 0,01 | 1,722 | 0,006 | 2,514 | 0,01 |
| validacion | Persistencia (mañana = hoy) | 2,558 |  | 1,993 |  | 2,908 |  |
| validacion | RNN | 2,25 | 0,009 | 1,749 | 0,009 | 2,551 | 0,009 |

### Desvanecimiento del gradiente (ventana de 60 días)

| Celda | Gradiente que llega al día más antiguo / al más reciente |
| --- | --- |
| RNN | 2,7e-10 |
| LSTM | 2,2e-05 |
| GRU | 3,9e-03 |

## Rama C · Fusión

- Clase frente a día de toma: χ² = 25,57, gl = 8, p = 0,0012. La severidad depende del día, así que el clima puede actuar como etiqueta del día.

### Alineación por día de toma

| dia | sana | leve | moderada_severa | fotos | prop_roya | hr_pronosticada_dia_toma | hr_real_dia_toma |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2019-04-09 | 45 | 20 | 23 | 88 | 0,489 | 86,0 | 82,8 |
| 2019-04-10 | 214 | 92 | 75 | 381 | 0,438 | 84,3 | 81,2 |
| 2019-04-11 | 391 | 152 | 111 | 654 | 0,402 | 82,7 | 82,2 |
| 2019-05-01 | 70 | 43 | 10 | 123 | 0,431 | 86,5 | 85,8 |
| 2019-05-02 | 71 | 37 | 39 | 147 | 0,517 | 87,1 | 85,0 |

### Ablación

| modelo | macro_f1_val | auc_roya_val | costo_val | umbral | macro_f1_prueba | auc_roya_prueba | recall_roya_prueba | FN | FP | costo_prueba |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| solo imagen | 0,806 | 0,937 | 56 | 0,5 | 0,767 | 0,994 | 0,989 | 1 | 4 | 9 |
| solo clima | 0,391 | 0,535 | 113 | 0,63 | 0,341 | 0,514 | 1,0 | 0 | 97 | 97 |
| fusión imagen + clima | 0,759 | 0,936 | 50 | 0,32 | 0,754 | 0,994 | 0,989 | 1 | 7 | 12 |
| solo día (one-hot) | 0,391 | 0,535 | 113 | 0,63 | 0,341 | 0,514 | 1,0 | 0 | 97 | 97 |
| control: imagen + día (one-hot) | 0,802 | 0,938 | 51 | 0,31 | 0,786 | 0,992 | 0,989 | 1 | 7 | 12 |

![[resultados/fase2/figuras/c_ablacion.png]]
