# Figura 1 · discusión

**En una frase:** la figura muestra que solo los rasgos que miden manchas separan las hojas sanas de las que tienen roya, y que las hojas de nivel 1 se confunden con las sanas. Por eso la Fase 2 necesita una CNN.

Volver a [[00 Inicio]] · cifras exactas en [[Figura 1 · cifras]] · código en `src/figuras.py` (función `figura_eda`)

![[resultados/figuras/eda_distribuciones.png]]

## Por qué se rehízo
El docente observó que la figura anterior (19 diagramas de caja, uno por rasgo) no aportaba al proyecto y que no la sustentamos bien. Tenía razón:
- Mostraba 19 paneles con escalas distintas y sin un mensaje.
- `pct_amarillo_naranja` tiene 43 % de ceros en las sanas y una cola larga, así que su caja se veía aplastada contra cero justo en la variable más importante.
- No respondía ninguna pregunta ni respaldaba ninguna decisión.

La nueva figura responde dos preguntas, una por panel.

## Panel A · ¿Qué rasgos separan sana de roya?
- **Qué se grafica:** para cada rasgo, d = (media con roya − media sana) / DE, con un intervalo al 95 % por *bootstrap* que remuestrea **plantas completas**, porque las 4 fotos de una planta no son independientes ([[Registro de decisiones#D05]]). Las líneas verticales marcan los umbrales convencionales de 0,2, 0,5 y 0,8 ([[@cohen1988statistical]]).
- **Qué se ve:** solo `pct_amarillo_naranja` (≈ 0,66) y `H_std` (≈ 0,61) tienen un efecto mediano; `pct_marron` queda cerca (≈ 0,47). Diez de los 19 rasgos tienen |d| < 0,2.
- **Qué significa:** la roya no cambia el color promedio de la hoja (R, B y H medios casi no se mueven); lo que cambia es que aparecen manchas y el tono se vuelve más variable.
- **Decisiones que respalda:**
  1. Usar `pct_amarillo_naranja` como línea base de escalar crudo (cuaderno 01, sección 4.1).
  2. Explicar por qué el MLP no supera a esa variable sola (sección 8.1): los demás rasgos casi no aportan información nueva.
  3. Conservar los rasgos redundantes, porque el MLP no interpreta coeficientes ([[Decisiones del EDA]]).

## Panel B · ¿Por qué se escapan las hojas de nivel 1?
- **Qué se grafica:** `pct_amarillo_naranja` (en % de la hoja y escala logarítmica) por nivel de severidad, con cada hoja como un punto.
- **Qué se ve:** la señal crece de forma ordenada con la severidad. En el nivel 1 la mancha ocupa una mediana del **0,26 % de la hoja**, y el **45 %** de esas hojas no supera la línea que deja debajo al 90 % de las sanas.
- **Qué significa:** las hojas de nivel 1 y las sanas «manchadas» se mezclan. Eso explica el *recall* más bajo en el nivel 1 (0,88) y buena parte de las 31 falsas alarmas en prueba ([[Resultados de la Fase 1]]).
- **Hipótesis (no probada):** los píxeles amarillos de algunas hojas sanas podrían venir de reflejos o envejecimiento de la hoja. Se puede revisar en la galería de errores.
- **Decisión para la Fase 2:** un promedio sobre toda la hoja diluye una lesión que ocupa una fracción mínima de ella. La CNN debe **localizar** la pústula, y Grad-CAM debe mostrar que mira esas manchas ([[Rama A · CNN]], [[@selvaraju2017gradcam]]).

## Cómo defenderla en 30 segundos (sustentación)
> «Esta figura justifica dos decisiones. A la izquierda: de 19 rasgos, solo los que miden manchas separan sanas de roya, y por eso una sola variable, la proporción de píxeles color pústula, rinde tanto como el MLP. A la derecha: esa señal crece con la severidad, pero casi la mitad de las hojas de nivel 1 no se distingue de las sanas, porque la lesión ocupa un cuarto de punto porcentual de la hoja. Un promedio la diluye; por eso la Fase 2 usa una CNN que la localiza.»

## Preguntas que podría hacer el docente
- **¿Por qué d y no una prueba de hipótesis?** Con 1.393 hojas casi cualquier diferencia es «significativa»; d dice *cuánto* separa cada rasgo, que es lo que importa para decidir.
- **¿Por qué el bootstrap por planta?** Las 4 fotos de una planta comparten genética y condiciones. Remuestrear fotos sueltas daría intervalos demasiado estrechos.
- **¿Es la d de Cohen?** Casi: se divide por la DE de todas las hojas, la misma definición del cuaderno, y no por la DE combinada. Con dos clases eso subestima un poco el efecto, así que la conclusión es conservadora.
- **¿Por qué escala logarítmica?** La variable va de 0 a más del 10 % de la hoja. En escala lineal, las sanas y el nivel 1 quedan aplastados contra cero, que es justo donde está la discusión.
