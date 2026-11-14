# Guion de presentación · Centinela del Café · Fase 1

Guion para presentar `presentacion_fase1.html` (sustentación de unos **15 a 18 minutos**). Sigue el orden de la página, de arriba hacia abajo. Cada bloque indica **qué mostrar en pantalla**, **qué decir** y, cuando aplica, **preguntas probables del docente** con la respuesta preparada.

Reparto entre los tres integrantes (cada uno habla unos 5 a 6 minutos):

| Bloque | Tema | Quién | Tiempo |
| --- | --- | --- | --- |
| 1–2 | Apertura, problema, cliente y fases | Andres | 2 min |
| 3–4 | Datos, propuesta y preparación (Pasos 0 y 1) | Adrian | 4 min |
| 5–6 | Arquitectura y entrenamiento (Pasos 2 y 3) | Jhonatan | 3 min |
| 7 | Sobreajuste y regularización (Paso 4) | Andres | 2,5 min |
| 8 | Evaluación, umbral y hallazgo clave (Paso 5) | Adrian | 2,5 min |
| 9 | Ética y subgrupos (Paso 5) | Andres | 1 min |
| 10–11 | Uso de IA, entrega y cierre | Jhonatan | 2,5 min |

Totales aproximados: **Andres 5,5 min · Adrian 6,5 min · Jhonatan 5,5 min**. En cada cambio de turno, quien termina presenta al siguiente («Ahora Adrian les explica los datos»).

> Regla de oro para toda la exposición: **cada cifra que digamos está en `resultados/resultados.json`**, que escribe el cuaderno. Si el docente pregunta «¿de dónde sale ese número?», la respuesta siempre es: «de la ejecución del cuaderno del 7 de noviembre, semilla 42, y queda guardado en `resultados.json`».

---

## 1. Apertura (cabecera de la página)

**Presenta: Andres**

**En pantalla:** título, los cinco indicadores (0,933 · 0,937 · 6/31 · 0,22 · (16, 8)).

**Decir:**

> «Buenos días. Somos Andres, Adrian y Jhonatan, y presentamos la Fase 1 del Proyecto Centinela del Café: un sistema de alerta temprana de roya, *Hemileia vastatrix*, en hojas de café robusta.
>
> En esta fase la pregunta es una sola y binaria: **¿esta hoja tiene roya?** Para responderla, un perceptrón multicapa lee 19 rasgos numéricos de color y textura extraídos de cada foto.
>
> Les adelanto los resultados en prueba, que es un conjunto de plantas que el modelo nunca vio: detectamos el **93,3 % de las hojas con roya** (recall 0,933), con un **AUC de 0,937**. En las 186 fotos de prueba se nos escaparon **6 hojas con roya** y dimos **31 falsas alarmas**. Eso lo logramos con una red de **dos capas ocultas de 16 y 8 neuronas, 465 parámetros**, y un **umbral de 0,22** en vez del 0,5 por defecto. Durante la presentación explicamos por qué cada una de esas cifras es una decisión y no un accidente.»

**Si preguntan por qué empezar por el recall:** porque el cliente pierde cosecha cuando la roya pasa inadvertida; el recall de roya es la métrica que mide exactamente ese error.

---

## 2. El proyecto: cliente y tres fases

**Presenta: Andres**

**En pantalla:** sección «Un sistema que crece en tres fases», las tres tarjetas y la tubería.

**Decir:**

> «El cliente son los **técnicos de extensión rural** que acompañan a pequeños productores de robusta. Ellos no pueden revisar cada planta; necesitan saber **qué hojas revisar primero**. Para ellos los errores no pesan igual: una roya detectada tarde es cosecha perdida; una falsa alarma es una visita o un fungicida innecesario. Esa asimetría va a guiar todas nuestras decisiones.
>
> El problema y el cliente se mantienen en las tres fases; lo que cambia es **cómo mira el sistema el dato**:
> - **Fase 1, ahora:** la foto se convierte en un vector tabular y un MLP entrenado desde cero predice sí/no. Es la **línea base**.
> - **Fase 2:** una CNN lee la foto cruda, una LSTM o GRU lee el clima diario de NASA POWER previo a la toma, y se fusionan.
> - **Fase 3:** despliegue en campo, con GPU, precisión mixta y uso sin conexión.»

**Recorrer la tubería (señalar cada caja):**

> «La tubería de esta fase es: **foto → máscara de la hoja** con el polígono de Labelbox, para usar solo píxeles de hoja → **19 rasgos** de RGB, HSV, lesión, CIELAB y textura → **escalado** ajustado solo con entrenamiento → **MLP** que devuelve un logit → **umbral** elegido minimizando 5·FN + FP en validación → **alerta**, que significa una visita de verificación, no una fumigación automática.»

**Datos del dataset (tarjetas):** RoCoLe v2, 1.560 fotos, 390 plantas con 4 fotos cada una, 791 sanas y 602 con roya, 167 con ácaro rojo excluidas, 5 días de toma.

---

## 3. Paso 0 · Propuesta de datos (la compuerta)

**Presenta: Adrian**

**En pantalla:** ficha «0 · Propuesta de Datos».

**Decir:**

> «Antes de entrenar nada, el curso exige una Propuesta de Datos aprobada. Usamos **RoCoLe v2 descargado desde su DOI en Mendeley**, no el espejo de Kaggle: verificamos que el de Kaggle pesa unos 406 MB frente a 2.245 MB del original y trae las fotos redimensionadas. La segunda modalidad es el clima diario de **NASA POWER**, que reservamos para la Fase 2.
>
> La clave de alineación es **(sitio, día EXIF)**: las 1.560 fotos traen fecha de toma en los metadatos, y lo demostramos con diez filas reales en `00_prueba_acoplamiento.ipynb`.»

**Decisiones a explicar:**

1. **Roya sí/no agrupando los niveles 1 a 4.** «El error más caro es omitir el nivel 1, porque es cuando el brote todavía se puede contener. Si separáramos niveles, el nivel 4 tendría muy pocas fotos. La severidad vuelve como objetivo en la Fase 2.»
2. **Excluir las 167 hojas con ácaro rojo.** «Es otra plaga. Meterla como "afectada" mezclaría dos señales distintas y confundiría la alerta de roya. Mantenemos el objetivo que propusimos.»

**Estado honesto:** «La propuesta está **esperando aprobación del docente**; es condición de admisibilidad y es lo único pendiente.»

---

## 4. Paso 1 · Preparación del entorno y de los datos

**Presenta: Adrian**

**En pantalla:** ficha «1 · Datos» con sus seis indicadores y la lista de decisiones.

**Decir:**

> «Aquí convertimos cada foto en 19 números y, sobre todo, **cuidamos que la evaluación sea honesta**.»

**Cifras:** 1.393 fotos en el modelo; 134 fotos con huella SHA-256 repetida; 75 pares de copias, **todos entre plantas distintas**; 348 grupos; partición 1.008 / 199 / 186; 0 % faltantes.

**Decisiones (este es el bloque más importante para la rúbrica de EDA):**

- **Recortar la hoja con su polígono.** «Sin máscara, el suelo y las hojas vecinas dominan los promedios de color, y el modelo aprendería el fondo.»
- **No aplicar la rotación EXIF.** «Lo comprobamos superponiendo el polígono: las coordenadas corresponden a los píxeles sin rotar. Rotar habría desalineado la máscara.»
- **Partición agrupada por planta ∪ copias.** «Este es el punto clave. Cada planta tiene 4 fotos, y además encontramos 75 pares de fotos idénticas registradas como plantas distintas. Si partíamos al azar por foto, la misma hoja quedaba en entrenamiento y en prueba, y el modelo se evaluaría sobre algo que ya memorizó. Unimos planta y copias en un mismo grupo —de 390 plantas quedan 348 grupos— y usamos `StratifiedGroupKFold`: estratificado para mantener la proporción de roya (~43 % en los tres conjuntos) y agrupado para que **ningún grupo cruce subconjuntos**.»
- **Estandarizar solo con entrenamiento.** «Las escalas van de centésimas hasta ~158. Ajustar el `StandardScaler` con todos los datos filtraría la media y la varianza de la prueba.»
- **Conservar atípicos y rasgos correlacionados.** «Los atípicos por IQR son hojas con roya avanzada: son biología, no errores; quitarlos borraría justamente los casos graves. Hay 11 pares con |ρ| > 0,9, pero un MLP tolera la colinealidad y en esta fase no interpretamos coeficientes.»
- **Día, celular y cara fuera del modelo.** «Su asociación con la clase es débil (V de Cramér 0,075, 0,083 y 0,019), pero aun así no los usamos como rasgos, para que el modelo no aprenda **qué cámara tomó la foto** en lugar de qué tiene la hoja. Los usamos para auditar el error.»
- **Sin `pos_weight`.** «El desbalance binario es moderado (57/43); el costo asimétrico lo manejamos con el umbral, no con la pérdida.»

**Dato del EDA que anticipa el final:** «El rasgo que más separa las clases es `pct_amarillo_naranja`, la proporción de píxeles color pústula (d de Cohen 0,66). Por eso lo comprometimos desde el principio como **línea base de escalar crudo**. Guárdenlo, porque vuelve en los resultados.»

---

## 5. Paso 2 · Arquitectura del MLP

**Presenta: Jhonatan**

**En pantalla:** ficha «2 · Modelo» y la tabla de tres candidatos.

**Decir:**

> «El modelo es una clase de PyTorch con bloques `Linear → ReLU → Dropout`, y un `assert` que **exige al menos dos capas ocultas**, como pide el enunciado. La salida es `Linear(k, 1)`: **un solo logit, sin sigmoide dentro del modelo**. Entrenamos con `BCEWithLogitsLoss` y aplicamos `torch.sigmoid` solo al evaluar.»

**Por qué ReLU (argumento propio sobre nuestros datos):**

> «Sin no linealidad, apilar capas equivale a una sola transformación lineal. Y nuestro problema no es lineal: una hoja de **nivel 1** tiene poca lesión pero más contraste; una de **nivel 4** tiene mucha lesión y menos verde. Separar ambas de una hoja sana exige una frontera curva. ReLU además es barata y no satura en el lado positivo.»

**Por qué logit + `BCEWithLogitsLoss`:** «Combina sigmoide y entropía cruzada con el truco log-sum-exp, que es numéricamente estable, y evita la **doble sigmoide**, que aplasta las probabilidades y deja las curvas inservibles. La etiqueta es flotante con forma `(N, 1)`.»

**Selección de capacidad (leer la tabla):**

| Candidato | Parámetros | Pérdida mín. val | Costo val | AUC val |
| --- | --- | --- | --- | --- |
| (8, 4) | 201 | 0,5639 | 83 | 0,816 |
| **(16, 8)** | **465** | 0,5447 | **77** | **0,868** |
| (64, 32) | 3.393 | 0,5304 | 82 | 0,861 |

> «Nuestra regla fue: **menor costo de errores en validación y, ante empate, la red más pequeña**. La (64, 32) tiene un poco menos de pérdida, pero comete más errores costosos (82 frente a 77) con **7 veces más parámetros**. Priorizamos lo que le importa al cliente —el costo— sobre la pérdida, que es solo una medida intermedia. Por eso elegimos (16, 8).»

**Pregunta probable:** *«¿Por qué no eligieron por menor pérdida?»* → «Porque la pérdida mide la calibración de probabilidades, y el cliente vive del umbral: lo que le cuesta son FN y FP. Elegir por costo alinea la métrica de selección con la decisión real.»

---

## 6. Paso 3 · Configuración del entrenamiento

**Presenta: Jhonatan**

**En pantalla:** ficha «3 · Bucle».

**Decir:**

> «El bucle es explícito en la función `entrenar()`: **forward → pérdida → `zero_grad` → `backward` → `step`**, y la validación se calcula en modo `eval()` y bajo `no_grad()`. Guardamos un punto de control cada 10 épocas y, al final, **restauramos el mejor estado de validación**, no el de la última época.»

**Decisiones:**

- **Adam, lr = 0,01, lote completo.** «Con 1.008 filas el lote completo cabe sin problema, pero entonces cada época es **una sola actualización**. Con el lr por defecto de 0,001, 50 épocas se quedan cortas, como advierte el enunciado. Subimos a 0,01.»
- **Restaurar el mejor estado.** «Incluso la corrida base R0, sin regularizar, toca su mínimo de validación en la **época 19 de 50** (0,556). Después la validación sube mientras el entrenamiento baja: la brecha pasa de **+0,028 en el mínimo a +0,279 al final**. Quedarnos con la última época sería quedarnos con un modelo peor.»
- **Semilla 42, algoritmos deterministas, CPU.** «La red es diminuta; la GPU no aporta velocidad y sí agrega variación numérica. Reiniciamos la semilla antes de cada corrida para compararlas en igualdad de condiciones. **Ejecutamos dos veces y obtuvimos exactamente las mismas cifras.**»

---

## 7. Paso 4 · Experimentación y regularización

**Presenta: Andres**

**En pantalla:** ficha «4 · Experimentos» y la tabla R1–R4.

**Decir:**

> «El enunciado pide **provocar el sobreajuste** y luego corregirlo. Con todos los datos la subida era moderada, así que lo forzamos como sugiere el enunciado: **R1 usa solo 202 fotos, una red enorme de (256, 128) y 800 épocas sin regularizar**.
>
> No lo dimos por hecho mirando la curva: el cuaderno verifica automáticamente tres condiciones —el mínimo ocurre antes del 80 % del entrenamiento, la validación sube al final y el entrenamiento sigue bajando—. **R1 las cumple en el primer intento.** La pérdida de validación va de **0,562 en la época 6 a 4,054 en la época 800**. Eso es memorización inequívoca.»

**Las tres correcciones (cambiando una sola cosa cada vez):**

| Corrida | Cambio | Época mín. | Pérdida mín. val | Brecha final |
| --- | --- | --- | --- | --- |
| R1 | (256, 128) sin regularizar | 6 | 0,5618 | 4,054 |
| R2 | Dropout 0,5 | 10 | 0,5635 | 0,659 |
| **R3** | **Red pequeña (16, 8)** | **67** | **0,5469** | **0,419** |
| R4 | L2 + Dropout 0,3 | 8 | 0,5603 | 0,919 |

> «Las tres reducen muchísimo la brecha, pero **la mejor corrección fue reducir la capacidad (R3)**: logra la menor pérdida de validación y el mínimo más tardío, en la época 67. Dropout y L2 retrasaron poco el repunte con solo 202 fotos. La conclusión práctica: con pocos datos tabulares, **el control más efectivo es no darle a la red más capacidad de la que necesita**, lo cual confirma la elección de (16, 8).»

**Curva de aprendizaje y la partición:**

> «Nos preguntamos: ¿y si la partición fuera 60/20/20? En vez de decidirlo mirando la prueba —lo que sería fuga—, hicimos una curva de aprendizaje: con 253 fotos la pérdida es 0,550 y con 1.008 es 0,545. **Es casi plana.** Más fotos de entrenamiento no mejoran el modelo; **el límite está en los rasgos**, no en la cantidad de datos. Por eso mantuvimos 70/15/15.»

---

## 8. Paso 5 · Evaluación: umbral y prueba única

**Presenta: Adrian**

**En pantalla:** ficha «5 · Evaluación», tabla de prueba y recall por severidad.

**El umbral, explicado paso a paso:**

> «Declaramos un supuesto de costo: **un falso negativo cuesta 5 falsos positivos**. Omitir una roya deja crecer el foco y cuesta cosecha; una falsa alarma cuesta una visita. Es un supuesto, y lo declaramos como tal para validarlo con los técnicos.
>
> Con ese costo recorrimos los umbrales **solo en validación**. Con 0,5 el costo es **197**; con **0,22 baja a 77**. Ese umbral quedó fijo y **después** tocamos la prueba **una sola vez**.»

**Resultados en prueba (leer la tabla):**

| Prueba | Recall roya | Precisión roya | F1 roya | Recall sana | AUC | FN | FP | Costo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **MLP (16, 8), u = 0,22** | **0,933** | 0,728 | 0,818 | 0,680 | 0,937 | **6** | 31 | **61** |
| MLP, u = 0,50 | 0,708 | 0,984 | 0,824 | 0,990 | 0,937 | 26 | 1 | 131 |
| Escalar amarillo-naranja | 0,978 | 0,777 | 0,866 | 0,742 | 0,958 | 2 | 25 | 35 |
| Clase mayoritaria | 0,000 | – | 0,000 | 1,000 | 0,500 | 89 | 0 | 445 |

### Cómo el MLP mejora la línea base de la Fase 1 (y dónde no)

Explicarlo en tres comparaciones, con honestidad:

1. **Frente a la clase mayoritaria:** «El clasificador que siempre dice "sana" tiene exactitud 0,522 pero **recall de roya 0**: no detecta ni una hoja. Su costo es 445. El MLP baja el costo a **61** —**7 veces menos**— y detecta 83 de 89 hojas con roya. Aquí la mejora es enorme y justifica usar un modelo.»
2. **Frente al mismo MLP con umbral 0,5:** «Con el mismo modelo, cambiar solo el umbral de 0,5 a 0,22 pasa de **26 hojas con roya escapadas a 6**, a cambio de 30 falsas alarmas más. El costo baja de **131 a 61**. Esto muestra que el valor no está solo en la red: **está en alinear la decisión con el costo del cliente**. El AUC es el mismo (0,937) porque el modelo no cambia; cambia dónde cortamos.»
3. **Por severidad, que es lo que más importa:** «El recall del **nivel 1 es 0,88 (38 de 43)**, el nivel 2 es 0,96 (23 de 24) y los niveles 3 y 4 son **1,00**. Es decir, los errores que quedan se concentran en la roya incipiente, que es la más difícil de ver y la más valiosa de detectar. La tasa de falsas alarmas en sanas es 0,32.»

### El hallazgo clave (decirlo con calma, es un punto fuerte, no una debilidad)

> «Ahora lo más importante y lo que más aprendimos: **el MLP no le gana a una regla simple de color.** El escalar `pct_amarillo_naranja`, con su umbral elegido también en validación, empata con el MLP en validación (costo 74 frente a 77; AUC 0,862 frente a 0,868) y **en prueba fue mejor**: costo 35 frente a 61, solo 2 falsos negativos.
>
> ¿Qué significa? Que **la señal útil está casi entera en una pregunta: "¿hay píxeles color pústula?"**. Los otros 18 rasgos agregan poco. Esto es coherente con la curva de aprendizaje plana: el cuello de botella son los rasgos, no el modelo ni la cantidad de datos.
>
> **No lo corregimos mirando la prueba**, porque eso violaría la regla de evaluar una sola vez y convertiría la prueba en un segundo conjunto de validación. Lo reportamos tal cual y lo convertimos en hipótesis para la Fase 2: transformar las proporciones —`pct_amarillo_naranja` tiene 25 % de ceros y asimetría 4,6— y, sobre todo, pasar a una **CNN que vea la foto cruda** en lugar de 19 promedios. La meta de la Fase 2 queda fijada en un número: **superar a ambos en el recall del nivel 1, que hoy es 0,88**.»

**Pregunta probable:** *«Entonces, ¿para qué sirve el MLP?»* → «Para tres cosas: es la línea base neuronal obligatoria contra la que se medirá la Fase 2; nos dio toda la infraestructura reproducible (partición agrupada, umbral por costo, evaluación única, auditoría por subgrupos) que reutilizaremos; y nos permitió descubrir con evidencia que el límite está en la representación de la imagen, que es exactamente lo que una CNN resuelve. Ante el cliente, presentamos la regla de color como alternativa igual de buena y más fácil de explicar.»

**Pregunta probable:** *«¿Por qué el AUC de prueba (0,937) es mayor que el de validación (0,868)?»* → «Son 186 y 199 fotos de pocas plantas (49 y 55); con conjuntos tan pequeños la varianza entre particiones es alta. Por eso reportamos el número de errores (6 y 31) y no solo proporciones, y no sacamos conclusiones de esa diferencia.»

---

## 9. Paso 5 · Ética y subgrupos

**Presenta: Andres**

**En pantalla:** bloque «Decisiones y por qué» del Paso 5.

**Decir:**

> «Tomamos el **Marco Ético para la IA en Colombia** y lo tradujimos en una política concreta: **alerta → verificación en campo**.
> - Por **control humano**: la alerta no dispara una fumigación; dispara una visita del técnico.
> - Por **transparencia**: al cliente le entregamos FN, FP y recall por severidad, no solo una exactitud.
> - Por **beneficio social**: el umbral no se baja sin límite, porque cada falsa alarma también tiene costo económico y ambiental.
>
> Sobre subgrupos: **no hay subgrupos poblacionales**, son hojas de un solo sitio en Ecuador, robusta, con pocas cámaras. Lo declaramos, y auditamos el error por condiciones de captura: por cara de la hoja (exactitud **0,81 en haz y 0,79 en envés**) y por día de toma. Y declaramos un límite de uso: **este modelo no debe usarse en arábica colombiano sin validarlo con imágenes locales**.»

---

## 10. Uso responsable de la IA

**Presenta: Jhonatan**

**En pantalla:** ficha «IA · Transversal» y la tabla de la auditoría 10.A.

**Decir:**

> «Llevamos una **bitácora de 22 entradas fechadas**: cada recomendación de la IA quedó como Aceptada, Modificada o Rechazada, con cómo la verificamos y qué sección del cuaderno afecta. Está firmada por los tres.
>
> Auditamos tres recomendaciones con error, reproducidas en la sección 10 del cuaderno. La principal:
> - La IA sugirió leer los canales a* y b* de CIELAB **sin signo**. En OpenCV esos valores vienen desplazados, y leerlos mal distorsiona el eje verde-rojo, que es justamente el que distingue la lesión.
> - Lo reprodujimos con la misma semilla: con la recomendación original, **AUC 0,823, recall 0,872 y costo 92**. Corregido con `.view(np.int8)`, **AUC 0,868, recall 0,942 y costo 77**. El error no era cosmético: empeoraba el modelo en las tres medidas.
>
> La segunda auditoría es la **partición aleatoria por foto** que también se recomendó: compartía **160 plantas entre entrenamiento y prueba**. Curiosamente su AUC no salió más alto (0,927 frente a 0,937), pero eso no la salva: **esa prueba ya no mide el desempeño en plantas nuevas**, que es lo que necesita el cliente. La rechazamos por diseño, no por el número.»

---

## 11. Entrega, rúbrica y cierre

**Presenta: Jhonatan**

**En pantalla:** ficha «Entrega», luego bajar rápido por la rúbrica y la sección «Lo único pendiente».

**Decir:**

> «Todo está en el repositorio público, **sin las fotos** —se descargan con `scripts/descargar_datos.py`—. El cuaderno corre completo con "Ejecutar todo": **31 de 31 celdas, 0 errores**. El informe PDF tiene 4 páginas en APA 7 y **cada cifra del texto se genera desde `resultados.json`**, así que el informe y el cuaderno no pueden contradecirse.
>
> Revisamos los seis criterios de la rúbrica contra el nivel Estratégico con la ejecución real, y cada requisito tiene su evidencia en el repositorio. Lo único pendiente es la **aprobación de la Propuesta de Datos** por parte del docente.»

**Cierre (30 segundos):**

> «En resumen: construimos una línea base honesta. Detectamos el **93 % de la roya en plantas nuevas**, con un umbral elegido por el costo real del cliente y evaluado una sola vez. Mejoramos de forma enorme a la clase mayoritaria y al umbral por defecto. Y aprendimos algo más valioso que una métrica alta: **con 19 promedios de color, una regla simple rinde igual que la red**, porque la información está en el patrón visual de la pústula. Eso nos dice exactamente qué hacer en la Fase 2: dejar que una CNN mire la hoja completa y medir si supera el **0,88 de recall en nivel 1**. Gracias, quedamos atentos a sus preguntas.»

---

## Anexo · Banco de preguntas rápidas

| Pregunta | Respuesta corta |
| --- | --- |
| ¿Por qué 5 a 1 y no otro costo? | Supuesto declarado: un FN deja crecer el foco (cosecha), un FP es una visita. Se validará con los técnicos; el cuaderno permite cambiarlo y recalcular el umbral. |
| ¿Por qué no usaron `pos_weight`? | El desbalance es moderado (57/43). El costo asimétrico se maneja en la decisión (umbral), que es más transparente para el cliente. |
| ¿Hubo fuga de datos? | Controlada en tres puntos: partición agrupada por planta ∪ copias, escalador ajustado solo con entrenamiento y umbral elegido solo en validación. |
| ¿Por qué no GPU? | Red de 465 parámetros; la GPU no acelera y agrega no determinismo. En la Fase 3 sí se usa. |
| ¿Qué rasgo pesa más? | `pct_amarillo_naranja` (importancia 0,32), seguido de `H_std` (0,10). Coincide con el EDA. |
| ¿Por qué Dropout 0,2 en el modelo final? | Regularización suave sobre los datos completos; la capacidad pequeña hace la mayor parte del control, como mostró R3. |
| ¿El clima se usó? | No en Fase 1. Se demostró la clave de alineación (sitio, día) y se reserva para la fusión con LSTM/GRU en Fase 2. Solo hay 5 días de toma, un límite que declaramos. |
| ¿Por qué el día no es rasgo si V de Cramér es bajo? | Para que el modelo no aprenda condiciones de captura en lugar de la hoja; además la severidad sí varía entre días. Se usa para auditar el error. |
