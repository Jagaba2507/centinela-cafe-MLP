# Resultados de la Fase 3

Volver a [[00 Inicio]] · plan: [[Plan de la Fase 3]] · decisiones: [[Registro de decisiones]] · código: [[Cuaderno 03 · Fase 3 pipeline y despliegue]]

Ejecución en Colab, Tesla T4 (14,6 GB), 2026-11-30, 8 min 34 s. Cifras de `resultados/fase3/resultados_fase3.json`.

## Pipeline (s por época, sin la primera)
| Variante | tf.data | DataLoader |
| --- | --- | --- |
| base | 0,787 | 2,949 |
| paralelo | 1,269 | 2,338 |
| cache | 0,229 | 0,373 |
| optimizado | 0,468 | 0,624 |

Con entrenamiento: 9,0 s por época con el DataLoader base y 6,0 s con el optimizado. Con 2 núcleos de CPU, paralelizar no ayudó a tf.data; lo que más ahorra es la cache ([[@murray2021tfdata]]).

## Aumento (10 épocas, validación)
| Variante | Costo | F1 macro |
| --- | --- | --- |
| sin aumento | 57 | 0,798 |
| con aumento | 44 | 0,849 |
| aumento + CutMix | 39 | 0,829 |

CutMix ([[@yun2019cutmix]]) da el menor costo; el F1 macro es algo menor que con el aumento simple.

## GPU
- FP32: 1.048 MB de VRAM, 5,5 s por época. Precisión mixta (float16): 718 MB, 5,2 s ([[@micikevicius2018mixed]]).
- CUDA OOM: FP32 con lote 1.024; precisión mixta con lote 2.048.
- Entrenamiento final: 18 épocas (parada temprana, mejor época 12, pérdida de validación 0,367), checkpoint cada 5 épocas en Drive.

## Modelo de la tablet (validación)
| Modelo | Costo | Recall leve | F1 macro | ms/imagen CPU |
| --- | --- | --- | --- | --- |
| ResNet-18 (Fase 3) | 39 | 0,915 | 0,856 | 80,7 |
| EfficientNet-B0 (Fase 2) | 48 | 0,894 | 0,831 | 35,4 |

## Borde: INT8 ([[@jacob2018quantization]]), prueba de 186 hojas
| | LiteRT FP32 | LiteRT INT8 |
| --- | --- | --- |
| Tamaño (MB) | 42,6 | 10,8 |
| Latencia CPU Colab (ms) | 54,1 | 60,2 |
| Costo 5·FN + FP | 20 | 20 |
| Escapadas / falsas alarmas | 2 / 10 | 2 / 10 |
| F1 macro | 0,823 | 0,814 |

Frente a la Fase 2 (costo 22: 1 escapada, 17 falsas alarmas). El INT8 no acelera en x86; la latencia en la tablet (ARM) no se midió.

## Exportación
`.pth`, `.keras`, `.onnx` (un solo archivo) y `.tflite` FP32 pasan `np.allclose` (atol 1e-4). El INT8 difiere hasta 0,29 en los logits, pero da la misma clase en las imágenes de control.
