# Decisiones del EDA

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `resultados/eda_decisiones.csv`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Cada hallazgo del análisis exploratorio con la decisión que tomó el equipo. Ver también [[Registro de decisiones]].

| Hallazgo | Decisión |
| --- | --- |
| Clases 57/43 (sana/roya); dentro de la roya, nivel 4 con muy pocas fotos | Partición estratificada por clase; recall reportado por nivel de severidad; sin pos_weight porque el desbalance binario es moderado |
| 4 fotos por planta y fotos duplicadas (SHA-256 / dHash) | Partición agrupada por planta ∪ duplicados (StratifiedGroupKFold): ninguna planta ni copia cruza subconjuntos |
| Escalas muy distintas (de ~0,01 a ~158) | StandardScaler ajustado solo con entrenamiento, después de partir |
| Sin faltantes en la tabla de rasgos | No se imputa |
| Atípicos IQR concentrados en hojas con roya avanzada (lesión extensa) | Se conservan: son biológicos, no errores; quitarlos borraría los casos más graves |
| Pares muy correlacionados (|ρ| > 0,9): 11 | Se conservan: el MLP tolera colinealidad y la Fase 1 no interpreta coeficientes |
| Clase vs día / celular / cara: ver V de Cramér | Día, celular y cara no entran como rasgos; el error se reporta por día y por cara (sección 9) |
| pct_amarillo_naranja separa las clases por sí solo | Se reporta como línea base de escalar crudo, con umbral elegido en validación |
