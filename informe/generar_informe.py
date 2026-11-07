"""Genera informe/Informe_Fase1.pdf a partir de resultados/resultados.json y resultados/figuras/.

Uso (desde la raíz del repositorio, después de ejecutar 01_centinela_fase1_mlp.ipynb):
    python informe/generar_informe.py

Todas las cifras salen del JSON que escribe el cuaderno; no hay números escritos a mano.
"""
import json, os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
                                KeepTogether)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
FIG = os.path.join(RES, "figuras")
SALIDA = os.path.join(RAIZ, "informe", "Informe_Fase1.pdf")

with open(os.path.join(RES, "resultados.json"), encoding="utf-8") as f:
    R = json.load(f)

def n(x, d=3):
    """Número con coma decimal (convención en español)."""
    if x is None: return "–"
    return f"{x:.{d}f}".replace(".", ",")
def pct(x, d=1): return n(100 * x, d) + " %"
def miles(x): return f"{int(x):,}".replace(",", ".")

H = R["huella"]
M = {m["modelo"].split(" (")[0] if m["modelo"].startswith("MLP") and "referencia" not in m["modelo"] else m["modelo"]: m
     for m in R["metricas_prueba"]}
mf = R["metricas_prueba"][0]; m05 = R["metricas_prueba"][1]; mesc = R["metricas_prueba"][2]; mmay = R["metricas_prueba"][3]
fin = R["modelo_final"]; u = R["umbral"]
corr = {c["corrida"]: c for c in R["corridas"]}
r1 = corr["R1_sobreajuste"]
part = {p["subconjunto"]: p for p in R["particion"]}
sev = {e["grupo"]: e for e in R["errores_severidad"]}
conf = {c["variable"]: c for c in R["confusores"]}
alab = R["auditoria_lab"]; apart = R["auditoria_particion"]

# ---------------- estilos ----------------
ss = getSampleStyleSheet()
base = ParagraphStyle("base", parent=ss["Normal"], fontName="Helvetica", fontSize=9, leading=11.6,
                      alignment=TA_JUSTIFY, spaceAfter=4)
h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=11, leading=13, spaceBefore=6,
                    spaceAfter=3, textColor=colors.HexColor("#4E342E"), alignment=0)
tit = ParagraphStyle("tit", parent=base, fontName="Helvetica-Bold", fontSize=14, leading=17, alignment=TA_CENTER)
sub = ParagraphStyle("sub", parent=base, fontSize=8.5, alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
pie = ParagraphStyle("pie", parent=base, fontSize=7.5, leading=9, alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
ref = ParagraphStyle("ref", parent=base, fontSize=8, leading=10, leftIndent=12, firstLineIndent=-12, alignment=0)
celda = ParagraphStyle("celda", parent=base, fontSize=7.5, leading=9, alignment=0, spaceAfter=0)

lead = ParagraphStyle("lead", parent=base, fontName="Helvetica-Oblique", textColor=colors.HexColor("#3E4A41"))
def P(t, e=base): return Paragraph(t, e)
def figura(nombre, ancho_cm, texto):
    ruta = os.path.join(FIG, nombre)
    if not os.path.exists(ruta): return Spacer(1, 1)
    from PIL import Image as PI
    w, h = PI.open(ruta).size
    img = Image(ruta, width=ancho_cm * cm, height=ancho_cm * cm * h / w)
    return KeepTogether([img, P(texto, pie)])
def tabla(filas, anchos, cabecera=True):
    t = Table([[P(str(c), celda) for c in f] for f in filas], colWidths=[a * cm for a in anchos])
    st = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#BBBBBB")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]
    if cabecera: st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFEBE9"))]
    t.setStyle(TableStyle(st)); return t

E = []
E += [P("Centinela del Café: línea base con un perceptrón multicapa para alertar roya en hojas de café", tit),
      P("Informe técnico-ético · Proyecto Centinela · Fase 1 (Módulo 1) · Deep Learning, Maestría en Ciencia de Datos, "
        "Universidad Santo Tomás", sub),
      P("Jaime Andres Garcia Barros · Adrian Felipe Grateron Ramirez · Jhonatan Smith Doncel Murillo · "
        f"ejecución del cuaderno: {R['fecha_ejecucion'][:10]}", sub), Spacer(1, 4)]

# ---------------- 1 ----------------
E += [P("1. Problema y cliente", h1),
      P("La roya del café (<i>Hemileia vastatrix</i>) es un hongo que reduce la cosecha; en sus primeras etapas cubre "
        "una fracción mínima de la hoja y pasa inadvertida. El <b>cliente</b> son los técnicos de extensión rural que "
        "acompañan a pequeños productores de café robusta: necesitan saber qué hojas revisar primero. El sistema responde "
        "una pregunta binaria, <b>«¿esta hoja tiene roya?»</b>: la clase positiva agrupa los cuatro niveles de severidad "
        "porque omitir el nivel 1 es el error más costoso (es cuando el brote aún se contiene), y se excluyen las hojas "
        "con ácaro rojo, que es otra plaga. Para el cliente, un <b>falso negativo</b> deja avanzar la roya y un <b>falso "
        "positivo</b> genera una visita y, en el peor caso, fungicida innecesario. Esta fase entrega una línea base con un "
        "MLP sobre rasgos tabulares de la imagen; la Fase 2 la reemplazará por una CNN y la fusionará con el clima.")]

# ---------------- 2 ----------------
E += [P("2. Datos", h1),
      P(f"En pocas palabras: cada foto de hoja se resume en 19 números de color y manchas, y las fotos se separan de "
        f"modo que ninguna planta aparezca a la vez en el aprendizaje y en la evaluación.", lead),
      P(f"Se usa RoCoLe v2 (Parraga-Alava et al., 2019a, 2019b; CC BY 4.0), descargado del DOI del productor primario "
        f"(no del espejo de Kaggle): {miles(H['fotos_totales'])} fotos de campo de {H['plantas']} plantas de un único "
        f"sitio (CIIDEA, ESPAM MFL, Ecuador), tomadas con {H['celulares']} celulares en {H['dias_toma']} días. Tras "
        f"excluir {H['fotos_excluidas_acaro']} hojas con ácaro rojo quedan {miles(H['fotos_modelo'])}: {H['sanas']} sanas "
        f"({pct(H['sanas']/H['fotos_modelo'])}) y {H['roya']} con roya. La exportación de Labelbox incluye el correo del "
        "anotador; ese campo se descarta al cargar y no aparece en ninguna salida (Ley 1581 de 2012)."),
      P("<b>Aplanamiento de la modalidad imagen.</b> Cada foto se recorta con el polígono de la hoja anotado en RoCoLe "
        "(sin máscara, el suelo domina los promedios) y se resume en 19 rasgos: media y desviación de R, G, B, H, S y V; "
        "proporción de píxeles amarillo-naranja (pústula) y marrones (necrosis); índice ExG; ejes a* y b* de CIELAB; y "
        "dos medidas de textura. Se verificó que las coordenadas del polígono corresponden a los píxeles sin aplicar la "
        "rotación EXIF."),
      P(f"<b>EDA y decisiones.</b> No hay faltantes; las escalas van de centésimas a cientos, por lo que se estandariza "
        f"con un escalador ajustado solo con entrenamiento. Los atípicos (IQR) se concentran en roya avanzada y se "
        f"conservan por ser biológicos. Hay {R['pares_alta_correlacion']} pares de rasgos con |ρ| > 0,9, que se "
        f"conservan. La clase no depende del día (V de Cramér = {n(conf['dia']['V_cramer'],3)}, p = "
        f"{n(conf['dia']['p'],3)}) ni del celular (V = {n(conf['celular']['V_cramer'],3)}); aun así, día, celular y cara "
        f"no entran como rasgos y el error se reporta por día. Se hallaron {H['fotos_sha_repetido']} fotos con huella "
        f"SHA-256 repetida y {H['pares_casi_duplicados']} pares casi idénticos (dHash), incluso entre plantas distintas. "
        f"Por eso la partición 70/15/15 es <b>estratificada y agrupada</b> por planta ∪ duplicados ({H['grupos']} grupos): "
        f"{part['entrenamiento']['fotos']} fotos de entrenamiento, {part['validacion']['fotos']} de validación y "
        f"{part['prueba']['fotos']} de prueba, sin ningún grupo compartido."),
      figura("eda_distribuciones.png", 12.5, "Figura 1. Distribución de los rasgos por clase (ordenados por |d de Cohen|).")]

# ---------------- 3 ----------------
filas_c = [["Corrida", "Ocultas", "Dropout / L2", "N entren.", "Época mín. val", "Pérdida mín. val",
            "Brecha en el mín.", "Brecha final"]]
for c in R["corridas"]:
    filas_c.append([c["corrida"], c["ocultas"], f"{n(c['dropout'],1)} / {c['weight_decay']:g}", c["n_train"],
                    c["epoca_min_val"], n(c["perdida_min_val"], 4), n(c["brecha_en_min"], 4), n(c["brecha_final"], 4)])
filas_s = [["Candidato", "Ocultas", "Parámetros", "Pérdida mín. val", "Época mín.", "Costo val (5·FN+FP)",
            "AUC val", "Empate"]]
for c in R["seleccion_modelo"]:
    filas_s.append([c["candidato"] + (" (elegido)" if c["elegido"] else ""), c["ocultas"], c["parametros"],
                    n(c["perdida_min_val"], 4), c["epoca_min_val"], c["costo_val"], n(c["auc_val"]),
                    "sí" if c["empate_practico"] else "no"])
E += [P("3. Modelo y entrenamiento", h1),
      P(f"En pocas palabras: se usó una red neuronal pequeña que convierte esos 19 números en una probabilidad de roya; "
        f"se probó qué tamaño conviene y se comprobó que, si se le dan pocos datos, memoriza en lugar de aprender.", lead),
      P("El MLP, escrito en PyTorch, apila bloques <i>Linear → ReLU → Dropout</i> (al menos dos capas ocultas) y "
        "termina en <i>Linear(k, 1)</i>, que devuelve un <b>logit</b>; la sigmoide la aplica <i>BCEWithLogitsLoss</i> "
        "en el entrenamiento y <i>torch.sigmoid</i> en la evaluación, de modo que no hay doble sigmoide. La ReLU aporta la "
        "no linealidad: sin ella, las capas colapsan en una sola transformación afín y la frontera sería un hiperplano. "
        "Aquí importa porque la roya no mueve un solo rasgo de forma monótona: el nivel 1 tiene poca lesión amarilla pero "
        "más contraste local, y el nivel 4 mucha lesión y menos verdor. El bucle es explícito (forward → pérdida → "
        "zero_grad → backward → step), con Adam, lote completo, semilla 42 en todas las librerías, puntos de control cada "
        "10 épocas y restauración del estado con menor pérdida de validación."),
      P(f"La corrida base (R0: (16, 8), 50 épocas, lr = 0,01) reduce ambas pérdidas sin sobreajustar. Para elegir la "
        f"capacidad se entrenaron (8, 4), (16, 8) y (64, 32) con Dropout 0,2 y parada temprana, y se aplicó una regla de "
        f"<b>eficiencia</b> en validación: entre los modelos a menos del 2 % de la mejor pérdida y del 5 % del mejor "
        f"costo 5·FN + FP, gana el de menos parámetros (Tabla 1). {R['nota_seleccion']} Para <b>inducir sobreajuste</b> "
        f"se redujo el entrenamiento a {r1['n_train']} fotos y se "
f"usó una red {r1['ocultas']} sin regularización durante {r1['epocas_ejecutadas']} épocas (R1): la validación tocó su mínimo en la época "
        f"{r1['epoca_min_val']} y luego subió mientras el entrenamiento seguía bajando (brecha final "
        f"{n(r1['brecha_final'],3)}). Las correcciones R2 (Dropout 0,5), R3 (red (16, 8)) y R4 (L2 + Dropout 0,3), todas "
        "con parada temprana, se comparan en la Tabla 2 y la Figura 2."),
      tabla(filas_s, [2.4, 1.6, 1.8, 2.2, 1.8, 2.0, 1.6, 1.4]),
      P("Tabla 1. Selección del modelo final en validación.", pie),
      tabla(filas_c, [2.6, 1.5, 1.7, 1.4, 1.7, 1.9, 1.9, 1.7]),
      P("Tabla 2. Corridas. La brecha es pérdida de validación menos pérdida de entrenamiento.", pie),
      figura("curvas_regularizacion.png", 13.5, "Figura 2. Pérdida de validación del sobreajuste (R1) frente a tres "
             "correcciones; el punto marca el mínimo de cada corrida.")]

# ---------------- 4 ----------------
filas_m = [["Modelo (prueba)", "Exactitud", "Precisión roya", "Recall roya", "F1 roya", "Recall sana", "AUC", "FN", "FP"]]
for m in (mf, m05, mesc, mmay):
    filas_m.append([m["modelo"], n(m["exactitud"]), n(m["precision_roya"]), n(m["recall_roya"]), n(m["f1_roya"]),
                    n(m["recall_sana"]), n(m["auc"]), int(m["FN"]), int(m["FP"])])
sev_txt = "; ".join(f"{k.replace(' (recall)','')}: {n(v['recall_o_tasa_alerta'],2)} ({int(v['detectadas'])}/{int(v['fotos'])})"
                    for k, v in sev.items() if k.startswith("roya"))
roya_sev = {k: v for k, v in sev.items() if k.startswith("roya")}
peor = min(roya_sev, key=lambda k: roya_sev[k]["recall_o_tasa_alerta"]).replace(" (recall)", "")
fp_rate = sev.get("sana (tasa de FP)", {}).get("recall_o_tasa_alerta")
E += [P("4. Resultados y errores", h1),
      P(f"En pocas palabras: en hojas nuevas, el modelo detectó {int(mf['VP'])} de {int(mf['VP'] + mf['FN'])} hojas con roya "
        f"y dio {int(mf['FP'])} falsas alarmas en {int(mf['FP'] + mf['VN'])} hojas sanas; una regla simple de color rinde igual.", lead),
      P(f"El umbral se eligió en validación minimizando 5·FN + FP (costo {R['costo_val_umbral']} frente a "
        f"{R['costo_val_05']} con 0,5), resultando <b>u = {n(u,2)}</b>. La prueba se evaluó una sola vez con ese umbral "
        f"(Tabla 3). El MLP alcanza un <i>recall</i> de roya de <b>{n(mf['recall_roya'])}</b> con precisión "
        f"{n(mf['precision_roya'])} y AUC {n(mf['auc'])}, frente a la clase mayoritaria (exactitud {n(mmay['exactitud'])}, "
        f"<i>recall</i> 0) y al escalar crudo amarillo-naranja (<i>recall</i> {n(mesc['recall_roya'])}, exactitud "
        f"{n(mesc['exactitud'])}, {int(mesc['FP'])} falsas alarmas)."),
      P(f"<b>¿Le gana el MLP a la regla de color?</b> {R['lectura_linea_base']} Es decir, con 19 rasgos promediados el MLP "
        f"no supera a la mejor variable sola: la señal útil está casi entera en la presencia de píxeles color pústula. "
        f"Esa variable está muy sesgada ({pct(R['sesgo_pct_amarillo']['ceros_pct'],0)} de ceros, asimetría "
        f"{n(R['sesgo_pct_amarillo']['asimetria'],1)}), y estandarizarla deja casi iguales los valores pequeños que separan "
        f"una hoja sana de una con roya de nivel 1. No se corrigió aquí porque la prueba ya se había usado."),
      tabla(filas_m, [4.6, 1.4, 1.6, 1.4, 1.2, 1.4, 1.1, 0.8, 0.8]),
      P("Tabla 3. Métricas en prueba, por clase, frente a las líneas base comprometidas en la Propuesta.", pie),
      P(f"<b>Falsos negativos ({int(mf['FN'])}) y falsos positivos ({int(mf['FP'])}).</b> Por severidad, el <i>recall</i> "
        f"fue: {sev_txt}; el nivel con menor <i>recall</i> es <b>{peor}</b>. La tasa de alerta en hojas sanas fue "
        f"{n(fp_rate,2)}. Un promedio sobre toda la hoja diluye una lesión pequeña, así que las hojas con pocas pústulas "
        "son las más difíciles para esta línea base: es la limitación esperada del aplanamiento y la razón de pasar a una "
        "CNN sobre la imagen cruda en la Fase 2. La galería de errores del cuaderno muestra los casos concretos de cada "
        "tipo para revisarlos con el cliente."),
      figura("matriz_confusion_prueba.png", 6.2, f"Figura 3. Matriz de confusión en prueba (umbral {n(u,2)}).")]

# ---------------- 5 ----------------
E += [P("5. Decisión recomendada y riesgos éticos", h1),
      P("En pocas palabras: la alerta sirve para decidir qué hojas revisar primero, nunca para fumigar sin que un técnico "
        "lo confirme.", lead),
      P("Con el <i>Marco ético para la inteligencia artificial en Colombia</i> (Guío Español et al., 2021): por el "
        "principio de <b>transparencia y explicación</b>, al cliente se le entregan los falsos negativos y positivos y el "
        "<i>recall</i> por severidad, no solo la exactitud; por el de <b>control humano de las decisiones</b>, la alerta "
        "no dispara una fumigación sino una visita de verificación; y por el de <b>beneficio social</b>, que incluye no "
        "afectar el ambiente, el umbral no se baja sin límite sino donde el costo esperado es mínimo."),
      P(f"<b>Decisión:</b> la alerta se usa solo bajo la política «alerta → verificación en campo antes de aplicar "
        f"fungicida», con el umbral elegido en validación ({n(u,2)} para el MLP). Como en validación la regla de color "
        f"rinde igual que el MLP y es más fácil de explicar al técnico, se le presenta como alternativa transparente, y la "
        f"meta de la Fase 2 queda fijada: superar a ambos, en especial en el <i>recall</i> del nivel 1, que hoy es "
        f"{n(sev.get('roya nivel 1 (recall)',{}).get('recall_o_tasa_alerta'),2)}. Se revisará con los técnicos la razón "
        f"de costos 5:1. <b>Riesgos:</b> (i) sesgo de muestreo: un solo sitio, robusta y pocos celulares; no se debe usar en "
        f"arábica colombiano sin validación local; (ii) no hay subgrupos poblacionales (son hojas), así que se auditó "
        f"la estabilidad por día y por cara; (iii) uso de IA generativa, declarado completo en la "
        f"bitácora: una recomendación de la IA con error, detectada y medida (canales a*/b* leídos sin signo; AUC de "
        f"validación {n(alab[0]['auc_val'])} frente a {n(alab[1]['auc_val'])} corregido) y una recomendación inducida de "
        f"partición por foto ({apart[0]['plantas_train∩prueba']} plantas "
        f"compartidas entre entrenamiento y prueba, AUC {n(apart[0]['auc_prueba'])})."),
      Spacer(1, 4), P("Referencias", h1)]
for r in [
    "Guío Español, A., Tamayo Uribe, E., Gómez Ayerbe, P., &amp; Mujica, M. P. (2021). <i>Marco ético para la inteligencia "
    "artificial en Colombia</i>. Consejería Presidencial para Asuntos Económicos y Transformación Digital.",
    "NASA Langley Research Center. (2026). <i>Prediction of Worldwide Energy Resources (POWER) Project</i> [Conjunto de "
    "datos y API]. https://power.larc.nasa.gov/",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019a). <i>RoCoLe: A robusta coffee leaf images dataset</i> "
    "(Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019b). RoCoLe: A robusta coffee leaf images dataset for "
    "evaluation of machine learning based methods in plant diseases recognition. <i>Data in Brief, 25</i>, 104414. "
    "https://doi.org/10.1016/j.dib.2019.104414",
    "Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J., Chanan, G., ... Chintala, S. (2019). PyTorch: An imperative "
    "style, high-performance deep learning library. <i>Advances in Neural Information Processing Systems, 32</i>.",
    "Congreso de la República de Colombia. (2012). <i>Ley Estatutaria 1581 de 2012, por la cual se dictan disposiciones "
    "generales para la protección de datos personales</i>. Diario Oficial 48.587."]:
    E.append(P(r, ref))

def numerar(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#777777"))
    c.drawRightString(letter[0] - 1.8 * cm, 1.1 * cm, f"Centinela del Café · Fase 1 · página {d.page}"); c.restoreState()

doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.5 * cm,
                        bottomMargin=1.6 * cm, title="Informe técnico-ético · Centinela del Café · Fase 1",
                        author="Garcia Barros, Grateron Ramirez, Doncel Murillo")
doc.build(E, onFirstPage=numerar, onLaterPages=numerar)
print("Informe escrito en", SALIDA)
