# Clave de alineación

**En una frase:** cada foto se une con el clima de su sitio y de su día de toma, pero como todas las fotos caen en 5 días, el clima casi no distingue una hoja de otra.

Volver a [[00 Inicio]] · fuente: [[propuesta-de-datos-fase1]] (sección 5 y anexo A) · cuaderno: [[Cuaderno 00 · Prueba de acoplamiento]]

- **Clave:** (sitio, día de toma) = (CIIDEA–ESPAM MFL, fecha EXIF `DateTimeOriginal`).
- **Ventana sin mirar el futuro:** el clima del día y los 14 días previos a la toma.
- **Salvedad:** hay 5 días de toma y el 76,2 % de las fotos se tomó el 10 y el 11 de abril de 2019, así que el clima se comporta casi como una constante.
- La proporción con roya no depende del día (χ² = 7,9, p = 0,095), pero la severidad sí cambia entre días.
- **Riesgo en la Fase 2:** el vector del clima puede actuar como una etiqueta del día, lo que sería una fuga de datos. Por eso la fusión incluye un control con solo el día ([[Rama C · Fusión]]).
- El enunciado de la Fase 2 acepta esta alineación si se declara con sus limitaciones.
