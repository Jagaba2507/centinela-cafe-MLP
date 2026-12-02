# Resultados de la Fase 3

Volver a [[00 Inicio]] · plan: [[Plan de la Fase 3]] · decisiones: [[Registro de decisiones]] · código: [[Cuaderno 03 · Fase 3 pipeline y despliegue]]

Ejecución en Colab, Tesla T4 (14,6 GB), 2026-12-02, 9 min. Cifras de `resultados/fase3/resultados_fase3.json`; entre corchetes, la celda del cuaderno. Reemplaza a la corrida del 2026-11-30, que no imprimía `scaler.is_enabled()` ni reanudaba desde el checkpoint (bitácora, entrada 14).

## Pipeline (s por época, sin la primera) · celda [4]
| Variante | tf.data | DataLoader |
| --- | --- | --- |
| base | 2,561 | 1,660 |
| paralelo | 1,940 | 2,411 |
| cache | 0,183 | 0,380 |
| optimizado | 0,239 | 0,618 |

Con entrenamiento (celda [5]): 9,4 s por época con el DataLoader base y 4,6 s con el optimizado. Lo que más ahorra es la cache ([[@murray2021tfdata]]). Auditoría del fallo 1 (celda [6]): con la primera época, la IA decía 2,79× más rápido; corregido, 2,04×.

## Aumento (10 épocas, validación) · celda [7]
| Variante | Costo | F1 macro |
| --- | --- | --- |
| sin aumento | 57 | 0,798 |
| con aumento | 44 | 0,849 |
| aumento + CutMix | 39 | 0,829 |

Descartado: tono y saturación (el color de la pústula es la señal). CutMix ([[@yun2019cutmix]]) da el menor costo.

## GPU
- Celda [8]: FP32 1.049 MB (7,0 % de la GPU), 5,6 s por época, `scaler.is_enabled() = False`. Precisión mixta (float16) 717 MB (4,8 %), 4,8 s, `scaler.is_enabled() = True` ([[@micikevicius2018mixed]]).
- Celda [9]: CUDA OOM en FP32 con lote 1.024; con precisión mixta ese lote cabe (13,0 GB) y el OOM llega en 2.048.
- Celda [10]: corte simulado tras la época 10, **reanudado desde la época 10**; 19 épocas, mejor época 13 (pérdida de validación 0,370), pico de VRAM 803 MB (5,4 %), mediana 5,6 s por época.

## Modelo de la tablet (validación) · celda [11]
| Modelo | Umbral | Costo | Recall leve | F1 macro | ms/imagen CPU |
| --- | --- | --- | --- | --- | --- |
| ResNet-18 (Fase 3) | 0,14 | 34 | 0,894 | 0,845 | 83,5 |
| EfficientNet-B0 (Fase 2) | 0,17 | 48 | 0,894 | 0,831 | 55,5 |

## Borde: INT8 ([[@jacob2018quantization]]), prueba de 186 hojas · celda [12]
| | LiteRT FP32 | LiteRT INT8 |
| --- | --- | --- |
| Tamaño (MB) | 42,6 | 10,8 |
| Latencia CPU Colab, mediana (RIC), ms | 51,7 (3,1) | 62,2 (7,4) |
| Umbral (de validación) | 0,14 | 0,16 |
| Costo 5·FN + FP | 11 | 11 |
| Escapadas / falsas alarmas | 2 / 1 | 2 / 1 |
| F1 macro | 0,800 | 0,823 |

62 tensores int8 en el `.tflite` INT8. Frente a la Fase 2 (costo 22: 1 escapada, 17 falsas alarmas); la corrida anterior con la misma receta dio 20, así que no se presenta como mejora del modelo. El INT8 no acelera en x86; la latencia en la tablet (ARM) no se midió.

## Exportación · celda [13]
El `.onnx` tiene 0 inicializadores externos, carga desde una carpeta limpia y reproduce a PyTorch (máx. 9,5e-07). `.pth`, `.keras`, `.onnx` y `.tflite` FP32 pasan `np.allclose` (atol 1e-4). El INT8 difiere hasta 0,18 en los logits, con la misma clase.

## Borde y API · celdas [14] y [15]
Umbral de la tablet 0,16 y zona gris [0,08; 0,16) (D29): 88 alertas, 7 en zona gris y 91 sin señal en las 186 fotos de prueba. La API respondió humedad del 86 % (nivel «alta») para el 2019-04-09.
