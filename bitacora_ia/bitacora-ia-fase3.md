# Bitácora de IA · Proyecto Centinela del Café · Fase 3

Registro de cada interacción relevante con asistentes de IA: qué se pidió, qué recomendación se recibió y qué se decidió (Aceptada, Modificada, Rechazada o Pendiente), con su justificación, su fecha y la sección afectada.

A los asistentes de IA no se les entregan registros con datos personales: solo el esquema o filas sintéticas.

| N.º | Fecha (AAAA-MM-DD) | Herramienta | Qué se pidió | Recomendación recibida | Decisión | Justificación y cómo se verificó | Sección afectada | Integrante |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-11-30 | Claude Code (app de Claude) | Revisar la ficha de la Fase 3, el andamiaje del curso y el repositorio, y proponer un plan. | Plan por pasos de la ficha (`fase3/README.md`): ResNet-18 con AMP en Colab, CutMix, cuantización INT8 para LiteRT, `.pth` + `.keras` (pesos copiados de PyTorch) + `.onnx`, y la GRU servida por API REST. Detectó que el PR #10 quedó fuera de `main` y que el PC del equipo tiene GPU AMD sin CUDA, por lo que el entrenamiento va en Colab. | Pendiente | El equipo confirma las decisiones marcadas [decidir] (modelo, clases, ruta del `.keras`, modalidad y fecha). | `fase3/README.md` | Adrian Felipe Grateron Ramirez |
| 2 | 2026-11-30 | Claude Code (app de Claude) | Preparar los datos para Colab sin subir los 2,2 GB de RoCoLe. | `scripts/preparar_datos_fase3.py`: el mismo recorte de la Fase 2 en carpetas `train/val/test` por clase, con manifiesto y SHA-256 de cada recorte; zip de 28,6 MB. | Aceptada | Conteos iguales a la partición de las fases 1 y 2 (1.008 / 199 / 186). La CNN final de la Fase 2 sobre los recortes de prueba del zip reproduce su resultado: 88 detectadas, 1 escapada, 17 falsas alarmas, costo 22. | `scripts/`, datos de Colab | Adrian Felipe Grateron Ramirez |

## Auditoría de las recomendaciones de la IA

_(Se diligencia durante la Fase 3: al menos un fallo no trivial de la IA, documentado y corregido, con su medición.)_

## Firmas

| Integrante | Firma | Fecha |
| --- | --- | --- |
| Jaime Andres Garcia Barros | | |
| Adrian Felipe Grateron Ramirez | | |
| Jhonatan Smith Doncel Murillo | | |
