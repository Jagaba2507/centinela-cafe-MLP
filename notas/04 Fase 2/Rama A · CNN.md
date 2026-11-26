# Rama A · CNN (imagen)

**En una frase:** una red preentrenada mira la hoja recortada y encuentra la pústula; reduce el costo de errores en prueba de 61 (MLP) a 22.

Volver a [[Plan de la Fase 2]] · rúbrica: criterio 1 (20 %) · cifras completas en [[Resultados de la Fase 2]] · código en [[Cuaderno 02 · Fase 2 multimodal]] (§2)

## Por qué hacía falta
- [[Figura 1 · discusión]]: en el nivel 1 la lesión ocupa una mediana del 0,26 % de la hoja, y un promedio sobre la hoja la diluye.
- Línea base a superar en prueba: regla de color (costo 35) y MLP (costo 61) ([[Resultados de la Fase 1]]).

## Qué se hizo (decisiones [[Registro de decisiones#D15]] y D16)
- **Tres clases** sin ácaro rojo: sana / roya leve / moderada a severa. La alerta binaria es P(leve) + P(moderada a severa).
- **Dos arquitecturas** ([[@he2016deep]], [[@tan2019efficientnet]]):

| | ResNet50 | EfficientNet-B0 |
| --- | --- | --- |
| Parámetros | 23,5 M | 4,0 M |
| Capas convolucionales y lineales | 53 | 81 |
| ms por foto (CPU, 224 px) | 89,7 | 40,0 |
| Top-1 en ImageNet | 80,9 % | 77,7 % |

- **Extracción de rasgos frente a ajuste fino**, con la misma partición, semilla 42 y umbral por costo de la Fase 1.
- Recorte con el polígono de la hoja, sin rotar por EXIF; aumento de datos sin tocar el tono.

## Bitácora de experimentos (validación)
| Fecha | Experimento | Macro F1 | Recall leve | AUC roya | Costo | Decisión |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-14 | ResNet50 · extracción de rasgos | 0,787 | 0,723 | 0,922 | 74 | Descartado |
| 2026-11-14 | EfficientNet-B0 · extracción de rasgos | 0,737 | 0,745 | 0,912 | 78 | Descartado |
| 2026-11-14 | ResNet50 · ajuste fino | 0,789 | 0,681 | 0,941 | 52 | Segundo |
| 2026-11-14 | **EfficientNet-B0 · ajuste fino** | **0,831** | **0,745** | **0,947** | **48** | **Elegido** (umbral 0,17) |

**Lectura:** la teoría favorecía congelar la red (unas mil fotos), pero los datos favorecieron el ajuste fino. Una explicación posible (hipótesis, no probada) es que las pústulas pequeñas son un patrón que los filtros de ImageNet no capturan sin ajustarse.

## Resultado en prueba (186 hojas, evaluada una vez)
- Costo **22** (1 escapada, 17 falsas alarmas), frente a 61 del MLP y 35 de la regla de color. AUC 0,995.
- **Nivel 1:** 42 de 43 hojas detectadas (0,977), frente a 0,884 del MLP. Falsas alarmas en hojas sanas: 0,175, frente a 0,320.
- **Tres clases:** lo más difícil es separar leve de moderada (F1 0,674 y 0,747). Parte es ruido de etiqueta de RoCoLe ([[Ajustes a la Fase 1]]).

## Grad-CAM: ¿mira la lesión? ([[@selvaraju2017gradcam]])
- Entre el **55 % y el 68 %** de la atención cae dentro de la hoja, que ocupa entre el 19 % y el 25 % del lienzo: una concentración de 2,5 a 2,9 veces.
- **Limitación que se declara:** entre el 32 % y el 45 % de la atención cae fuera de la hoja. La red no mira solo el fondo, pero tampoco solo la lesión.

## Preguntas para la sustentación
- **¿Por qué EfficientNet y no ResNet50?** Menor costo en validación (48 frente a 52), 6 veces menos parámetros y el doble de rápida: sirve para el despliegue sin conexión de la Fase 3.
- **¿Por qué ajuste fino si la teoría decía congelar?** Se probaron las dos y los datos decidieron (costo 48 frente a 78).
- **¿La cabeza «solo imagen» de la fusión no era mejor en prueba?** Sí (9 frente a 22), pero se eligió en validación, donde la CNN fue mejor ([[Registro de decisiones#D20]]).
