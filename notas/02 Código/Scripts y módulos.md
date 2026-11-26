# Scripts y módulos

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `scripts/ y src/`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Volver a [[00 Inicio]]


## `scripts/descargar_datos.py`

Descarga las fuentes del Proyecto Centinela del Café desde su productor primario.

- Funciones: `sha256`, `descargar_rocole`, `descargar_power`, `descargar_power_diario`

## `scripts/generar_figura1.py`

Regenera la Figura 1 sin ejecutar todo el cuaderno.


## `scripts/generar_vault.py`

Genera las notas automáticas del vault de Obsidian a partir de los archivos reales del proyecto.

- Funciones: `salidas`, `escribir`, `limpiar`, `mapa_cuaderno`, `mapa_scripts`, `n`, `notas_resultados`, `leer_csv`, `tabla_md`, `notas_resultados_fase2`, `delatex`, `leer_bib`, `notas_referencias`

## `scripts/verificar_ajustes_fase1.py`

Verificación de los ajustes a la Fase 1 (revisión del 2026-11-14).

- Funciones: `buscar_fotos`, `verificar_fechas`, `verificar_etiquetas`

## `src/figuras.py`

Figuras compartidas entre el cuaderno de la Fase 1 y los scripts del informe.

- Funciones: `efecto_d`, `bootstrap_d`, `figura_eda`

## `informe/generar_informe.py`

Genera informe/Informe_Fase1.pdf a partir de resultados/resultados.json y resultados/figuras/.

- Funciones: `n`, `pct`, `miles`, `P`, `figura`, `tabla`, `numerar`

## `informe/generar_informe_fase2.py`

Genera informe/Informe_Fase2.pdf a partir de resultados/fase2/ y del cuaderno 02 ejecutado.

- Funciones: `buscar`, `n`, `pct`, `miles`, `sci`, `met_b`, `P`, `figura`, `tabla`, `numerar`

## `informe/generar_visual_cliente_fase2.py`

Genera las visualizaciones comentadas para el cliente: informe/Visualizaciones_Cliente_Fase2.pdf.

- Funciones: `n`, `P`, `figura`, `pie`
