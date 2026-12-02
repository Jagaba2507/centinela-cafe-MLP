# Registro de decisiones

**En una frase:** cada decisión del proyecto, con la fecha, la evidencia que la respalda y dónde vive en el código.

Volver a [[00 Inicio]] · nuevas decisiones con [[Plantilla · Decisión]] · decisiones del EDA en [[Decisiones del EDA]]

| ID | Fecha | Decisión | Evidencia o fuente | Dónde vive |
| --- | --- | --- | --- | --- |
| D01 | 2026-10-31 | Fuentes: RoCoLe v2 + NASA POWER (no Copernicus ni Kaggle). | Bitácora de la Fase 1, entrada 1; Propuesta, sección 3 | `scripts/descargar_datos.py` |
| D02 | 2026-10-31 | Excluir las 167 hojas con ácaro rojo (otra plaga). Se mantiene en la Fase 2. | Propuesta, sección 1; decisión del equipo ratificada el 2026-11-14 | Cuaderno 01, §0 `CLASE_EXCLUIDA` |
| D03 | 2026-10-31 | Objetivo binario: roya (niveles 1–4) frente a sana. | Propuesta, sección 1 | Cuaderno 01, §1.4 |
| D04 | 2026-10-31 | Clave por muestra (sitio, día EXIF), no agregada. | Bitácora de la Fase 1, entradas 2 y 5; [[Clave de alineación]] | Cuaderno 00, §3–5 |
| D05 | 2026-11-07 | Partición 70/15/15 estratificada y agrupada por planta ∪ duplicados. | Bitácora de la Fase 1, entrada 16 (auditoría inducida) | Cuaderno 01, §4; `resultados/particion.csv` |
| D06 | 2026-11-07 | No rotar las fotos por EXIF: los polígonos están en píxeles sin rotar. | Bitácora de la Fase 1, entrada 17 | Cuaderno 01, §1.2 y §2 |
| D07 | 2026-11-07 | Aplanar cada foto en 19 rasgos dentro del polígono de la hoja. | Cuaderno 01, §2 | `rasgos_foto` |
| D08 | 2026-11-07 | Costo FN = 5 y FP = 1; umbral elegido en validación y prueba evaluada una sola vez. | Bitácora de la Fase 1, entrada 18 (supuesto declarado) | Cuaderno 01, §8 |
| D09 | 2026-11-07 | Modelo final: el de menor costo y, si hay empate práctico, el de menos parámetros. | Bitácora de la Fase 1, entrada 20; `resultados/seleccion_modelo.csv` | Cuaderno 01, §7.3 |
| D10 | 2026-11-14 | Corregir la lectura EXIF, documentar las etiquetas contradictorias y la redacción de la línea base. | [[Ajustes a la Fase 1]]; bitácora de la Fase 2, entradas 1 a 3 | Cuaderno 01, §1.2 y §1.3 |
| D11 | 2026-11-14 | Rehacer la Figura 1 con tamaño del efecto y señal por severidad, y discutirla. | Observación del docente; [[Figura 1 · discusión]] | `src/figuras.py` |
| D12 | 2026-11-14 | La Fase 2 se trabaja entre los 3 integrantes. | Confirmado por el equipo el 2026-11-14 (la ficha dice «individual»; conviene conservar la confirmación del docente por escrito) | — |
| D13 | 2026-11-14 | Fusión: Opción 1, por hoja con ablación honesta y control del día. | Decisión del equipo; [[Rama C · Fusión]] | Cuaderno 02, §4 |
| D14 | 2026-11-14 | Trazabilidad con un vault de Obsidian y referencias en Zotero. | Observación del docente; [[Cómo usar este vault]] | `notas/`, `referencias/` |
| D15 | 2026-11-14 | CNN con tres clases sin ácaro rojo: sana, roya leve (nivel 1) y moderada a severa (niveles 2–4); alerta binaria = P(leve) + P(moderada a severa). | Plan de la Fase 2, §3.1; bitácora de la Fase 2, entradas 9 y 10 (la v1 con ácaro se rechazó: 9 de 10 hojas con ácaro se marcaban como roya) | Cuaderno 02, §1–2 |
| D16 | 2026-11-14 | Modelo de imagen: **EfficientNet-B0 con ajuste fino**, umbral 0,17. | Menor costo en validación (48, frente a 52 de ResNet50 con ajuste fino y 74–78 con extracción de rasgos); [[Resultados de la Fase 2]] | Cuaderno 02, §2; `checkpoints/fase2/cnn_final.pth` |
| D17 | 2026-11-14 | Serie climática de 1981 a 2026 (16.740 días), partida en orden temporal; la prueba (2019–2026) contiene los días de las fotos. | Mínimo de la ficha: 1.000 observaciones; más años dan más ventanas de entrenamiento (cierra la pregunta abierta de los años) | Cuaderno 02, §3 (`ANIO_INICIO`) |
| D18 | 2026-11-14 | Rama B: pronóstico de RH2M de mañana con ventana de 14 días; celda elegida: **GRU**. | RMSE de validación 2,204 frente a 2,215 de la LSTM; menos parámetros (13.697 frente a 18.241); supera a ARIMA ([[@box2016time]]) y a la persistencia | Cuaderno 02, §3; `checkpoints/fase2/rnn_final.pth` |
| D19 | 2026-11-14 | Se declara el resultado negativo de la fusión: el clima rinde igual que el día de toma en *one-hot*. | Ablación y control del día; χ² clase–día = 25,57 (p = 0,0012); [[Rama C · Fusión]] | Cuaderno 02, §4; `checkpoints/fase2/fusion_final.pth` |
| D20 | 2026-11-14 | El modelo de imagen se mantiene aunque la cabeza «solo imagen» de la ablación tuvo menor costo en prueba (9 frente a 22). | En validación la CNN fue mejor (48 frente a 56); elegir con la prueba la convertiría en otra validación | Cuaderno 02, §4.2 |
| D21 | 2026-11-26 | Citar ARIMA con Box et al. (2016) y registrar los resultados de la Fase 2 en el vault. | Revisión de trazabilidad; bitácora de la Fase 2, entrada 12 | Cuaderno 02, §3; informe de la Fase 2; `scripts/generar_vault.py` |
| D22 | 2026-11-30 | La Fase 3 se trabaja entre los 3 integrantes. | El docente la dejó en equipo (la ficha dice «Individual») | — |
| D23 | 2026-11-30 | ResNet-18 preentrenada, comparada en validación con la EfficientNet-B0 de la Fase 2; a la tablet va la elegida por costo en validación y latencia. | Ficha de la Fase 3; [[Plan de la Fase 3]] | Cuaderno 03, §4.4 |
| D24 | 2026-11-30 | Se mantienen las tres clases y la alerta binaria P(leve) + P(moderada a severa). | Comparación directa con las fases 1 y 2 | `src/fase3/evaluar.py` |
| D25 | 2026-11-30 | El `.keras` es una ResNet-18 en Keras con los pesos copiados de PyTorch; de él sale el LiteRT INT8. | Equivalencia verificada con `np.allclose` (atol 1e-4) | `src/fase3/modelos.py`; cuaderno 03, §5 |
| D26 | 2026-11-30 | Aumento sin cambios de tono ni saturación; técnica avanzada: CutMix. | La pústula amarillo-naranja es la señal (Fase 2); [[@yun2019cutmix]] | `src/fase3/aumentos.py`; cuaderno 03, §3 |
| D27 | 2026-11-30 | La normalización de ImageNet va dentro del modelo; la entrada es la foto recortada en [0, 1]. | La app no reimplementa el preprocesamiento | `src/fase3/modelos.py` |
| D28 | 2026-11-30 | La GRU de la Fase 2 se exporta a ONNX y se sirve con FastAPI + ONNX Runtime. | Las capas recurrentes no se exportan de forma fiable a LiteRT (ficha) | `api/`; `scripts/preparar_api_fase3.py` |
| D29 | 2026-12-02 | Zona gris bajo el umbral: entre la mitad del umbral y el umbral, la app pide otra foto de la misma planta. | Ahí caen las royas que se escapan; lo pide C4 de la rúbrica. Pendiente de visto bueno del equipo | Cuaderno 03, celda [14]; informe, anexo |

## Decisiones pendientes
Ver [[Preguntas abiertas]].
