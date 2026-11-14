# Rama A · CNN (imagen)

**En una frase:** una red preentrenada mira la foto completa de la hoja y aprende a encontrar la pústula, en lugar de promediar 19 números.

Volver a [[Plan de la Fase 2]] · rúbrica: criterio 1 (20 %)

## Por qué hace falta
- [[Figura 1 · discusión]]: en el nivel 1 la lesión ocupa una mediana del 0,26 % de la hoja, y un promedio la diluye.
- Línea base a superar en prueba: regla de color (costo 35) y MLP (costo 61) ([[Resultados de la Fase 1]]).

## Propuesta (pendiente de aprobar, ver [[Preguntas abiertas]])
- Tres clases: sana (791) / roya leve, nivel 1 (344) / moderada a severa, niveles 2–4 (258). La alerta binaria es P(leve) + P(moderada a severa).
- ResNet50 ([[@he2016deep]]) frente a EfficientNet-B0 ([[@tan2019efficientnet]]): parámetros, profundidad y velocidad de inferencia.
- Primero extracción de rasgos y luego ajuste fino del último bloque; se decide con datos de validación.
- Recorte con el polígono de la hoja, sin rotar por EXIF ([[Registro de decisiones#D06]]).
- Aumento de datos **sin cambiar el tono**: el color de la pústula es la señal.
- Grad-CAM ([[@selvaraju2017gradcam]]) para verificar que la red mira las lesiones y no el fondo.
- Misma partición, semilla 42 y umbral por costo de la Fase 1.

## Bitácora de experimentos
| Fecha | Experimento | Resultado en validación | Decisión |
| --- | --- | --- | --- |
| | | | |
