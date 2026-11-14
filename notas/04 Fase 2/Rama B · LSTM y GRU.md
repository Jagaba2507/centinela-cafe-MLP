# Rama B · LSTM y GRU (clima)

**En una frase:** una red recurrente lee los últimos 14 días de clima y pronostica la humedad del día siguiente.

Volver a [[Plan de la Fase 2]] · rúbrica: criterio 2 (20 %)

## Requisitos de la ficha
- 1.000 observaciones secuenciales o más. Propuesta mínima: del 2016-01-01 al 2019-05-02, que son 1.218 días y 1.204 ventanas de 14 días ([[Datos y fuentes]]).
- LSTM y GRU obligatorias ([[@hochreiter1997long]], [[@cho2014learning]]), más una RNN simple de contraste.
- Evidencia del desvanecimiento del gradiente: norma del gradiente por paso con una ventana larga.
- Métricas RMSE, MAE y MAPE, y comparación con persistencia y ARIMA.

## Propuesta
- Objetivo: RH2M del día siguiente. La lluvia no sirve, porque tiene muchos ceros y vuelve infinito el MAPE.
- Partición en orden temporal; el escalador se ajusta solo con entrenamiento.
- Estado oculto de 64, tasa de aprendizaje de 0,001, lote de 32 y parada temprana.

## Bitácora de experimentos
| Fecha | Celda | Ventana | RMSE val | Decisión |
| --- | --- | --- | --- | --- |
| | | | | |
