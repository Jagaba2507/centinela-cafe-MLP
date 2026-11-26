# Rama B · LSTM y GRU (clima)

**En una frase:** una red recurrente lee los últimos 14 días de clima y pronostica la humedad de mañana; la GRU gana por poco y las tres redes superan a ARIMA y a la persistencia.

Volver a [[Plan de la Fase 2]] · rúbrica: criterio 2 (20 %) · cifras completas en [[Resultados de la Fase 2]] · código en [[Cuaderno 02 · Fase 2 multimodal]] (§3)

## Qué se hizo (decisiones [[Registro de decisiones#D17]] y D18)
- **Serie NASA POWER** ([[@nasa2026power]]) de 1981 a 2026: 16.740 días, sin faltantes. Cumple con creces el mínimo de 1.000 observaciones.
- **Partición en orden temporal:** entrenamiento 1981–2012, validación 2012–2018, prueba 2019–2026 (contiene los días de las fotos, que la red nunca vio).
- **Objetivo:** RH2M de mañana a partir de T2M, RH2M y PRECTOTCORR de los 14 días previos.
- **Celdas:** RNN simple de contraste, LSTM ([[@hochreiter1997long]]) y GRU ([[@cho2014learning]]), con 64 unidades y tres semillas.
- **Líneas base clásicas:** persistencia («mañana igual que hoy») y ARIMA(2,0,2) elegido por AIC ([[@box2016time]]).

## Bitácora de experimentos
| Fecha | Modelo | Ventana | RMSE validación | RMSE prueba | Decisión |
| --- | --- | --- | --- | --- | --- |
| 2026-11-14 | Persistencia | — | 2,558 | 2,684 | Línea base |
| 2026-11-14 | ARIMA(2,0,2) | — | 2,415 | 2,535 | Línea base |
| 2026-11-14 | RNN simple | 14 | 2,250 | 2,377 | Contraste |
| 2026-11-14 | LSTM | 14 | 2,215 | 2,335 | Segunda |
| 2026-11-14 | **GRU** | **14** | **2,204** | **2,320** | **Elegida** |
| 2026-11-14 | GRU | 7 / 30 | — | 2,337 / 2,320 | La ventana no cambia la conclusión |

Las redes van con la media de tres semillas; RMSE en puntos de humedad relativa.

## Desvanecimiento del gradiente (ventana de 60 días)
Fracción del gradiente del último día que llega al día más antiguo:

| RNN simple | LSTM | GRU |
| --- | --- | --- |
| 2,7 × 10⁻¹⁰ | 2,2 × 10⁻⁵ | 3,9 × 10⁻³ |

Las compuertas dejan pasar entre 5 y 7 órdenes de magnitud más señal al pasado lejano. Con ventanas cortas la RNN simple compite; su desventaja aparece al alargar la secuencia.

## Preguntas para la sustentación
- **¿Por qué GRU y no LSTM?** RMSE de validación algo menor (2,204 frente a 2,215, diferencia mayor que la variación entre semillas) y un 25 % menos de parámetros (13.697 frente a 18.241).
- **¿Por qué no ARIMA?** Modela una sola variable con relaciones lineales; la red usa a la vez temperatura, lluvia y humedad. En prueba, ARIMA queda en 2,535 frente a 2,320 de la GRU.
- **¿Por qué 14 días?** La autocorrelación parcial es clara hasta el rezago 4 y casi nula desde el 8; con 7 o 30 días el resultado casi no cambia.
