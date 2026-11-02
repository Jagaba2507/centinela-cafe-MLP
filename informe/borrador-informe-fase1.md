# Informe técnico-ético · Proyecto Centinela del Café · Fase 1

**Borrador.** Las secciones 1 y 2 salen de la Propuesta de Datos y del cuaderno `00_prueba_acoplamiento.ipynb`. Las secciones 3 a 5 se escriben después de la aprobación de la propuesta y del entrenamiento del MLP. Extensión máxima: cuatro páginas sin referencias, en APA 7.

Integrantes: Jaime Andres Garcia Barros, Adrian Felipe Grateron Ramirez y Jhonatan Smith Doncel Murillo.

## 1. Problema y cliente

La roya del café (*Hemileia vastatrix*) es una enfermedad causada por un hongo que reduce la cosecha. En sus primeras etapas cubre menos del 5 % de la hoja y es difícil de ver a simple vista.

El cliente son los técnicos de extensión rural que acompañan a pequeños productores de café robusta. Para ellos, una roya detectada tarde significa una cosecha perdida. Una falsa alarma, en cambio, lleva a aplicar fungicida sin necesidad, con costo económico y ambiental.

El modelo responde una pregunta binaria: «¿la hoja tiene roya?». La clase positiva agrupa los cuatro niveles de severidad, porque omitir el nivel 1 es el error más costoso. Se excluyen las hojas con ácaro rojo, que corresponden a otra plaga.

## 2. Datos

### 2.1 Fuentes y procedencia

Las imágenes provienen de RoCoLe v2 (Parraga-Alava et al., 2019), publicado en Mendeley Data con licencia CC BY 4.0. Se descargaron del DOI del productor primario y se verificó su huella SHA-256. Existe un espejo en Kaggle, pero no coincide con el archivo usado: pesa unos 406 MB frente a 2.245,6 MB y trae las fotos redimensionadas.

El clima proviene de NASA POWER (NASA Langley Research Center, 2026), con temperatura, humedad relativa y precipitación diarias. Esta serie se reserva para la fusión de la Fase 2.

### 2.2 Huella de crudeza

El conjunto tiene 1.560 fotografías de 390 plantas, con cuatro imágenes por planta. La tabla de etiquetas (`RoCoLe-classes.xlsx`) tiene 1.560 filas, tres columnas y ningún faltante.

| Clase | Imágenes | Uso en la Fase 1 |
| --- | --- | --- |
| Sana | 791 | Negativa |
| Roya nivel 1 | 344 | Positiva |
| Roya nivel 2 | 166 | Positiva |
| Roya nivel 3 | 62 | Positiva |
| Roya nivel 4 | 30 | Positiva |
| Ácaro rojo | 167 | Excluida |

Tras excluir el ácaro rojo quedan 1.393 imágenes: 791 sanas (56,8 %) y 602 con roya (43,2 %). El desbalance es moderado entre las dos clases, pero fuerte dentro de la positiva: el nivel 4 aporta solo 30 imágenes.

### 2.3 Fecha de toma y clave de alineación

Las 1.560 fotos traen la fecha de toma en sus metadatos EXIF, entre el 2019-04-09 y el 2019-05-02. Ninguna trae coordenadas GPS. Con esa fecha, cada imagen se une con el clima de NASA POWER del mismo día en el sitio de colecta.

Las fotos se concentran en cinco días, y el 76,2 % se tomó el 10 y el 11 de abril. La proporción con roya no depende del día (χ² = 7,9, gl = 4, p = 0,095; V de Cramér = 0,075). La severidad sí cambia entre días, así que la fecha no entra como rasgo.

### 2.4 Rasgos y partición

_(Pendiente del EDA de la Fase 1.)_ Cada imagen se resumirá en la media y la desviación de los canales R, G, B, H, S y V, más la proporción de píxeles amarillo-naranja. La partición en entrenamiento, validación y prueba se agrupará por planta, para que las cuatro fotos de una hoja no queden repartidas. El escalador se ajustará solo con el conjunto de entrenamiento.

_(Agregar: distribución y escala de cada rasgo, valores atípicos y semilla de la partición.)_

## 3. Modelo y entrenamiento

_(Pendiente.)_ Arquitectura del MLP con al menos dos capas ocultas y sus activaciones justificadas. Salida en logit con `BCEWithLogitsLoss`, y ciclo explícito forward → loss → zero_grad → backward → step. Curvas de pérdida, sobreajuste inducido y su corrección con early stopping.

## 4. Resultados y errores

_(Pendiente.)_ Umbral elegido en validación y test evaluado una sola vez. Matriz de confusión, precisión, *recall* y F1 frente a la línea base de clase mayoritaria (exactitud cercana a 0,57 y *recall* de 0). Análisis de falsos negativos por nivel de severidad y de falsos positivos.

## 5. Decisión recomendada y riesgos éticos

_(Pendiente.)_ Costo de un falso negativo frente a un falso positivo para el productor, con al menos un principio del Marco ético para la inteligencia artificial en Colombia (Guío Español et al., 2021).

Riesgos ya identificados en la propuesta:
- **Representatividad:** todas las hojas vienen de un solo sitio en Ecuador, de café robusta y con una sola cámara. El modelo no debe usarse en arábica colombiano sin validarlo con imágenes locales.
- **Clima casi constante:** cinco días de toma limitan lo que la serie puede aportar en la Fase 2.

## Referencias

Guío Español, A., Tamayo Uribe, E., Gómez Ayerbe, P. y Mujica, M. P. (2021). *Marco ético para la inteligencia artificial en Colombia*. Consejería Presidencial para Asuntos Económicos y Transformación Digital. _(Verificar los datos de la cita en la fuente.)_

NASA Langley Research Center. (2026). *Prediction of Worldwide Energy Resources (POWER) Project* [Conjunto de datos y API]. https://power.larc.nasa.gov/

Parraga-Alava, J., Cusme, K., Loor, A. y Santander, E. (2019). RoCoLe: A robusta coffee leaf images dataset for evaluation of machine learning based methods in plant diseases recognition. *Data in Brief, 25*, 104414. https://doi.org/10.1016/j.dib.2019.104414

Parraga-Alava, J., Cusme, K., Loor, A. y Santander, E. (2019). *RoCoLe: A robusta coffee leaf images dataset* (Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2
