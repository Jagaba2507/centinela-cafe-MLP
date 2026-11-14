# Rama C · Fusión

**En una frase:** se combinan lo que ve la CNN y lo que recuerda la red de clima, y se mide con honestidad si el clima ayuda a diagnosticar una hoja.

Volver a [[Plan de la Fase 2]] · rúbrica: criterio 3 (30 %) · decisión [[Registro de decisiones#D13]]

## Decisión del equipo (2026-11-14): Opción 1
- **Qué predice:** roya en la hoja (tres clases y alerta binaria).
- **Clave:** (sitio, día de toma). z_seq es el embedding de los 14 días previos a la fecha EXIF ([[Clave de alineación]]).
- **Fusión tardía:** [z_img ‖ z_seq] → cabeza densa ([[@baltrusaitis2019multimodal]]).
- **Ablación:** solo imagen / solo clima / fusionado.
- **Control de fuga:** un modelo con solo el día de toma (codificado como categoría) en lugar del clima. Si rinde igual que el clima, z_seq solo actúa como etiqueta del día, y eso se declara.
- **Resultado esperado:** la fusión no supera a la CNN sola. Es un resultado negativo válido: la ficha dice que un resultado negativo bien analizado vale más que una mejora inventada.

## Por qué no la Opción 2 (prioridad «tipo tulipán»)
Exigía definir el «clima favorable a la roya» con un umbral de literatura, y la etiqueta se fabricaría con las mismas entradas del modelo, lo que podría verse como circular. Queda como extensión si sobra tiempo.

## Mensaje para el cliente (borrador)
La foto dice qué hoja revisar; el clima dice cuándo sube el riesgo en la finca. Con un solo sitio y cinco días no se puede probar que el clima mejore el diagnóstico de una hoja, pero sirve como aviso de campaña. Para probarlo hacen falta fotos de más fechas y de más fincas.
