"""Código de la Fase 3 del Proyecto Centinela del Café: pipeline, entrenamiento en GPU, borde y exportación.

Módulos:
    datos      carpetas train/val/test, Dataset de PyTorch, pipelines DataLoader y tf.data, medición de tiempos
    aumentos   transformaciones de aumento (PyTorch y Keras), CutMix y grilla 3 × 3
    modelos    ResNet-18 en PyTorch y su equivalente en Keras con los pesos copiados
    entrenar   bucle con precisión mixta, checkpointing cada N épocas y demostración de CUDA OOM
    evaluar    probabilidades, umbral por costo 5·FN + FP, métricas y latencia
    exportar   ONNX (torch.export), .keras, LiteRT FP32 / INT8 y verificación de consistencia
"""
CLASES = ["sana", "leve", "moderada_severa"]
COSTO_FN, COSTO_FP = 5, 1                     # D08
MEDIA_IMAGENET = (0.485, 0.456, 0.406)
DESV_IMAGENET = (0.229, 0.224, 0.225)
GRIS = (124, 116, 104)                        # fondo del recorte de la Fase 2: la media de ImageNet
