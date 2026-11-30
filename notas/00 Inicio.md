# Centinela del Café · mapa del proyecto

**En una frase:** este vault conecta cada decisión del proyecto con el código, el resultado y la fuente que la respaldan, para poder explicarla en la sustentación sin inventar nada.

> [!tip] Regla del vault
> Toda afirmación lleva su respaldo: una celda del cuaderno, un archivo de `resultados/` o una cita `[[@clave]]`. Si no hay respaldo, se escribe como **hipótesis** o como **pregunta abierta**.

## Empezar aquí
- [[Cómo usar este vault]]: Obsidian y Zotero paso a paso
- [[Problema y cliente]] · [[Datos y fuentes]] · [[Clave de alineación]]
- [[Registro de decisiones]]: qué se decidió, cuándo y con qué evidencia
- [[Glosario]]

## Código (generado desde los archivos reales)
- [[Cuaderno 00 · Prueba de acoplamiento]]
- [[Cuaderno 01 · Fase 1 MLP]]
- [[Cuaderno 02 · Fase 2 multimodal]]
- [[Scripts y módulos]]

## Resultados de la Fase 1
- [[Resultados de la Fase 1]] · [[Decisiones del EDA]]
- [[Figura 1 · discusión]] · [[Figura 1 · cifras]]
- [[Ajustes a la Fase 1]]

## Fase 2
- [[Plan de la Fase 2]] · [[Resultados de la Fase 2]]
- [[Rama A · CNN]] · [[Rama B · LSTM y GRU]] · [[Rama C · Fusión]]
- Entregables: `informe/Informe_Fase2.pdf`, `informe/Visualizaciones_Cliente_Fase2.pdf`, pesos en `checkpoints/fase2/`
- [[Preguntas abiertas]]

## Fase 3
- [[Plan de la Fase 3]] · [[Resultados de la Fase 3]] · datos para Colab: `python scripts/preparar_datos_fase3.py`

## Uso de IA
- [[Bitácoras de IA]]

## Referencias
- [[Referencias]]: una nota por fuente, enlazada con Zotero

## Mantener el vault al día
```bash
python scripts/generar_figura1.py   # Figura 1 y sus cifras
python scripts/generar_vault.py     # mapas del código, resultados y notas de referencias nuevas
```
