# Ajustes a la Fase 1 · revisión del 2026-11-14

**En una frase:** se corrigieron tres inconsistencias de la Fase 1, y ninguna cambia las cifras del modelo.

Esta carpeta parte de la última versión de GitHub (commit `212e871`, con las firmas de la bitácora). La copia local `centinela-cafe-MLP-main` estaba un poco atrasada.

| N.º | Qué estaba mal | Qué se cambió | ¿Cambia alguna cifra? | Evidencia |
| --- | --- | --- | --- | --- |
| 1 | `leer_meta` (cuaderno 01, sección 1.2) leía primero `DateTime` (tag 306, fecha de modificación) y después `DateTimeOriginal` (tag 36867, fecha de toma). Contradecía la entrada 7 de la bitácora, que dice que ese error se corrigió (en el cuaderno 00 sí estaba bien). | Ahora lee primero `DateTimeOriginal` y deja `DateTime` solo de respaldo. | No: las dos fechas coinciden en las 1.560 fotos y ninguna foto carece de `DateTimeOriginal`. | `resultados/verificacion_fecha_exif.csv` |
| 2 | No se reportaba que hay duplicados con etiquetas distintas: 28 de los 75 pares, y 27 de ellos son el mismo archivo byte a byte. Hay 15 con distinto nivel de roya, 12 en los que una copia dice ácaro rojo y otra no, y 1 sana frente a roya nivel 1 (`C4P13E1.jpg` / `C4P15E1.jpg`). | Nota en la sección 1.3 del cuaderno 01 y tabla con los 28 pares. | No: la partición agrupada ya impedía que esas copias cruzaran subconjuntos. Es ruido de etiqueta del propio RoCoLe, y en la Fase 2 pesa más porque la CNN distinguirá niveles. | `resultados/duplicados_etiqueta_distinta.csv` |
| 3 | El README, la decisión del informe y la presentación decían que la regla de color «rinde igual». En prueba fue mejor: costo 35 frente a 61, AUC 0,958 frente a 0,937. | Redacción corregida en `README.md`, `informe/generar_informe.py` (PDF regenerado, sigue en 4 páginas) y `presentacion_fase1.html`. | No: solo cambia el texto. | — |

Para reproducir la verificación:

```bash
python scripts/verificar_ajustes_fase1.py
```

**El cuaderno 01 se volvió a ejecutar completo el 2026-11-14**, con los ajustes y la nueva Figura 1 (`jupyter nbconvert --execute`). No hubo errores, quedaron sus 13 figuras, y `resultados/resultados.json` es idéntico al del 2026-11-07 en todas las cifras: solo cambian la fecha de ejecución y la Figura 1. Así se confirma que los ajustes no alteran ningún resultado.

## Confirmado por el equipo

- **Estado de la Propuesta de Datos.** El README y el guion la daban como «pendiente de aprobación», mientras que el cuaderno 01 y la bitácora (entrada 3) la daban como aprobada. El equipo confirmó el 2026-11-30 que está aprobada, y el README ya lo dice.
