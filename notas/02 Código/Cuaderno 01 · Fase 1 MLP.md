# Cuaderno 01 · Fase 1 MLP

> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `01_centinela_fase1_mlp.ipynb`.
> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.


Archivo: `01_centinela_fase1_mlp.ipynb` · 62 celdas · volver a [[00 Inicio]]


## 0. Configuración

*se fijan las semillas y las rutas para que cualquier persona obtenga los mismos resultados.*

- Celdas: 1–2
- Define: `fijar_semillas`, `buscar_rocole`, `guardar_fig`

## 1. Datos crudos

*se cargan las fotos y sus etiquetas, se protege el dato personal del anotador y se buscan fotos repetidas.*

- Celdas: 3–10
- Subsecciones: 1.2 Metadatos: planta, cara, fecha EXIF y celular · 1.3 Duplicados · 1.4 Objetivo binario y huella de crudeza
- Define: `sha256`, `leer_meta`, `dhash`, `raiz`, `unir`
- Escribe: `duplicados.csv`, `eda_clases.png`

## 2. De foto a tabla: los 19 rasgos

*cada foto se convierte en 19 números que describen el color y las manchas de la hoja.*

- Celdas: 11–14
- Define: `rasgos_foto`, `vista_mascara`
- Escribe: `mascaras_ejemplo.png`

## 3. Análisis exploratorio y decisiones

*se revisa cómo se comportan esos números y cada hallazgo se convierte en una decisión.*

- Celdas: 15–22
- Subsecciones: 3.1 Confusores: día, celular y cara
- Define: `cramer_v`
- Escribe: `eda_resumen_rasgos.csv`, `eda_distribuciones.png`, `figura1_resumen.json`, `eda_correlaciones.png`, `eda_confusores.csv`, `eda_decisiones.csv`

## 4. Partición, escalado y líneas base

*las fotos se separan en tres grupos sin que una planta quede en dos de ellos. Luego se calculan las reglas simples contra las que se compara el modelo.*

- Celdas: 23–26
- Subsecciones: 4.1 Líneas base comprometidas en la Propuesta
- Define: `metricas`, `umbral_por_costo`
- Escribe: `particion.csv`

## 5. Arquitectura del MLP

*se define una red neuronal pequeña, de dos capas, que entrega una puntuación de riesgo por hoja.*

- Celdas: 27–28
- Define: `MLP`, `__init__`, `forward`

## 6. Bucle de entrenamiento explícito

*la red aprende repitiendo cinco pasos en cada época. Se guarda la versión que mejor funciona con fotos que no ha visto.*

- Celdas: 29–30
- Define: `a_tensor`, `entrenar`, `graficar_curvas`
- Escribe: `curva_R0_base.png`

## 7. Capacidad, sobreajuste y regularización

*se prueba qué tamaño de red conviene, se provoca a propósito que la red memorice y se corrige.*

- Celdas: 32–40
- Subsecciones: 7.2 Inducir el sobreajuste y corregirlo (C3) · 7.3 Elección del modelo final: el más eficiente · 7.4 Curva de aprendizaje: ¿más datos de entrenamiento ayudarían?
- Define: `subconjunto_por_grupos`, `sobreajusta`, `probabilidades`
- Escribe: `curvas_capacidad.png`, `verificacion_sobreajuste.csv`, `curva_R1_sobreajuste.png`, `curvas_regularizacion.png`, `tabla_corridas.csv`, `seleccion_modelo.csv`, `centinela_fase1_final.pt`, `curva_aprendizaje.csv`, `curva_aprendizaje.png`

## 8. Umbral en validación y evaluación única en prueba

*se elige el punto de corte de la alerta según el costo de cada error. Luego el modelo se mide una sola vez en fotos nuevas.*

- Celdas: 41–46
- Subsecciones: 8.1 ¿El MLP le gana a la línea base del escalar crudo?
- Escribe: `umbral_validacion.png`, `metricas_prueba.csv`, `matriz_confusion_prueba.png`

## 9. Análisis de errores y ética

*se revisa en qué hojas se equivoca el modelo y qué decisión le conviene al técnico.*

- Celdas: 48–50
- Subsecciones: 9.2 Reflexión ética y decisión para el cliente
- Escribe: `errores_por_severidad.csv`, `errores_por_dia.csv`, `errores_por_cara.csv`, `galeria_errores.png`, `importancia_permutacion.png`

## 10. Auditoría de las recomendaciones de la IA

*se revisan las recomendaciones de la IA que tenían errores, cómo se detectaron y cuánto afectaban al modelo.*

- Celdas: 52–58
- Subsecciones: 10.B Error real (bitácora, entradas 2 y 5): «RoCoLe no tiene fecha por imagen» · 10.C Recomendación inducida y declarada: partición aleatoria por foto
- Define: `evaluar_en_val`
- Escribe: `auditoria_lab.csv`, `auditoria_particion.csv`

## 11. Resumen y exportación

*se guardan todas las cifras en un archivo del que sale el informe.*

- Celdas: 60–61
- Define: `limpio`
- Escribe: `resultados.json`
