"""Genera las notas automáticas del vault de Obsidian a partir de los archivos reales del proyecto.

El vault es la carpeta raíz del repositorio (ábrela con Obsidian → «Abrir carpeta como vault»).
Las notas viven en notas/. Este script solo escribe en tres subcarpetas:

  notas/02 Código/      ← un mapa por cuaderno: secciones, funciones, archivos que escribe
  notas/03 Resultados/  ← cifras de resultados/resultados.json y figura1_resumen.json
  notas/05 Referencias/ ← una nota de literatura por entrada de referencias/centinela.bib
                          (solo crea las que faltan: nunca pisa lo que el equipo escribió)

Las notas de 02 y 03 se regeneran siempre y llevan el aviso «generada automáticamente».
Así el vault no puede contradecir al código: si el cuaderno cambia, se vuelve a correr el script.

Uso:  python scripts/generar_vault.py
"""
import csv
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTAS = os.path.join(RAIZ, "notas")
AVISO = ("> [!info] Generada automáticamente por `scripts/generar_vault.py` a partir de `{fuente}`.\n"
         "> No la edites a mano: tus comentarios van en las notas de `01 Proyecto` o `04 Fase 2`.\n\n")

CUADERNOS = {
    "00_prueba_acoplamiento.ipynb": "Cuaderno 00 · Prueba de acoplamiento",
    "01_centinela_fase1_mlp.ipynb": "Cuaderno 01 · Fase 1 MLP",
    "02_centinela_fase2_multimodal.ipynb": "Cuaderno 02 · Fase 2 multimodal",
    "03_centinela_fase3_pipeline_despliegue.ipynb": "Cuaderno 03 · Fase 3 pipeline y despliegue",
}
ESCRITORES = re.compile(r"to_csv\(|savefig\(|torch\.save\(|guardar_fig\(|figura_eda\(|graficar_curvas\(|json\.dump\(")
ARCHIVO = re.compile(r'["\']([\w\-./{}]+\.(?:csv|png|json|pth|pt|pdf))["\']')
ESCRITURA_OPEN = re.compile(r'open\([^\n]*?["\']([\w\-./{}]+\.(?:csv|json|txt))["\'][^\n]*?["\']w["\']')


def salidas(src):
    """Archivos que escribe una celda: el primer nombre de archivo literal después de cada llamada que escribe."""
    encontrados = []
    for m in ESCRITORES.finditer(src):
        if m.group(0) == "json.dump(":
            continue                                     # el archivo lo nombra el open(..., "w") de abajo
        prof, fin = 1, m.end()                              # el nombre se busca solo dentro de los paréntesis de la llamada
        while fin < len(src) and prof:
            prof += {"(": 1, ")": -1}.get(src[fin], 0); fin += 1
        a = ARCHIVO.search(src, m.end(), fin)
        if a:
            encontrados.append(a.group(1))
    encontrados += ESCRITURA_OPEN.findall(src)
    return encontrados


def escribir(ruta, texto):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def limpiar(nombre):
    return re.sub(r'[\\/:*?"<>|#^\[\]]', "", nombre).strip()


# ------------------------------------------------------------------ 02 Código
def mapa_cuaderno(archivo, titulo):
    nb = json.load(open(os.path.join(RAIZ, archivo), encoding="utf-8"))
    secciones, actual = [], None
    for i, c in enumerate(nb["cells"]):
        src = "".join(c["source"])
        if c["cell_type"] == "markdown":
            m = re.match(r"^(#{2,3})\s+(.+)", src.strip())
            if m and m.group(1) == "##":
                actual = {"titulo": m.group(2).strip(), "celdas": [i], "frase": "", "funciones": [],
                          "salidas": [], "subsecciones": []}
                secciones.append(actual)
            elif m and actual is not None:
                actual["subsecciones"].append(m.group(2).strip())
            if actual is not None:
                f = re.search(r"\*\*En una frase:\*\*\s*(.+)", src)
                if f and not actual["frase"]:
                    actual["frase"] = f.group(1).strip()
        elif actual is not None:
            actual["celdas"].append(i)
            actual["funciones"] += re.findall(r"^\s*(?:def|class)\s+(\w+)", src, flags=re.M)
            actual["salidas"] += salidas(src)
    lineas = [f"# {titulo}\n", AVISO.format(fuente=archivo),
              f"Archivo: `{archivo}` · {len(nb['cells'])} celdas · volver a [[00 Inicio]]\n"]
    for s in secciones:
        celdas = f"{s['celdas'][0]}–{s['celdas'][-1]}" if len(s["celdas"]) > 1 else str(s["celdas"][0])
        lineas.append(f"\n## {s['titulo']}\n")
        if s["frase"]:
            lineas.append(f"*{s['frase']}*\n")
        lineas.append(f"- Celdas: {celdas}")
        if s["subsecciones"]:
            lineas.append("- Subsecciones: " + " · ".join(s["subsecciones"]))
        if s["funciones"]:
            lineas.append("- Define: " + ", ".join(f"`{f}`" for f in dict.fromkeys(s["funciones"])))
        if s["salidas"]:
            lineas.append("- Escribe: " + ", ".join(f"`{x}`" for x in dict.fromkeys(s["salidas"])))
    escribir(os.path.join(NOTAS, "02 Código", limpiar(titulo) + ".md"), "\n".join(lineas) + "\n")
    return secciones


def mapa_scripts():
    filas = ["# Scripts y módulos\n", AVISO.format(fuente="scripts/ y src/"), "Volver a [[00 Inicio]]\n"]
    for carpeta in ("scripts", "src", "informe"):
        for nombre in sorted(os.listdir(os.path.join(RAIZ, carpeta))):
            if not nombre.endswith(".py"):
                continue
            texto = open(os.path.join(RAIZ, carpeta, nombre), encoding="utf-8").read()
            doc = re.match(r'\s*"""(.*?)"""', texto, flags=re.S)
            resumen = doc.group(1).strip().splitlines()[0] if doc else "(sin docstring)"
            funciones = re.findall(r"^def\s+(\w+)", texto, flags=re.M)
            filas.append(f"\n## `{carpeta}/{nombre}`\n\n{resumen}\n")
            if funciones:
                filas.append("- Funciones: " + ", ".join(f"`{f}`" for f in funciones))
    escribir(os.path.join(NOTAS, "02 Código", "Scripts y módulos.md"), "\n".join(filas) + "\n")


# ------------------------------------------------------------------ 03 Resultados
def n(x, d=3):
    return "–" if x is None else f"{x:.{d}f}".replace(".", ",")


def notas_resultados():
    R = json.load(open(os.path.join(RAIZ, "resultados", "resultados.json"), encoding="utf-8"))
    H = R["huella"]
    t = ["# Resultados de la Fase 1\n", AVISO.format(fuente="resultados/resultados.json"),
         f"Ejecución del cuaderno: {R['fecha_ejecucion']} · semilla {R['semilla']} · "
         f"torch {R['versiones']['torch']} · volver a [[00 Inicio]]\n",
         "## Datos\n",
         f"- Fotos: {H['fotos_totales']} totales, {H['fotos_excluidas_acaro']} con ácaro rojo excluidas, "
         f"{H['fotos_modelo']} en el modelo ({H['sanas']} sanas, {H['roya']} con roya).",
         f"- {H['plantas']} plantas, {H['grupos']} grupos (planta ∪ duplicados), {H['dias_toma']} días de toma, "
         f"{H['celulares']} celulares.",
         f"- Duplicados: {H['fotos_sha_repetido']} fotos con SHA-256 repetido, {H['pares_casi_duplicados']} pares casi "
         f"duplicados. Ver [[Ajustes a la Fase 1]].\n",
         "## Partición\n", "| Subconjunto | Fotos | Plantas | Proporción de roya |", "| --- | --- | --- | --- |"]
    t += [f"| {p['subconjunto']} | {p['fotos']} | {p['plantas']} | {n(p['prop_roya'])} |" for p in R["particion"]]
    t += ["\n## Corridas\n", "| Corrida | Ocultas | Dropout | L2 | N entren. | Época mín. val | Pérdida mín. val | AUC val |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    t += [f"| {c['corrida']} | {c['ocultas']} | {c['dropout']} | {c['weight_decay']} | {c['n_train']} | "
          f"{c['epoca_min_val']} | {n(c['perdida_min_val'], 4)} | {n(c['auc_val'])} |" for c in R["corridas"]]
    t += [f"\n**Modelo final:** {R['modelo_final']['nombre']}. {R['nota_seleccion']}\n",
          f"**Umbral:** {R['umbral']} elegido en validación con costo {R['costos']['FN']}·FN + {R['costos']['FP']}·FP "
          f"(costo en validación {R['costo_val_umbral']}; con 0,5 sería {R['costo_val_05']}).\n",
          "## Prueba (evaluada una sola vez)\n",
          "| Modelo | Exactitud | AUC | Recall roya | Precisión roya | VP | FN | FP | VN | Costo |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    t += [f"| {m['modelo']} | {n(m['exactitud'])} | {n(m['auc'])} | {n(m['recall_roya'])} | {n(m['precision_roya'])} | "
          f"{m['VP']} | {m['FN']} | {m['FP']} | {m['VN']} | {m['costo']} |" for m in R["metricas_prueba"]]
    t += [f"\n> {R['lectura_linea_base']}\n", "## Recall por severidad (prueba)\n",
          "| Grupo | Fotos | Detectadas | Recall o tasa de alerta |", "| --- | --- | --- | --- |"]
    t += [f"| {e['grupo']} | {e['fotos']} | {e['detectadas']} | {n(e['recall_o_tasa_alerta'])} |" for e in R["errores_severidad"]]
    t += ["\n## Auditoría de la IA (con métrica)\n", "| Versión | AUC val | Recall roya val | Costo val |", "| --- | --- | --- | --- |"]
    t += [f"| {a['version']} | {n(a['auc_val'])} | {n(a['recall_roya_val'])} | {a['costo_val']} |" for a in R["auditoria_lab"]]
    escribir(os.path.join(NOTAS, "03 Resultados", "Resultados de la Fase 1.md"), "\n".join(t) + "\n")

    F = json.load(open(os.path.join(RAIZ, "resultados", "figura1_resumen.json"), encoding="utf-8"))
    orden = sorted(F["d"], key=lambda k: -abs(F["d"][k]))
    f = ["# Figura 1 · cifras\n", AVISO.format(fuente="resultados/figura1_resumen.json"),
         "La discusión (qué significa y qué decisiones respalda) está en [[Figura 1 · discusión]].\n",
         "![[resultados/figuras/eda_distribuciones.png]]\n",
         f"- Rasgos con efecto mediano (|d| ≥ 0,5): **{F['n_efecto_mediano']} de {F['n_rasgos']}**",
         f"- Rasgos con |d| < 0,2: **{F['n_efecto_pequeno_o_menos']}**",
         f"- Percentil 90 de las sanas en `pct_amarillo_naranja`: {n(F['p90_sanas_pct'], 3)} % de la hoja",
         f"- Hojas de nivel 1 por debajo de ese percentil: **{n(100 * F['nivel1_bajo_p90_sanas'], 1)} %**",
         f"- Bootstrap: {F['n_rep_bootstrap']} réplicas por grupo, semilla {F['semilla']}\n",
         "| Rasgo | d | IC 95 % |", "| --- | --- | --- |"]
    f += [f"| `{k}` | {n(F['d'][k], 2)} | [{n(F['ic95'][k][0], 2)}; {n(F['ic95'][k][1], 2)}] |" for k in orden]
    f += ["\n| Nivel | Fotos | Sin píxeles color pústula | Mediana (% de la hoja) |", "| --- | --- | --- | --- |"]
    f += [f"| {s['nivel']} | {s['n']} | {n(100 * s['ceros'], 1)} % | {n(s['mediana_pct'], 3)} |" for s in F["por_severidad"]]
    escribir(os.path.join(NOTAS, "03 Resultados", "Figura 1 · cifras.md"), "\n".join(f) + "\n")

    with open(os.path.join(RAIZ, "resultados", "eda_decisiones.csv"), encoding="utf-8") as fh:
        dec = list(csv.DictReader(fh))
    d = ["# Decisiones del EDA\n", AVISO.format(fuente="resultados/eda_decisiones.csv"),
         "Cada hallazgo del análisis exploratorio con la decisión que tomó el equipo. Ver también [[Registro de decisiones]].\n",
         "| Hallazgo | Decisión |", "| --- | --- |"]
    d += [f"| {r['hallazgo']} | {r['decision']} |" for r in dec]
    escribir(os.path.join(NOTAS, "03 Resultados", "Decisiones del EDA.md"), "\n".join(d) + "\n")


def leer_csv(ruta):
    with open(os.path.join(RAIZ, ruta), encoding="utf-8") as fh:
        return list(csv.reader(fh))


def tabla_md(filas, encabezado=None):
    """Tabla Markdown a partir de filas de texto; los decimales se escriben con coma."""
    enc = encabezado or filas[0]
    cuerpo = filas if encabezado else filas[1:]
    fmt = lambda v: v.replace(".", ",") if re.fullmatch(r"-?\d+\.\d+", v) else v
    return "\n".join(["| " + " | ".join(enc) + " |", "|" + " --- |" * len(enc)] +
                     ["| " + " | ".join(fmt(v) for v in f) + " |" for f in cuerpo])


def notas_resultados_fase2():
    ruta_json = os.path.join(RAIZ, "resultados", "fase2", "resultados_fase2.json")
    if not os.path.exists(ruta_json):
        return False
    R = json.load(open(ruta_json, encoding="utf-8"))
    A, B, C = R["rama_a"], R["rama_b"], R["rama_c"]
    t = ["# Resultados de la Fase 2\n", AVISO.format(fuente="resultados/fase2/resultados_fase2.json y sus CSV"),
         f"Ejecución del cuaderno 02: {R['fecha_ejecucion']} · semilla {R['semilla']} · dispositivo {R['dispositivo']} · "
         f"clases {', '.join(R['clases'])} · recorte {R['tam_recorte']} px · volver a [[00 Inicio]] · "
         f"discusión en [[Rama A · CNN]], [[Rama B · LSTM y GRU]] y [[Rama C · Fusión]]\n",
         "## Rama A · CNN\n", "### Arquitecturas\n",
         tabla_md([[a["arquitectura"], n(a["parametros_M"], 2), str(a["capas_conv_lineales"]), str(a["dim_embedding"]),
                    n(a["ms_por_foto_224px"], 1), n(a["imagenet_top1"], 2)] for a in A["arquitecturas"]],
                  ["Arquitectura", "Parámetros (M)", "Capas conv./lineales", "Embedding", "ms por foto (CPU)",
                   "Top-1 ImageNet (%)"]),
         "\n### Extracción de rasgos (FE) frente a ajuste fino (FT), en validación\n",
         tabla_md(leer_csv("resultados/fase2/a_comparacion_val.csv")),
         f"\n**Modelo elegido:** {A['modelo_elegido']}, umbral {n(A['umbral'], 2)} (menor costo 5·FN + FP en validación).\n",
         "### Prueba frente a la Fase 1 (alerta binaria)\n", tabla_md(leer_csv("resultados/fase2/a_prueba_vs_fase1.csv")),
         "\n### Alerta por nivel de severidad (prueba)\n", tabla_md(leer_csv("resultados/fase2/a_errores_severidad.csv")),
         "\n### Tres clases en prueba\n",
         tabla_md([[p["clase"], n(p["precision"]), n(p["recall"]), n(p["f1"]), str(p["fotos"])] for p in A["prueba_por_clase"]],
                  ["Clase", "Precisión", "Recall", "F1", "Fotos"]),
         "\n### Grad-CAM (prueba): ¿la red mira la hoja?\n",
         tabla_md([[c, n(A["gradcam_por_clase"]["energia_en_hoja"][c]), n(A["gradcam_por_clase"]["area_hoja"][c]),
                    n(A["gradcam_por_clase"]["concentracion"][c], 2)] for c in R["clases"]],
                  ["Clase", "Fracción de la atención dentro de la hoja", "Fracción del lienzo que es hoja",
                   "Concentración (veces)"]),
         "\n![[resultados/fase2/figuras/a_gradcam_galeria.png]]\n",
         "## Rama B · Clima\n",
         f"- Serie NASA POWER: {B['serie']['inicio']} a {B['serie']['fin']} ({B['serie']['dias']} días, sin faltantes; "
         f"SHA-256 `{B['serie']['sha256'][:12]}…`).",
         "- Cortes en orden temporal: " + "; ".join(f"{k} {v[0]} a {v[1]}" for k, v in B["cortes"].items()) + ".",
         f"- Ventana de referencia: {B['ventana']} días · ARIMA({B['arima'][0]},0,{B['arima'][1]}) elegido por AIC · "
         f"celda elegida: **{B['celda_elegida']}** · parámetros: "
         + ", ".join(f"{k} {v:,}".replace(",", ".") for k, v in B["parametros"].items()) + ".\n",
         "### Pronóstico de la humedad de mañana (RMSE / MAE en puntos de humedad, MAPE en %)\n",
         tabla_md([f for f in leer_csv("resultados/fase2/b_metricas.csv")[3:]],
                  ["Tramo", "Modelo", "RMSE", "DE RMSE", "MAE", "DE MAE", "MAPE %", "DE MAPE"]),
         "\n### Desvanecimiento del gradiente (ventana de 60 días)\n",
         tabla_md([[k, f"{v:.1e}".replace(".", ",")] for k, v in B["razon_gradiente_antiguo_reciente"].items()],
                  ["Celda", "Gradiente que llega al día más antiguo / al más reciente"]),
         "\n## Rama C · Fusión\n",
         f"- Clase frente a día de toma: χ² = {n(C['clase_vs_dia']['chi2'], 2)}, gl = {C['clase_vs_dia']['gl']}, "
         f"p = {n(C['clase_vs_dia']['p'], 4)}. La severidad depende del día, así que el clima puede actuar como etiqueta del día.\n",
         "### Alineación por día de toma\n", tabla_md(leer_csv("resultados/fase2/c_alineacion_por_dia.csv")),
         "\n### Ablación\n", tabla_md(leer_csv("resultados/fase2/c_ablacion.csv")),
         "\n![[resultados/fase2/figuras/c_ablacion.png]]"]
    escribir(os.path.join(NOTAS, "03 Resultados", "Resultados de la Fase 2.md"), "\n".join(t) + "\n")
    return True


# ------------------------------------------------------------------ 05 Referencias
ACENTOS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "v": "\u030c", "c": "\u0327"}


def delatex(s):
    """Convierte la notación LaTeX que exporta Better BibTeX (Protecci\\'on, {\\~n}, \\v s) a texto Unicode."""
    import unicodedata
    s = re.sub(r"\\([`'^\"~vc])\s*\{?\\?([A-Za-z])\}?",
               lambda m: unicodedata.normalize("NFC", m.group(2).replace("\\i", "i") + ACENTOS[m.group(1)]), s)
    s = s.replace("\\i", "i").replace("--", "–").replace("\\&", "&")
    return re.sub(r"[{}]", "", s).strip()


def leer_bib(ruta):
    """Lee el .bib que exporta Better BibTeX desde Zotero (valores con llaves o sin ellas, p. ej. year = 2019)."""
    texto = open(ruta, encoding="utf-8").read()
    entradas = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", texto, flags=re.S):
        campos = {}
        for k, v in re.findall(r"^\s*(\w+)\s*=\s*(\{.*?\}|[^,\n]+)\s*,?\s*$", m.group(3), flags=re.M | re.S):
            campos[k.lower()] = delatex(v)
        entradas.append({"tipo": m.group(1), "clave": m.group(2).strip(), **campos})
    return entradas


def notas_referencias():
    entradas = leer_bib(os.path.join(RAIZ, "referencias", "centinela.bib"))
    indice = ["# Referencias\n", AVISO.format(fuente="referencias/centinela.bib"),
              "Una nota de literatura por fuente. El nombre de cada nota es la clave de cita de Zotero (Better BibTeX).\n",
              "| Clave | Año | Título | Fase |", "| --- | --- | --- | --- |"]
    for e in entradas:
        nombre = f"@{e['clave']}"
        indice.append(f"| [[{nombre}]] | {e.get('year', '')} | {e.get('title', '')} | {e.get('keywords', '')} |")
        ruta = os.path.join(NOTAS, "05 Referencias", nombre + ".md")
        if os.path.exists(ruta):
            continue                     # nunca pisa una nota que el equipo ya editó
        enlace = f"https://doi.org/{e['doi']}" if e.get("doi") else e.get("url", "")
        nota = ["---", f"citekey: {e['clave']}", f"tipo: {e['tipo']}", f"año: {e.get('year', '')}",
                f"doi: {e.get('doi', '')}", f"etiquetas: [{e.get('keywords', '')}]", "---\n",
                f"# {e.get('title', e['clave'])}\n",
                f"**Autores:** {e.get('author', '').replace(' and ', '; ')}  ",
                f"**Enlace:** {enlace}  ", f"**Abrir en Zotero:** zotero://select/items/@{e['clave']}\n",
                "## Por qué la usamos\n", e.get("note", ""), "\n## Dónde se cita en el proyecto\n", "- \n",
                "## Ideas y citas textuales (con página)\n", "- \n", "Volver a [[Referencias]]"]
        escribir(ruta, "\n".join(nota) + "\n")
    escribir(os.path.join(NOTAS, "05 Referencias", "Referencias.md"), "\n".join(indice) + "\n")
    return len(entradas)


if __name__ == "__main__":
    for archivo, titulo in CUADERNOS.items():
        secs = mapa_cuaderno(archivo, titulo)
        print(f"{titulo}: {len(secs)} secciones")
    mapa_scripts()
    notas_resultados()
    print("Resultados de la Fase 2:", "sí" if notas_resultados_fase2() else "no hay resultados_fase2.json")
    print("Referencias:", notas_referencias())
    print("Vault actualizado en", NOTAS)
