# Registro de decisiones

**En una frase:** cada decisión del proyecto, con la fecha, la evidencia que la respalda y dónde vive en el código.

Volver a [[00 Inicio]] · nuevas decisiones con [[Plantilla · Decisión]] · decisiones del EDA en [[Decisiones del EDA]]

| ID | Fecha | Decisión | Evidencia o fuente | Dónde vive |
| --- | --- | --- | --- | --- |
| D01 | 2026-10-31 | Fuentes: RoCoLe v2 + NASA POWER (no Copernicus ni Kaggle). | Bitácora de la Fase 1, entrada 1; Propuesta, sección 3 | `scripts/descargar_datos.py` |
| D02 | 2026-10-31 | Excluir las 167 hojas con ácaro rojo (otra plaga). Se mantiene en la Fase 2. | Propuesta, sección 1; decisión del equipo ratificada el 2026-11-14 | Cuaderno 01, §0 `CLASE_EXCLUIDA` |
| D03 | 2026-10-31 | Objetivo binario: roya (niveles 1–4) frente a sana. | Propuesta, sección 1 | Cuaderno 01, §1.4 |
| D04 | 2026-10-31 | Clave por muestra (sitio, día EXIF), no agregada. | Bitácora de la Fase 1, entradas 2 y 5; [[Clave de alineación]] | Cuaderno 00, §3–5 |
| D05 | 2026-11-07 | Partición 70/15/15 estratificada y agrupada por planta ∪ duplicados. | Bitácora de la Fase 1, entrada 16 (auditoría inducida) | Cuaderno 01, §4; `resultados/particion.csv` |
| D06 | 2026-11-07 | No rotar las fotos por EXIF: los polígonos están en píxeles sin rotar. | Bitácora de la Fase 1, entrada 17 | Cuaderno 01, §1.2 y §2 |
| D07 | 2026-11-07 | Aplanar cada foto en 19 rasgos dentro del polígono de la hoja. | Cuaderno 01, §2 | `rasgos_foto` |
| D08 | 2026-11-07 | Costo FN = 5 y FP = 1; umbral elegido en validación y prueba evaluada una sola vez. | Bitácora de la Fase 1, entrada 18 (supuesto declarado) | Cuaderno 01, §8 |
| D09 | 2026-11-07 | Modelo final: el de menor costo y, si hay empate práctico, el de menos parámetros. | Bitácora de la Fase 1, entrada 20; `resultados/seleccion_modelo.csv` | Cuaderno 01, §7.3 |
| D10 | 2026-11-14 | Corregir la lectura EXIF, documentar las etiquetas contradictorias y la redacción de la línea base. | [[Ajustes a la Fase 1]]; bitácora de la Fase 2, entradas 1 a 3 | Cuaderno 01, §1.2 y §1.3 |
| D11 | 2026-11-14 | Rehacer la Figura 1 con tamaño del efecto y señal por severidad, y discutirla. | Observación del docente; [[Figura 1 · discusión]] | `src/figuras.py` |
| D12 | 2026-11-14 | La Fase 2 se trabaja entre los 3 integrantes. | Decisión del equipo. **Pendiente:** guardar la confirmación escrita del docente (la ficha dice «individual») | — |
| D13 | 2026-11-14 | Fusión: Opción 1, por hoja con ablación honesta y control del día. | Decisión del equipo; [[Rama C · Fusión]] | Fase 2 (por implementar) |
| D14 | 2026-11-14 | Trazabilidad con un vault de Obsidian y referencias en Zotero. | Observación del docente; [[Cómo usar este vault]] | `notas/`, `referencias/` |

## Decisiones pendientes
Ver [[Preguntas abiertas]].
