# Informe técnico-ético · Fase 1

PDF de máximo 4 páginas sin contar las referencias, en APA 7, con cinco secciones:

1. Problema y cliente
2. Datos
3. Modelo y entrenamiento
4. Resultados y errores (falsos negativos y falsos positivos)
5. Decisión recomendada y riesgos éticos

## Cómo se genera

`generar_informe.py` construye `Informe_Fase1.pdf` a partir de `resultados/resultados.json` y `resultados/figuras/`, que escribe `01_centinela_fase1_mlp.ipynb`. No hay cifras escritas a mano:

```bash
python informe/generar_informe.py
```

`borrador-informe-fase1.md` es el borrador previo de las secciones 1 y 2.
