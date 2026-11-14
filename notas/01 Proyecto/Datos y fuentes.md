# Datos y fuentes

**En una frase:** fotos de hojas de RoCoLe (descargadas del DOI, no de Kaggle) y clima diario de NASA POWER para el mismo sitio.

Volver a [[00 Inicio]] · fuentes: [[propuesta-de-datos-fase1]] (secciones 3 y 4, anexo B) · cifras: [[Resultados de la Fase 1]]

## RoCoLe v2 · imagen ([[@parragaalava2019rocole]], [[@parragaalava2019data]])
- 1.560 fotos de 390 plantas (4 por planta: haz y envés), tomadas en CIIDEA–ESPAM MFL, Calceta, Ecuador.
- Etiquetas: 791 sanas, 344 con roya de nivel 1, 166 de nivel 2, 62 de nivel 3, 30 de nivel 4 y 167 con ácaro rojo.
- Fecha de toma en el EXIF de todas las fotos (5 días entre el 2019-04-09 y el 2019-05-02) y ninguna con GPS.
- Polígono de la hoja anotado en Labelbox. El campo `Created By` (correo del anotador) se descarta al cargar.
- Licencia CC BY 4.0. Archivo `RoCoLe.zip` de 2.245,6 MB (SHA-256 `31daa765…`). Existe un espejo en Kaggle de unos 406 MB que **no** se usa.
- **Ruido de etiqueta:** 28 pares duplicados con etiquetas distintas ([[Ajustes a la Fase 1]]).

## NASA POWER · serie ([[@nasa2026power]])
- Variables T2M, RH2M y PRECTOTCORR, comunidad AG, punto (lat −0,834206, lon −80,177159).
- Hoy el CSV diario cubre del 2019-03-10 al 2019-05-02. **En la Fase 2 hay que ampliarlo a 1.000 días o más** ([[Rama B · LSTM y GRU]]).
- Datos de libre uso con el reconocimiento que solicita la NASA (Propuesta, anexo C).

## Protección de datos
- No hay personas identificables ([[@congreso2012ley1581]], [[@mincomercio2015decreto1074]]). Las imágenes y los CSV crudos no se suben al repositorio (`datos/` está en `.gitignore`).
