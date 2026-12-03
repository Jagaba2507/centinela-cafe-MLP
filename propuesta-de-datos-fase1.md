# Propuesta de Datos · Proyecto Centinela · Fase 1

Una página de texto (secciones 0 a 8) más tres anexos que no cuentan en la extensión: A. prueba de acoplamiento; B. evidencias del test de procedencia; C. checklist de protección de datos (uno por fuente).

## 0. Encabezado

| Campo | Detalle |
| --- | --- |
| Título del proyecto | Centinela del Café: alerta temprana de roya en hojas de café robusta |
| Integrantes | Jaime Andres Garcia Barros, Adrian Felipe Grateron Ramirez, Jhonatan Smith Doncel Murillo |
| Fecha | 2026-11-02 |
| Versión | v1 en la Fase 1, corregida según los ajustes del docente |

## 1. Problema, cliente y objetivo binario

- **Evento de riesgo y cliente:** roya (*Hemileia vastatrix*) en hojas de café, para los técnicos de extensión que acompañan a pequeños productores de robusta.
- **Impacto:** una roya detectada tarde reduce la cosecha; una falsa alarma lleva a gastar en fungicida innecesario.
- **Objetivo binario:** «hoja con roya: sí/no». La clase positiva agrupa los cuatro niveles de severidad y la negativa es «sana». Omitir el nivel 1 es el error más costoso, porque es cuando aún se contiene el brote. Se pierde la severidad ordinal, que vuelve en la Fase 2, y se excluyen las 167 hojas con ácaro rojo, que es otra plaga.

## 2. Las dos modalidades del sistema completo

- **Rama de imagen:** fotos de campo del haz y el envés de la hoja, tomadas con la cámara de 5 MP de un teléfono. Aportan el color, la textura y la ubicación de las pústulas.
- **Rama temporal:** T2M, RH2M y PRECTOTCORR diarias y mensuales de NASA POWER, que combina el reanálisis MERRA-2 con observaciones satelitales.
- **Pregunta de control, «¿La imagen contiene algo que un número no contenga?»:** sí, dónde y cuánto daño tiene cada hoja. El clima solo describe el sitio y el día. Son una cámara y un reanálisis satelital, y ninguno se deriva del otro.

## 3. Fuentes (con enlaces y licencia)

| Modalidad | Fuente (productor primario) | Enlace o DOI | Licencia y versión | Dónde se verificó la licencia | ¿Datos de personas? |
| --- | --- | --- | --- | --- | --- |
| Imagen | RoCoLe v2 (Parraga-Alava et al., ESPAM MFL; Mendeley Data) | https://doi.org/10.17632/c5yvn32dzg.2 | CC BY 4.0 | Página del conjunto en Mendeley Data, consultada el 2026-10-31 | No (hojas de café) |
| Temporal | NASA POWER (NASA Langley Research Center) | https://power.larc.nasa.gov/ | Datos NASA de libre uso, con reconocimiento solicitado | Documentación de la fuente, consultada el 2026-10-31 | No |

## 4. Por qué NO es un reto resuelto

RoCoLe entrega fotos de campo con fondo e iluminación variables, clases desbalanceadas y etiqueta ordinal, sin partición ni rasgos tabulares. La fecha de toma no está publicada, pero sí en el EXIF de las 1.560 fotos. La búsqueda del 2026-11-02 halló un espejo en Kaggle de unos 406 MB; nuestro `RoCoLe.zip` (2.245,6 MB) viene del DOI y no coincide con él (anexo B).

Hay trabajos que clasifican RoCoLe con redes convolucionales, pero ninguno elige el umbral según el costo de cada error para el productor. Tampoco fusionan la hoja con el clima previo a la toma, que es la meta de la Fase 2.

## 5. Plan de la Fase 1, clave de alineación y prueba de acoplamiento

- **Modalidad que se modela en la Fase 1 (aplanada a tabla):** la imagen, resumida en la media y la desviación de R, G, B, H, S y V, más la proporción de píxeles amarillo-naranja.
- **Paso a la Fase 2:** una CNN procesa la imagen y una LSTM o GRU la serie diaria previa a cada toma; luego se fusionan.
- **Clave de alineación (se marca una):**
  - [ ] Agregada, p. ej., (región, mes), con su salvedad de fuga de datos y de rasgo casi constante: no se usa, porque las fotos traen la fecha de toma.
  - [x] Por muestra, p. ej., (finca, semana): llave concreta (entidad + ventana) y fuente fechada y georreferenciada que la habilita: (sitio, día de toma), con el sitio CIIDEA–ESPAM MFL (lat −0,8342, lon −80,1772) y la fecha EXIF de cada foto. Cada imagen se une con el clima diario de ese día y con la humedad media de los 14 días previos, sin mirar el futuro. Salvedad: las fotos caen en cinco días, y el 76,2 % entre el 10 y el 11 de abril de 2019. Por eso el clima será casi constante en la Fase 2.
  - La proporción con roya no depende del día (χ² = 7,9, p = 0,095; cuaderno, sección 3b), pero la severidad sí cambia. Por eso la fecha no entra como rasgo y el error se reporta por día. La partición se agrupa por planta (390 plantas, prefijo `C{n}P{m}`) para evitar fuga.
- **Prueba de acoplamiento (obligatoria):** diez filas reales en el anexo A.
- **Si la modalidad aplanada es una serie temporal:** no aplica; la modalidad aplanada es la imagen.

## 6. Línea base comprometida

- **Clase mayoritaria:** exactitud y *recall* de la clase de riesgo en prueba. Con 791 sanas y 602 con roya, la mayoritaria es «sana»: exactitud cercana a 0,57 y *recall* de 0.
- **Escalar crudo** (solo si la modalidad aplanada resume un escalar): no aplica, porque es un vector de rasgos. Como referencia extra se reporta la proporción amarillo-naranja sola, con umbral elegido en validación.
- La partición, la semilla y estas cifras se conservan: son el punto de comparación de la Fase 2.

## 7. Riesgos éticos y protección de datos

| Riesgo | Daño para el cliente | Mitigación |
| --- | --- | --- |
| Sesgo de muestreo o representatividad | Las hojas vienen de un solo sitio en Ecuador, de robusta y con una sola cámara. El modelo podría fallar en el arábica colombiano. | Declarar el alcance, reportar el error por nivel de severidad y no usarlo en arábica sin validarlo con imágenes locales. |
| Falsa alarma | Fungicida aplicado sin necesidad, con costo económico y ambiental. | El técnico verifica en campo antes de aplicar, y el umbral se ajusta en validación según el costo de cada error. |
| Alarma omitida | La roya avanza sin control y reduce la cosecha. | Priorizar el *recall* de «con roya» al fijar el umbral y reportar aparte el del nivel 1. |

El checklist de protección de datos va en el anexo C, uno por fuente.

## 8. Cita APA 7 de cada fuente

- Parraga-Alava, J., Cusme, K., Loor, A. y Santander, E. (2019). *RoCoLe: A robusta coffee leaf images dataset* (Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2
- Parraga-Alava, J., Cusme, K., Loor, A. y Santander, E. (2019). RoCoLe: A robusta coffee leaf images dataset for evaluation of machine learning based methods in plant diseases recognition. *Data in Brief, 25*, 104414. https://doi.org/10.1016/j.dib.2019.104414
- NASA Langley Research Center. (2026). *Prediction of Worldwide Energy Resources (POWER) Project* [Conjunto de datos y API]. https://power.larc.nasa.gov/

---

## Anexo A · Prueba de acoplamiento

Clave: (sitio, día de toma) = (CIIDEA–ESPAM MFL, fecha EXIF de la fotografía)

| N.º | Clave | Dato de la rama de imagen (archivo o rasgo) | Dato de la serie (variable y valor) |
| --- | --- | --- | --- |
| 1 | (CIIDEA-ESPAM MFL, 2019-04-10) | `C10P7E2.jpg` (rust_level_2) · RGB medio = (110.9, 131.3, 97.0) | T2M = 25.83 °C · RH2M = 81.17 % · PRECTOTCORR = 0.52 mm/día · RH2M 14 d previos = 86.63 % |
| 2 | (CIIDEA-ESPAM MFL, 2019-04-10) | `C7P19E2.jpg` (healthy) · RGB medio = (106.7, 117.1, 85.2) | T2M = 25.83 °C · RH2M = 81.17 % · PRECTOTCORR = 0.52 mm/día · RH2M 14 d previos = 86.63 % |
| 3 | (CIIDEA-ESPAM MFL, 2019-04-10) | `C10P8H1.jpg` (healthy) · RGB medio = (86.1, 118.5, 72.4) | T2M = 25.83 °C · RH2M = 81.17 % · PRECTOTCORR = 0.52 mm/día · RH2M 14 d previos = 86.63 % |
| 4 | (CIIDEA-ESPAM MFL, 2019-05-01) | `C5P39E1.jpg` (healthy) · RGB medio = (103.7, 116.8, 79.2) | T2M = 26.35 °C · RH2M = 85.81 % · PRECTOTCORR = 15.64 mm/día · RH2M 14 d previos = 86.63 % |
| 5 | (CIIDEA-ESPAM MFL, 2019-04-11) | `C3P19H1.jpg` (healthy) · RGB medio = (83.1, 107.0, 42.0) | T2M = 25.59 °C · RH2M = 82.17 % · PRECTOTCORR = 0.08 mm/día · RH2M 14 d previos = 86.22 % |
| 6 | (CIIDEA-ESPAM MFL, 2019-04-11) | `C3P15E2.jpg` (rust_level_2) · RGB medio = (101.0, 120.0, 36.5) | T2M = 25.59 °C · RH2M = 82.17 % · PRECTOTCORR = 0.08 mm/día · RH2M 14 d previos = 86.22 % |
| 7 | (CIIDEA-ESPAM MFL, 2019-04-10) | `C6P22H1.jpg` (healthy) · RGB medio = (91.5, 117.4, 62.3) | T2M = 25.83 °C · RH2M = 81.17 % · PRECTOTCORR = 0.52 mm/día · RH2M 14 d previos = 86.63 % |
| 8 | (CIIDEA-ESPAM MFL, 2019-04-11) | `C11P10H1.jpg` (healthy) · RGB medio = (93.1, 135.0, 62.5) | T2M = 25.59 °C · RH2M = 82.17 % · PRECTOTCORR = 0.08 mm/día · RH2M 14 d previos = 86.22 % |
| 9 | (CIIDEA-ESPAM MFL, 2019-04-11) | `C12P21H1.jpg` (healthy) · RGB medio = (85.5, 147.7, 77.1) | T2M = 25.59 °C · RH2M = 82.17 % · PRECTOTCORR = 0.08 mm/día · RH2M 14 d previos = 86.22 % |
| 10 | (CIIDEA-ESPAM MFL, 2019-04-11) | `C8P17H2.jpg` (rust_level_1) · RGB medio = (111.7, 138.2, 77.1) | T2M = 25.59 °C · RH2M = 82.17 % · PRECTOTCORR = 0.08 mm/día · RH2M 14 d previos = 86.22 % |

Las diez imágenes se eligieron al azar con semilla 42. El valor de RH2M de los 14 días previos coincide en las filas del 2019-04-10 y del 2019-05-01 (86,63 %); se verificó contra `nasa_power_ciidea_diario.csv` y es una coincidencia de los datos.

Código o consulta que produjo las filas: secciones 4b y 5 del cuaderno ejecutado (la sección 3b trae la tabla de imágenes por día de toma y clase) `00_prueba_acoplamiento.ipynb`, con la consulta a la API diaria de NASA POWER (`/api/temporal/daily/point`, parámetros T2M, RH2M y PRECTOTCORR, comunidad AG).

## Anexo B · Evidencias del test de procedencia

1. **Cadena de procedencia** (un archivo por fila):

| Archivo (nombre exacto) | URL o DOI del productor primario | Fecha de descarga | Huella SHA-256 |
| --- | --- | --- | --- |
| `RoCoLe.zip` | https://doi.org/10.17632/c5yvn32dzg.2 | 2026-10-31 | `31daa765fb0cc27d4b9b897fa6350aacf0087ee5771d3c7599d2ac7041b866ff` |
| `RoCoLe-classes.xlsx` | https://doi.org/10.17632/c5yvn32dzg.2 | 2026-10-31 | `0040a57ffd441bd69ead997309d14c8d7f6fdfc83c5dbdc47805e0bc4da05ef2` |
| `nasa_power_ciidea_mensual.csv` | https://power.larc.nasa.gov/api/temporal/monthly/point | 2026-10-31 | `75982bc2473818310e75bd265a0f0a08c710a724d7d16f9f873221282710cdfc` |
| `nasa_power_ciidea_diario.csv` | https://power.larc.nasa.gov/api/temporal/daily/point | 2026-10-31 | `eabc2fd50a5a85a05cf6996402381fc2b64ad300771b4c55c09d99e4e6afdfbe` |

2. **Descarga trazable:** RoCoLe se descargó desde la página del DOI en Mendeley Data (`RoCoLe.zip`, 2.245,6 MB) y el clima desde la API de NASA POWER; el cuaderno verifica las huellas. La búsqueda `grep -inE "kaggle|kagglehub|/kaggle/input" *.ipynb` se ejecuta sobre el cuaderno entregado y no debe devolver coincidencias.
3. **Búsqueda declarada de espejos** (fecha 2026-11-02, búsqueda «RoCoLe» en kaggle.com): se encontró «RoCoLe: A Robusta Coffee Leaf Images Dataset», de Nirmal Sankalana, https://www.kaggle.com/datasets/nirmalsankalana/rocole-a-robusta-coffee-leaf-images-dataset. La búsqueda anterior, del 2026-10-31, lo había pasado por alto. Copias fuera de Kaggle, también no usadas: https://universe.roboflow.com/coffee-leaf-detection/rocole-xot5m y https://datasetninja.com/rocole.
4. **Huella de crudeza** (antes de limpiar): `RoCoLe-classes.xlsx`, 1.560 × 3, 0 % de faltantes. La prueba de acoplamiento no carga las exportaciones de Labelbox, porque traen el correo del anotador. El cuaderno 01 sí carga `RoCoLE-json.json` para el contorno de la hoja, pero solo conserva `External ID` y el polígono; el campo «Created By» se descarta al leer. Balance de la etiqueta: 791 sanas, 344 roya nivel 1, 166 nivel 2, 62 nivel 3, 30 nivel 4 y 167 ácaro rojo, verificado en el cuaderno. Las 1.560 imágenes traen fecha EXIF y ninguna trae GPS.
5. **Contraste con el espejo:** nuestro archivo es el del productor primario y no el del espejo.

| Rasgo | Productor primario (Mendeley Data) | Espejo en Kaggle |
| --- | --- | --- |
| Archivo y tamaño | `RoCoLe.zip`, 2.245.588.288 bytes (2.245,6 MB) | Versión 1, 406.614.464 bytes (unos 406 MB) |
| Huella SHA-256 | `31daa765fb0cc27d4b9b897fa6350aacf0087ee5771d3c7599d2ac7041b866ff` | No se descargó |
| Contenido | Fotos originales con EXIF, `RoCoLe-classes.xlsx` y exportaciones de Labelbox | Fotos redimensionadas en tres carpetas: sana, roya y ácaro rojo |
| Licencia | CC BY 4.0 | MIT, declarada por quien subió la copia |
| Fecha | 2019 (versión 2 del DOI) | Subido el 2025-01-25 |

La diferencia de tamaño y el redimensionado indican que el espejo no conserva los archivos originales. Por eso la fecha EXIF de la clave solo es confiable en el archivo del DOI.

## Anexo C · Checklist de protección de datos personales (uno por fuente)

Fuente: RoCoLe v2 (Mendeley Data)

Regla de la Fase 1: sin personas identificables. Solo se usan datos públicos, agregados o anonimizados por la fuente oficial. «Ley» = Ley 1581 de 2012; «DUR» = Decreto 1074 de 2015, que compila el Decreto 1377 de 2013.

**Resultado** (se marca uno):

- [x] Sin datos de personas.
- [ ] Datos de personas anonimizados por la fuente.
- [ ] Datos personales o sensibles → no admisibles en la Fase 1; en fases posteriores requieren el visto bueno del docente antes de modelar.

### A. ¿Hay datos personales? (Ley, art. 3 lit. c)

- [x] Se revisaron todas las columnas, imágenes y metadatos en busca de identificadores directos (nombre, documento, correo, teléfono, dirección, número de cuenta, contrato, NIU, matrícula, placa, rostro, voz). → Las imágenes muestran solo hojas, sin rostros. Las exportaciones de Labelbox (`RoCoLE-csv.csv`, `RoCoLE-json.json`) incluyen el correo del anotador en la columna «Created By»; `RoCoLE-csv.csv` no se usa. De `RoCoLE-json.json` el cuaderno 01 toma solo `External ID` y el polígono de la hoja, y descarta «Created By» al leer el archivo. Las etiquetas salen de `RoCoLe-classes.xlsx` (columnas File, Binary.Label y Multiclass.Label).
- [x] Se revisaron los identificadores indirectos, que combinados permiten señalar a alguien: coordenadas exactas, fecha + municipio pequeño, edad + sexo + institución, metadatos EXIF/GPS de fotos. → Se revisó el EXIF de las 1.560 imágenes: todas traen fecha de toma y ninguna trae GPS. El único dato de ubicación es el de un centro de investigación público.
- [x] Un identificador seudonimizado (p. ej., un NIU o un documento cifrado) se trata como dato personal: sigue siendo «asociable» a la persona. → No hay identificadores de personas.

### B. ¿Hay datos sensibles? (Ley, art. 5)

- [ ] Si los hay, la base es una de estas dos: autorización explícita del titular (art. 6 lit. a; DUR 2.2.2.25.2.3) o finalidad científica o estadística con supresión de identidad (art. 6 lit. e). En este curso, la regla práctica es usar solo conjuntos anonimizados por la fuente oficial. → No aplica: no hay datos sensibles.
- [ ] Imágenes médicas y conteos de salud (p. ej., SIVIGILA): se declaran como datos de salud y no se cruzan con fuentes que permitan reidentificar. → No aplica.

### C. ¿Hay niños, niñas o adolescentes? (Ley, art. 7; DUR 2.2.2.25.2.9)

- [ ] Si los titulares pueden ser menores (p. ej., pruebas de Estado escolares, matrícula, registros pediátricos), solo se usan datos públicos o anonimizados y agregados de fuente oficial. No se recolectan datos propios de menores en este proyecto. → No aplica: no hay personas.

### D. Base legal o autorización para datos de terceros

- [x] Fuente pública oficial: se citan sus términos de uso. Que algo esté «en internet» no lo convierte en dato público (DUR 2.2.2.25.2.2: los datos de fuentes de acceso público solo pueden tratarse libremente si «por su naturaleza, sean datos públicos»). → Conjunto público con licencia CC BY 4.0.
- [ ] Datos propios o de una organización (finca, cooperativa, empleador): hay autorización previa, expresa e informada del titular o permiso escrito de la entidad (Ley, arts. 3 lit. a y 9; DUR 2.2.2.25.2.4: escrita, oral o por conducta inequívoca, «en ningún caso el silencio»), y se conserva la prueba (DUR 2.2.2.25.2.5). En la Fase 1, además, con las salvaguardas de los datos propios no queda ninguna persona identificable. → No aplica.
- [ ] Datos de un empleador: además, hay permiso para usarlos fuera de la empresa y se respeta su confidencialidad (Ley, art. 4 lit. h). → No aplica.

### E. Finalidad (Ley, art. 4 lit. b)

- [x] Finalidad declarada: «uso académico para entrenar y evaluar un modelo en el curso; no se toman decisiones sobre personas identificadas».

### F. Anonimización y riesgo de reidentificación

- [ ] Se eliminaron los identificadores directos y se generalizaron los indirectos (p. ej., coordenadas → vereda o municipio; fecha → semana o mes; edad → rangos). → No aplica: no hay identificadores de personas.
- [ ] Se borraron los metadatos EXIF/GPS de las imágenes. → No se borran: ninguna de las 1.560 imágenes trae GPS, y la fecha EXIF se conserva porque es la clave de alineación y no identifica a ninguna persona. Las imágenes no se suben a GitHub.
- [x] Prueba de reidentificación respondida por escrito: «¿podría alguien identificar a una persona combinando estas columnas con información pública?». Las celdas con conteos muy pequeños (p. ej., 1 caso por municipio y semana) no se publican sin agregar. → No: la ubicación corresponde a un centro de investigación, no a una persona.

### G. Licencia de uso (de cada fuente, verificada en la fuente primaria)

- [x] Nombre y versión de la licencia, con el enlace donde se verificó (p. ej., «CC BY 4.0, ficha DataCite del DOI»). → CC BY 4.0, página del conjunto en Mendeley Data.
- [x] Obligaciones anotadas: BY = atribuir e indicar los cambios (p. ej., «características tabulares derivadas de RoCoLe»); SA = los derivados redistribuidos, y en algunos casos los modelos entrenados (PlantVillage), van con la misma licencia; NC = sin uso comercial (pertinente si el cliente es una empresa); ND = sin obras derivadas. → BY: se atribuye a los autores y se indica el cambio («características tabulares derivadas de RoCoLe»).
- [x] Se cumplen los términos del portal (registro, prohibición de reidentificar, cita obligatoria). → Cita obligatoria incluida en la sección 8.

### H. Transferencia o transmisión internacional (Colab, Drive, GitHub, asistentes de IA)

- [x] Se sabe que estos servicios procesan los datos fuera de Colombia (Ley, art. 26; DUR 2.2.2.25.1.3, nums. 4–5, y 2.2.2.25.5.1). Aunque el país de destino figure en la lista de la SIC (Circular Única, Título V, num. 3.2), se exige responsabilidad demostrada.
- [x] A Colab, Drive y GitHub solo se suben datos sin personas identificables (públicos, anonimizados o agregados).
- [x] A los asistentes de IA no se les pegan registros reales con datos personales: solo el esquema o filas sintéticas. → Solo el esquema.

### I. Minimización y conservación

- [x] Solo se descargan y conservan las columnas necesarias para el problema (DUR 2.2.2.25.2.1). → Imágenes, `RoCoLe-classes.xlsx` y, de `RoCoLE-json.json`, solo `External ID` y el polígono de la hoja; la columna «Created By» con el correo del anotador no se conserva.
- [x] Se declara dónde se guardan los datos crudos y que se borran al terminar el curso o la Fase 3 (DUR 2.2.2.25.2.8), con medidas de seguridad razonables (Ley, art. 4 lit. g). → Los datos crudos se guardan en Drive y se borran al terminar la Fase 3.

### J. Publicación del repositorio (Ley, art. 4 lit. f)

- [x] El repositorio es privado y compartido con el docente, o es público y no contiene datos personales y la licencia de los datos permite redistribuirlos. → El repositorio es público (https://github.com/Jagaba2507/centinela-cafe-MLP) y no contiene datos personales. No redistribuye las imágenes ni las anotaciones: la carpeta `datos/` va en `.gitignore`.
- [x] Si los datos no se pueden redistribuir, el repositorio trae el script de descarga desde la fuente primaria; la carpeta de datos va en `.gitignore`. → La carpeta `datos/` va en `.gitignore` y `scripts/descargar_datos.py` descarga RoCoLe del DOI.
- [x] Las salidas del cuaderno (`df.head()`, ejemplos de imágenes, capturas) no muestran registros con datos personales. → La prueba de acoplamiento solo carga `RoCoLe-classes.xlsx` y de las exportaciones de Labelbox imprime solo la huella SHA-256. El cuaderno 01 lee `RoCoLE-json.json` quedándose con `External ID` y el polígono; sus salidas muestran solo conteos de polígonos, nunca el correo del anotador.

---

Fuente: NASA POWER

Regla de la Fase 1: sin personas identificables. Solo se usan datos públicos, agregados o anonimizados por la fuente oficial. «Ley» = Ley 1581 de 2012; «DUR» = Decreto 1074 de 2015, que compila el Decreto 1377 de 2013.

**Resultado** (se marca uno):

- [x] Sin datos de personas.
- [ ] Datos de personas anonimizados por la fuente.
- [ ] Datos personales o sensibles → no admisibles en la Fase 1; en fases posteriores requieren el visto bueno del docente antes de modelar.

### A. ¿Hay datos personales? (Ley, art. 3 lit. c)

- [x] Se revisaron todas las columnas, imágenes y metadatos en busca de identificadores directos (nombre, documento, correo, teléfono, dirección, número de cuenta, contrato, NIU, matrícula, placa, rostro, voz). → Series meteorológicas por coordenadas, sin identificadores de personas.
- [x] Se revisaron los identificadores indirectos, que combinados permiten señalar a alguien: coordenadas exactas, fecha + municipio pequeño, edad + sexo + institución, metadatos EXIF/GPS de fotos. → La coordenada corresponde a un centro de investigación, no a una persona.
- [x] Un identificador seudonimizado (p. ej., un NIU o un documento cifrado) se trata como dato personal: sigue siendo «asociable» a la persona. → No hay identificadores de personas.

### B. ¿Hay datos sensibles? (Ley, art. 5)

- [ ] Si los hay, la base es una de estas dos: autorización explícita del titular (art. 6 lit. a; DUR 2.2.2.25.2.3) o finalidad científica o estadística con supresión de identidad (art. 6 lit. e). En este curso, la regla práctica es usar solo conjuntos anonimizados por la fuente oficial. → No aplica.
- [ ] Imágenes médicas y conteos de salud (p. ej., SIVIGILA): se declaran como datos de salud y no se cruzan con fuentes que permitan reidentificar. → No aplica.

### C. ¿Hay niños, niñas o adolescentes? (Ley, art. 7; DUR 2.2.2.25.2.9)

- [ ] Si los titulares pueden ser menores (p. ej., pruebas de Estado escolares, matrícula, registros pediátricos), solo se usan datos públicos o anonimizados y agregados de fuente oficial. No se recolectan datos propios de menores en este proyecto. → No aplica.

### D. Base legal o autorización para datos de terceros

- [x] Fuente pública oficial: se citan sus términos de uso. Que algo esté «en internet» no lo convierte en dato público (DUR 2.2.2.25.2.2: los datos de fuentes de acceso público solo pueden tratarse libremente si «por su naturaleza, sean datos públicos»). → Datos públicos de la NASA, de libre uso, con reconocimiento solicitado.
- [ ] Datos propios o de una organización (finca, cooperativa, empleador): hay autorización previa, expresa e informada del titular o permiso escrito de la entidad (Ley, arts. 3 lit. a y 9; DUR 2.2.2.25.2.4: escrita, oral o por conducta inequívoca, «en ningún caso el silencio»), y se conserva la prueba (DUR 2.2.2.25.2.5). En la Fase 1, además, con las salvaguardas de los datos propios no queda ninguna persona identificable. → No aplica.
- [ ] Datos de un empleador: además, hay permiso para usarlos fuera de la empresa y se respeta su confidencialidad (Ley, art. 4 lit. h). → No aplica.

### E. Finalidad (Ley, art. 4 lit. b)

- [x] Finalidad declarada: «uso académico para entrenar y evaluar un modelo en el curso; no se toman decisiones sobre personas identificadas».

### F. Anonimización y riesgo de reidentificación

- [ ] Se eliminaron los identificadores directos y se generalizaron los indirectos (p. ej., coordenadas → vereda o municipio; fecha → semana o mes; edad → rangos). → No aplica.
- [ ] Se borraron los metadatos EXIF/GPS de las imágenes. → No aplica: no hay imágenes.
- [x] Prueba de reidentificación respondida por escrito: «¿podría alguien identificar a una persona combinando estas columnas con información pública?». Las celdas con conteos muy pequeños (p. ej., 1 caso por municipio y semana) no se publican sin agregar. → No: no hay personas en la serie.

### G. Licencia de uso (de cada fuente, verificada en la fuente primaria)

- [x] Nombre y versión de la licencia, con el enlace donde se verificó (p. ej., «CC BY 4.0, ficha DataCite del DOI»). → Datos NASA de libre uso, documentación de la fuente.
- [x] Obligaciones anotadas: BY = atribuir e indicar los cambios (p. ej., «características tabulares derivadas de RoCoLe»); SA = los derivados redistribuidos, y en algunos casos los modelos entrenados (PlantVillage), van con la misma licencia; NC = sin uso comercial (pertinente si el cliente es una empresa); ND = sin obras derivadas. → Reconocimiento: «The data was obtained from the National Aeronautics and Space Administration (NASA) Langley Research Center (LaRC) Prediction of Worldwide Energy Resource (POWER) Project funded through the NASA Earth Science/Applied Science Program».
- [x] Se cumplen los términos del portal (registro, prohibición de reidentificar, cita obligatoria). → Se incluye el reconocimiento solicitado.

### H. Transferencia o transmisión internacional (Colab, Drive, GitHub, asistentes de IA)

- [x] Se sabe que estos servicios procesan los datos fuera de Colombia (Ley, art. 26; DUR 2.2.2.25.1.3, nums. 4–5, y 2.2.2.25.5.1). Aunque el país de destino figure en la lista de la SIC (Circular Única, Título V, num. 3.2), se exige responsabilidad demostrada.
- [x] A Colab, Drive y GitHub solo se suben datos sin personas identificables (públicos, anonimizados o agregados).
- [x] A los asistentes de IA no se les pegan registros reales con datos personales: solo el esquema o filas sintéticas. → Solo el esquema.

### I. Minimización y conservación

- [x] Solo se descargan y conservan las columnas necesarias para el problema (DUR 2.2.2.25.2.1). → Solo T2M, RH2M y PRECTOTCORR para el sitio y la ventana declarados.
- [x] Se declara dónde se guardan los datos crudos y que se borran al terminar el curso o la Fase 3 (DUR 2.2.2.25.2.8), con medidas de seguridad razonables (Ley, art. 4 lit. g). → El CSV se guarda en Drive y se borra al terminar la Fase 3.

### J. Publicación del repositorio (Ley, art. 4 lit. f)

- [x] El repositorio es privado y compartido con el docente, o es público y no contiene datos personales y la licencia de los datos permite redistribuirlos. → El repositorio es público y la serie de NASA POWER no contiene datos personales. El CSV no se sube: se regenera desde la API.
- [x] Si los datos no se pueden redistribuir, el repositorio trae el script de descarga desde la fuente primaria; la carpeta de datos va en `.gitignore`. → `scripts/descargar_datos.py` y el cuaderno descargan la serie mensual y la diaria desde la API.
- [x] Las salidas del cuaderno (`df.head()`, ejemplos de imágenes, capturas) no muestran registros con datos personales.

**Declaración.** Lo consignado en este checklist es verdadero y se revisó para cada fuente de la Propuesta.

| Integrante | Firma | Fecha (AAAA-MM-DD) |
| --- | --- | --- |
| Jaime Andres Garcia Barros | Andres Garcia| 2026-11-02 |
| Adrian Felipe Grateron Ramirez |Adrian Felipe Grateron|2026-11-02|
| Jhonatan Smith Doncel Murillo | Jhonatan Doncel | 2026-11-02 |
