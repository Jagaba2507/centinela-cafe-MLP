# Cómo usar este vault (Obsidian + Zotero)

**En una frase:** Obsidian guarda lo que pensamos y decidimos; Zotero guarda las fuentes. Las dos herramientas se conectan por la clave de cita (por ejemplo, `@he2016deep`).

Volver a [[00 Inicio]]

## 1. Abrir el vault en Obsidian
1. Instala Obsidian (https://obsidian.md, gratuito).
2. «Abrir carpeta como vault» y elige la carpeta **`Centinela Cafe Fase 2`**, la raíz del repositorio y no solo `notas/`. Así las notas pueden mostrar las figuras de `resultados/figuras/` y enlazar el README, la Propuesta y las bitácoras reales.
3. La configuración incluida (`.obsidian/`) ya oculta `datos/`, `checkpoints/` y `.git/`, guarda las notas nuevas en `notas/` y usa `notas/Plantillas/` para las plantillas.
4. Usa la **vista de grafo** para ver cómo se conectan las decisiones, el código y las referencias.

## 2. Configurar Zotero
1. Zotero 10.0.8 ya está instalado (2026-11-14, con winget). Opcional: su conector para el navegador (https://www.zotero.org/download/).
2. **Better BibTeX 9.0.77** ya está instalado (Herramientas → Plugins). Para instalarlo en otro computador: descarga el `.xpi` de https://github.com/retorquere/zotero-better-bibtex/releases y usa Herramientas → Plugins → engranaje → «Install Plugin From File…».
3. **Colección «centinela»:** tiene las 15 referencias, verificadas el 2026-11-14 contra Crossref, DataCite, PMLR, NeurIPS y el Gestor Normativo (bitácora de la Fase 2, entradas 7 y 8).
4. **Claves de cita fijas:** cada elemento tiene su clave en el campo «Citation Key» (y como `Citation Key: …` en Extra), igual al nombre de su nota `@clave`. No uses «Refresh BibTeX key», porque cambiaría la clave y rompería los enlaces del vault.
5. **Exportación automática:** la colección se exporta con Better BibTeX y «Keep updated» a `referencias/centinela.bib`. Cada cambio en Zotero reescribe ese archivo solo; luego `python scripts/generar_vault.py` crea la nota de cada referencia nueva.
6. **Si Better BibTeX desaparece** (pasó el 2026-11-26, probablemente con una actualización de Zotero): reinstálalo y vuelve a exportar la colección con «Keep updated» sobre `referencias/centinela.bib`. Las claves de cita se conservan, porque viven en el campo «Citation Key» de Zotero.
7. **Agregar una fuente nueva:** con la varita («Agregar elemento por identificador») pega el DOI solo, por ejemplo `10.17632/c5yvn32dzg.2`, sin rutas de carpetas. Después fija su clave en «Citation Key» con el formato autor + año + palabra (por ejemplo `he2016deep`).

## 3. Conectar Zotero con Obsidian
- El complemento **Zotero Integration** 3.2.1 ya está instalado en el vault (`.obsidian/plugins/`). La primera vez que se abre el vault, Obsidian pregunta si confías en el autor: hay que elegir «Confiar en el autor y activar complementos».
- Está configurado para crear las notas en `notas/05 Referencias/` con el nombre `@clave.md` y la plantilla [[Plantilla · Importación Zotero]].
- **Uso:** con Zotero abierto, presiona Ctrl+P → «Zotero Integration: Nota de literatura Centinela» → elige la referencia. Trae los metadatos y los resaltados del PDF que tengas en Zotero.
- **Ojo:** si la nota `@clave` ya existe, el complemento la reescribe. Solo conserva lo que esté dentro de los bloques `persist` de la plantilla, así que antes de importar copia ahí lo que hayas escrito a mano.
- Este complemento es la versión archivada de la comunidad y su última versión es de 2024. Si deja de funcionar con Zotero 10, las notas siguen creándose con `python scripts/generar_vault.py`.

## 4. Cómo citar
- En las notas: `[[@he2016deep]]`.
- En el informe y el cuaderno: formato APA 7, «(He et al., 2016)», con la entrada completa en Referencias. Zotero genera la referencia APA con clic derecho → «Crear bibliografía» → estilo APA 7.ª.

## 5. Flujo de trabajo sugerido (para el equipo)
1. Antes de cambiar el código, se registra la decisión con la plantilla [[Plantilla · Decisión]].
2. Cada sesión de trabajo (con o sin IA) usa [[Plantilla · Sesión de trabajo]]. Si hubo IA, también se registra en la bitácora del repositorio.
3. Después de ejecutar el cuaderno: `python scripts/generar_vault.py` actualiza los mapas y las cifras.
4. Antes de la sustentación: se recorre el [[Registro de decisiones]]; cada fila debe poder defenderse con su evidencia.

## 6. Qué se sube a GitHub
- Sí: `notas/`, `referencias/centinela.bib` y `.obsidian/app.json`.
- No: `.obsidian/workspace*.json` (ya está en `.gitignore`), que guarda el estado de las pestañas de cada persona.
