# Rama C · Fusión

**En una frase:** se combinó lo que ve la CNN con lo que recuerda la red de clima, y se mostró con honestidad que, con fotos de solo cinco días, el clima no ayuda a diagnosticar una hoja: funciona como una etiqueta del día.

Volver a [[Plan de la Fase 2]] · rúbrica: criterio 3 (30 %) · decisiones [[Registro de decisiones#D13]] y D19 · cifras en [[Resultados de la Fase 2]] · código en [[Cuaderno 02 · Fase 2 multimodal]] (§4)

## Diseño (Opción 1)
- **Qué predice:** roya en la hoja (tres clases y alerta binaria).
- **Clave:** (sitio, día de toma). z_seq es el embedding de los 14 días que terminan **la víspera** de la toma, para no usar clima posterior a la foto ([[Clave de alineación]]).
- **Fusión tardía por etapas:** embeddings congelados de la CNN y de la GRU, una proyección pequeña por rama y una cabeza densa ([[@baltrusaitis2019multimodal]]).
- **Control de fuga:** un modelo que recibe el día de toma en *one-hot* en lugar del clima.

## Ablación
| Modelo | Costo validación | AUC roya prueba | Costo prueba |
| --- | --- | --- | --- |
| Solo imagen | 56 | 0,994 | 9 |
| Solo clima | 113 | 0,514 | 97 |
| Fusión imagen + clima | 50 | 0,994 | 12 |
| Solo día (*one-hot*) | 113 | 0,514 | 97 |
| Control: imagen + día | 51 | 0,992 | 12 |

## Lectura
- «Solo clima» queda en el azar (AUC 0,514) y rinde **exactamente igual** que «solo día»: con cinco días de fotos, el vector del clima solo toma cinco valores.
- La fusión no supera a «solo imagen» en prueba (12 frente a 9), y el control imagen + día queda a la par de la fusión.
- El atajo existe: la clase depende del día (χ² = 25,57; gl = 8; p = 0,0012). Lo que la cabeza aprende del clima es a reconocer el día, algo que no se repetirá en otra finca.
- **Advertencia de método:** la cabeza «solo imagen» tiene menor costo en prueba (9) que la CNN final (22), pero la elección se hizo en validación, donde la CNN fue mejor ([[Registro de decisiones#D20]]).

## Mensaje para el cliente
La foto dice **qué hoja** revisar; el clima dice **cuándo** sube el riesgo en la finca. Con un solo sitio y cinco días no se puede demostrar que el clima mejore el diagnóstico de una hoja. Para probarlo hacen falta fotos de más fechas y de más fincas.

## Por qué no la Opción 2 (prioridad «tipo tulipán»)
Exigía definir el «clima favorable a la roya» con un umbral de literatura, y la etiqueta se fabricaría con las mismas entradas del modelo, lo que podría verse como circular. La v1 descartada del cuaderno la incluía ([[Bitácoras de IA]], entrada 9).
