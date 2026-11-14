# Resultados de la Fase 1

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `resultados/resultados.json`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Ejecución del cuaderno: 2026-11-14T16:43:49 · semilla 42 · torch 2.15.0+cpu · volver a [[00 Inicio]]

## Datos

- Fotos: 1560 totales, 167 con ácaro rojo excluidas, 1393 en el modelo (791 sanas, 602 con roya).
- 390 plantas, 348 grupos (planta ∪ duplicados), 5 días de toma, 4 celulares.
- Duplicados: 134 fotos con SHA-256 repetido, 75 pares casi duplicados. Ver [[Ajustes a la Fase 1]].

## Partición

| Subconjunto | Fotos | Plantas | Proporción de roya |
| --- | --- | --- | --- |
| entrenamiento | 1008 | 286 | 0,424 |
| prueba | 186 | 49 | 0,478 |
| validacion | 199 | 55 | 0,432 |

## Corridas

| Corrida | Ocultas | Dropout | L2 | N entren. | Época mín. val | Pérdida mín. val | AUC val |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R0_base | (16, 8) | 0.0 | 0.0 | 1008 | 19 | 0,5564 | 0,806 |
| C_8x4 | (8, 4) | 0.2 | 0.0 | 1008 | 41 | 0,5639 | 0,816 |
| C_16x8 | (16, 8) | 0.2 | 0.0 | 1008 | 38 | 0,5447 | 0,868 |
| C_64x32 | (64, 32) | 0.2 | 0.0 | 1008 | 19 | 0,5304 | 0,861 |
| R1_sobreajuste | (256, 128) | 0.0 | 0.0 | 202 | 6 | 0,5618 | 0,811 |
| R2_dropout | (256, 128) | 0.5 | 0.0 | 202 | 10 | 0,5635 | 0,815 |
| R3_red_pequena | (16, 8) | 0.0 | 0.0 | 202 | 67 | 0,5469 | 0,817 |
| R4_L2_dropout | (256, 128) | 0.3 | 0.001 | 202 | 8 | 0,5603 | 0,818 |

**Modelo final:** C_16x8. Se eligió C_16x8 (16, 8) (465 parámetros) porque no hay empate práctico y es el de menor costo de errores en validación. C_64x32 tuvo la menor pérdida (0.5304 frente a 0.5447) pero un costo de errores de 82 frente a 77 y 3393 parámetros frente a 465: se prioriza el costo para el cliente y la red más simple.

**Umbral:** 0.22 elegido en validación con costo 5·FN + 1·FP (costo en validación 77; con 0,5 sería 197).

## Prueba (evaluada una sola vez)

| Modelo | Exactitud | AUC | Recall roya | Precisión roya | VP | FN | FP | VN | Costo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MLP C_16x8 (u=0.22) | 0,801 | 0,937 | 0,933 | 0,728 | 83 | 6 | 31 | 66 | 61 |
| MLP C_16x8 (u=0,50, referencia) | 0,855 | 0,937 | 0,708 | 0,984 | 63 | 26 | 1 | 96 | 131 |
| Escalar crudo pct_amarillo_naranja (u=0.0001) | 0,855 | 0,958 | 0,978 | 0,777 | 87 | 2 | 25 | 72 | 35 |
| Clase mayoritaria (sana) | 0,522 | 0,500 | 0,000 | 0,000 | 0 | 89 | 0 | 97 | 445 |

> En validación el MLP y el escalar empatan en la práctica (costo 77 frente a 74; AUC 0.868 frente a 0.862). En prueba el costo fue 61 para el MLP y 35 para el escalar.

## Recall por severidad (prueba)

| Grupo | Fotos | Detectadas | Recall o tasa de alerta |
| --- | --- | --- | --- |
| sana (tasa de FP) | 97 | 31 | 0,320 |
| roya nivel 1 (recall) | 43 | 38 | 0,884 |
| roya nivel 2 (recall) | 24 | 23 | 0,958 |
| roya nivel 3 (recall) | 18 | 18 | 1,000 |
| roya nivel 4 (recall) | 4 | 4 | 1,000 |

## Auditoría de la IA (con métrica)

| Versión | AUC val | Recall roya val | Costo val |
| --- | --- | --- | --- |
| recomendacion_lab_sin_signo | 0,823 | 0,872 | 92 |
| corregida_lab_int8 | 0,868 | 0,942 | 77 |
