# Centinela del Café · Fase 2 · Comprensión y plan

**En una frase:** la Fase 2 cambia los 19 números de color por una red que mira la foto completa (CNN), suma el clima de NASA POWER leído como secuencia (LSTM/GRU) y combina ambas, midiendo con honestidad cuánto aporta cada una.

Este documento es el plan de trabajo. El cuaderno `02_centinela_fase2_multimodal.ipynb` ya lo implementa y se ejecutó el 2026-11-14; el estado y las cifras principales están en la sección 8.

## 1. Decisiones ya tomadas por el equipo

| Decisión | Detalle |
| --- | --- |
| Equipo | Jaime Andres Garcia Barros, Adrian Felipe Grateron Ramirez y Jhonatan Smith Doncel Murillo, como en la Fase 1. |
| Problema y cliente | Los mismos: alerta de roya para los técnicos de extensión. |
| Ácaro rojo | Se sigue excluyendo (167 fotos): es otra plaga. |
| Modalidad nueva | Clima diario de NASA POWER en el sitio CIIDEA–ESPAM MFL (lat −0,8342, lon −80,1772). |
| Datos de imagen | RoCoLe v2 desde el DOI. Se conservan la partición (`resultados/particion.csv`), la semilla 42 y el costo 5·FN + FP de la Fase 1, para que la comparación sea justa. |

> **Modalidad.** El equipo confirmó el 2026-11-14 que la Fase 2 se hace entre los tres integrantes (decisión D12 del vault). Como la ficha dice «Modalidad: individual» y pide un zip `Apellido_Nombre_Centinela_Fase2.zip`, conviene conservar la confirmación del docente por escrito.

## 2. Qué exige la ficha y cómo lo cumplimos

| Requisito | Situación al 2026-11-26 | Dónde |
| --- | --- | --- |
| Imagen: ≥ 500 imágenes en **≥ 3 categorías** | Cumplido: 1.393 fotos en tres clases sin ácaro (791 / 344 / 258) | Sección 3; cuaderno 02, §1–2 |
| Serie: ≥ 1.000 observaciones secuenciales | Cumplido: 16.740 días (1981–2026) | Sección 4; cuaderno 02, §3 |
| Rama A: 2 arquitecturas, extracción de rasgos frente a ajuste fino, Grad-CAM | Cumplido: ResNet50 y EfficientNet-B0, FE y FT, Grad-CAM medido | Cuaderno 02, §2 |
| Rama B: LSTM + GRU + RNN simple de contraste, evidencia del desvanecimiento | Cumplido, más persistencia y ARIMA | Cuaderno 02, §3 |
| Rama C: fusión + ablación + alineación declarada | Cumplido: ablación de cinco modelos con control del día | Cuaderno 02, §4 |
| Informe PDF ≤ 8 páginas, visualizaciones para el cliente, pesos `.pth`, bitácora | Cumplido: informe de 5 páginas, PDF para el cliente, pesos y bitácora (faltan las firmas) | `informe/`, `checkpoints/fase2/`, `bitacora_ia/` |

## 3. Rama A · Imagen (CNN)

### 3.1 Tres categorías sin usar el ácaro

**En una frase:** se separa la roya por gravedad, porque lo que más le importa al técnico es la roya que apenas empieza.

| Clase | Niveles de RoCoLe | Fotos | En prueba |
| --- | --- | --- | --- |
| Sana | healthy | 791 | 97 |
| Roya leve | nivel 1 | 344 | 43 |
| Roya moderada a severa | niveles 2, 3 y 4 | 258 | 46 |

- Cumple la regla de 3 o más categorías sin incluir el ácaro rojo.
- La alerta binaria de la Fase 1 sigue saliendo de la misma red: P(roya) = P(leve) + P(moderada a severa). Así se compara con el MLP y con la regla de color con el mismo umbral por costo, elegido en validación.
- Ataca la meta que dejó la Fase 1: el *recall* del nivel 1 (hoy 0,88).
- Alternativa descartada: cinco clases (0 a 4). El nivel 4 tiene 30 fotos en total y 4 en prueba, demasiado pocas para medirlo.
- Salvedad que se declara: 15 pares de fotos duplicadas tienen distinto nivel de roya (ruido de etiqueta del propio RoCoLe; ver `ajustes_fase1.md`).

### 3.2 Arquitecturas que recomiendo comparar

| | ResNet50 | EfficientNet-B0 |
| --- | --- | --- |
| Parámetros (torchvision) | ≈ 25,6 M | ≈ 5,3 M |
| Por qué | Es la referencia del curso y del ejemplo del tulipán; tiene conexiones residuales. | Es casi 5 veces más liviana con exactitud parecida en ImageNet, y prepara la Fase 3 (despliegue sin conexión en el celular del técnico). |

La ficha también admite VGG16, pero es mucho más pesada (unos 138 M de parámetros) sin ventaja para este caso.

**Estrategia:** primero la extracción de rasgos (red congelada con una cabeza nueva) y luego el ajuste fino del último bloque con una tasa de aprendizaje baja. Hay unas 1.000 fotos de entrenamiento y son fotos naturales, parecidas a ImageNet, así que la teoría favorece congelar. Se verifica con datos, como pide la rúbrica.

### 3.3 Detalles que importan en RoCoLe

- **Recorte con el polígono de la hoja**, como en la Fase 1, para que la red no aprenda del fondo. Grad-CAM verificará que mira las pústulas.
- **Sin rotar por EXIF:** los polígonos están en píxeles sin rotar (bitácora, entrada 17).
- **Aumento de datos sin tocar el tono.** Volteos, rotaciones y un poco de brillo y contraste, pero no cambios de tono ni de saturación: el color amarillo-naranja de la pústula es justo la señal. Cambiarlo borraría lo que se quiere aprender.
- **Resolución.** Las pústulas del nivel 1 son pequeñas. Se empieza con 224 px y, si Grad-CAM o el *recall* del nivel 1 lo piden, se prueba con 384 px.
- **Desbalance.** Se usan pesos por clase en la pérdida y se reporta el *recall* de cada clase.
- **Cómputo.** Se planeó la GPU T4 de Colab; la ejecución del 2026-11-14 corrió completa en CPU, con puntos de control en `checkpoints/fase2/`.
- **Línea base a superar:** la regla de color (costo 35 en prueba) y el MLP (costo 61).

## 4. Rama B · Clima (LSTM / GRU)

### 4.1 ¿Cuántos años de clima hacen falta?

**En una frase:** no hacen falta décadas. La ficha pide al menos 1.000 días seguidos, y unos 3 años y medio bastan.

- **Propuesta mínima:** del 2016-01-01 al 2019-05-02, que son 1.218 días. Con ventanas de 14 días quedan 1.204 secuencias.
- Se descarga con la misma consulta de la API de NASA POWER que ya usan `descargar_datos.py` y el cuaderno 00; solo cambian las fechas de inicio y fin.
- **Decidido (D17):** se usó la serie de 1981 a 2026 (16.740 días, parámetro `ANIO_INICIO` del cuaderno 02). Más años cuestan lo mismo de descargar y dan más ventanas de entrenamiento.

### 4.2 Qué aprende la rama B

La ficha evalúa esta rama con RMSE, MAE y MAPE, así que es un **pronóstico**: con los 14 días previos se predice la variable del día siguiente.

- **Variable objetivo recomendada:** la humedad relativa media (RH2M). Es la que la Propuesta ya liga al brote («humedad media de los 14 días previos»).
- **La lluvia no sirve como objetivo:** tiene muchos días en cero y el MAPE se vuelve infinito.
- **Entradas:** T2M, RH2M y PRECTOTCORR de cada día. Opcionalmente se agrega el día del año (seno y coseno) como variable exógena.
- **Partición en orden temporal:** entrenamiento, luego validación y luego prueba, sin mezclar. El escalador se ajusta solo con entrenamiento.
- **Celdas:** LSTM y GRU obligatorias, más una RNN simple de contraste, con hiperparámetros comparables (estado oculto de 64, tasa de aprendizaje de 0,001, lote de 32, parada temprana).
- **Desvanecimiento del gradiente:** se mide la norma del gradiente por paso con una ventana larga (por ejemplo, 45 o 60 días), como en el ejemplo del curso.
- **Comparación clásica que pide la ficha:** persistencia («mañana igual que hoy») y ARIMA.

## 5. Rama C · Fusión: el punto delicado

**En una frase:** todas las hojas fotografiadas el mismo día tienen el mismo clima, así que el clima no puede decir qué hoja tiene roya. Hay que diseñar la fusión sabiendo eso.

Las 1.393 fotos caen en solo 5 días, y el 76 % se tomó el 10 y el 11 de abril de 2019. El vector del clima (z_seq) tomará entonces solo 5 valores distintos y funcionará como una etiqueta del día. La ficha llama a esto fuga de datos si no se advierte. Además, la severidad sí cambia entre días, aunque la proporción con roya no (χ² = 7,9, p = 0,095).

**Decidido por el equipo el 2026-11-14: Opción 1.** Las dos opciones que se evaluaron:

| | Opción 1 · Fusión por hoja con ablación honesta (recomendada) | Opción 2 · Objetivo de prioridad, como en el tulipán |
| --- | --- | --- |
| Qué predice | Roya en la hoja (tres clases y alerta binaria). | «Visita prioritaria» = hoja con roya **y** clima pronosticado favorable al brote. |
| Clave | (sitio, día de toma): z_seq de los 14 días previos a la fecha EXIF de cada foto. | (hoja → roya) × (día → clima favorable). |
| Qué se espera | La fusión no supera a la CNN sola. Es un resultado negativo válido que la ficha valora explícitamente. | La fusión supera a las ramas solas por construcción. |
| Control de fuga | Se compara con un modelo que recibe solo el número del día en vez del clima. Si rinden igual, z_seq solo actúa como etiqueta del día, y eso se declara. | La etiqueta es un *proxy*: hay que definir «clima favorable» con un umbral sacado de literatura citada, no inventado. |
| Riesgo | Ninguno, si se declara bien. | Que el docente vea la etiqueta como circular, porque se fabrica con las mismas entradas. |

**Recomendación:** la Opción 1 como núcleo, con la ablación (solo imagen / solo clima / fusionado) y el control del día. La rúbrica del criterio 3 (30 %) premia en el nivel Estratégico el «análisis honesto del aporte de cada modalidad, incluso resultados negativos». La Opción 2 puede ir como extensión si sobra tiempo.

**Mensaje para el cliente (borrador):** la foto dice *qué hoja* revisar; el clima dice *cuándo* el riesgo sube en la finca. Con datos de un solo sitio y cinco días no se puede probar que el clima mejore el diagnóstico de una hoja, pero sí sirve como aviso de campaña. Mostrarlo exige fotos de más fechas y de más fincas, que es lo que se recomienda recolectar.

## 6. Orden de trabajo (estado al 2026-11-26)

1. ~~Confirmar las decisiones y la modalidad del equipo~~ Hecho: D12, D13, D15 y D17 del registro de decisiones.
2. ~~Ejecutar de nuevo el cuaderno 01 con los ajustes y subirlo~~ Hecho (PR #8).
3. ~~Descargar la serie ampliada de NASA POWER~~ Hecho: 1981–2026, SHA-256 en `resultados/fase2/resultados_fase2.json`.
4. ~~Ramas A y B~~ Hecho en el cuaderno 02 (en CPU).
5. ~~Rama C~~ Hecho: resultado negativo declarado.
6. Informe, figuras para el cliente y pesos: hechos. **Falta:** revisar la redacción (bitácora, entrada 11) y firmar la bitácora.

## 7. Preguntas abiertas para el equipo

- ¿La Propuesta de Datos está aprobada o pendiente? Hoy el repositorio dice las dos cosas.
- El repositorio es privado, pero el anexo C de la Propuesta dice que es público: compartirlo con el docente o corregir esa línea.
- Resueltas: equipo de tres (D12), tres clases (D15), fusión con la Opción 1 (D13) y clima desde 1981 (D17).

## 8. Estado y resultados (ejecución del 2026-11-14)

Las cifras salen de `resultados/fase2/resultados_fase2.json`. El cuaderno corrió en CPU con la semilla 42.

| Rama | Resultado principal |
| --- | --- |
| A · CNN | EfficientNet-B0 con ajuste fino, elegida por costo en validación (48). En prueba: costo 22 (1 escapada, 17 falsas alarmas), frente a 61 del MLP y 35 de la regla de color. Nivel 1: 42 de 43 hojas detectadas. |
| B · Clima | GRU elegida (RMSE de validación 2,204 frente a 2,215 de la LSTM). En prueba supera a ARIMA(2,0,2) y a la persistencia. La RNN simple muestra el desvanecimiento del gradiente. |
| C · Fusión | Resultado negativo: la fusión no supera a la imagen sola, y el clima rinde igual que el día de toma en *one-hot*. Con cinco días de fotos, el clima funciona como etiqueta del día. |

Entregables generados:

- `informe/Informe_Fase2.pdf` (`python informe/generar_informe_fase2.py`).
- `informe/Visualizaciones_Cliente_Fase2.pdf` (`python informe/generar_visual_cliente_fase2.py`, que debe correr primero porque crea dos figuras).
- Pesos en `checkpoints/fase2/`: `cnn_final.pth`, `rnn_final.pth` y `fusion_final.pth`.
- Bitácora en `bitacora_ia/bitacora-ia-fase2.md`, con la auditoría de la entrada 9.

La primera versión del cuaderno, descartada, se conserva en `fase2/v1_descartado/` como evidencia de la auditoría.

