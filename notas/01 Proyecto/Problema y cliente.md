# Problema y cliente

**En una frase:** el sistema le dice al técnico de extensión qué hojas de café robusta revisar primero porque podrían tener roya.

Volver a [[00 Inicio]] · fuente: [[propuesta-de-datos-fase1]] (secciones 1 y 7)

- **Evento de riesgo:** roya del café (*Hemileia vastatrix*).
- **Cliente:** técnicos de extensión que acompañan a pequeños productores de robusta.
- **Objetivo binario (Fase 1):** «hoja con roya: sí/no». La clase positiva agrupa los niveles 1 a 4 y la negativa es «sana» ([[Registro de decisiones#D03]]).
- **Error más costoso:** omitir el nivel 1, que es cuando todavía se contiene el brote. El costo se fija en 5·FN + FP ([[Registro de decisiones#D08]]).
- **Uso previsto:** la alerta dispara una visita de verificación, nunca una fumigación automática ([[@guioespanol2021marco]], informe de la Fase 1, sección 5).
- **Alcance:** un solo sitio en Ecuador, robusta y una sola cámara. No vale para el arábica colombiano sin validarlo con fotos locales (Propuesta, sección 7).
