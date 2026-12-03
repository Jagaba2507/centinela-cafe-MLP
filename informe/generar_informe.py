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
with open(os.path.join(RES, "figura1_resumen.json"), encoding="utf-8") as f:   # scripts/generar_figura1.py
    F1 = json.load(f)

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
      P("En pocas palabras: el sistema le dice al técnico qué hojas de café revisar primero porque podrían tener roya.", lead),
      P("La roya del café (<i>Hemileia vastatrix</i>) es un hongo que reduce la cosecha. Al inicio cubre una parte "
        "mínima de la hoja y pasa inadvertida."),
      P("El <b>cliente</b> son los técnicos de extensión rural que acompañan a pequeños productores de café robusta. "
        "Para ellos, una roya detectada tarde es cosecha perdida. Una falsa alarma es una visita o un fungicida "
        "innecesario."),
      P("El modelo responde una sola pregunta: <b>«¿esta hoja tiene roya?»</b>. La respuesta «sí» agrupa los cuatro "
        "niveles de severidad, porque omitir el nivel 1 es el error más caro. Las hojas con ácaro rojo se excluyen "
        "porque son otra plaga."),
      P("Esta fase entrega una línea base con un perceptrón multicapa (MLP) sobre rasgos numéricos de cada foto. En la "
        "Fase 2 la reemplazará una red convolucional (CNN) sobre la imagen, combinada con datos de clima.")]

# ---------------- 2 ----------------
E += [P("2. Datos", h1),
      P("En pocas palabras: cada foto se resume en 19 números de color y manchas, y ninguna planta aparece a la vez "
        "en el aprendizaje y en la evaluación.", lead),
      P(f"Los datos son RoCoLe v2 (Parraga-Alava et al., 2019a, 2019b; licencia CC BY 4.0), descargados del DOI del "
        f"productor y no del espejo de Kaggle. Son {miles(H['fotos_totales'])} fotos de campo de {H['plantas']} plantas, "
        f"tomadas en un solo sitio de Ecuador con {H['celulares']} celulares en {H['dias_toma']} días."),
      P(f"Sin las {H['fotos_excluidas_acaro']} hojas con ácaro rojo quedan {miles(H['fotos_modelo'])} fotos: "
        f"{H['sanas']} sanas ({pct(H['sanas']/H['fotos_modelo'])}) y {H['roya']} con roya. Las anotaciones incluyen el "
        f"correo de quien etiquetó; ese campo se borra al cargar (Ley 1581 de 2012)."),
      P("<b>De foto a tabla.</b> Cada foto se recorta con el contorno de la hoja anotado en RoCoLe; sin ese recorte, el "
        "suelo dominaría los promedios. Luego se calculan 19 rasgos: color (RGB, HSV y CIELAB), proporción de píxeles "
        "con tono de pústula o de necrosis, verdor y textura."),
      P(f"<b>Hallazgos y decisiones.</b> No hay faltantes. Las escalas van de centésimas a cientos, así que se "
        f"estandarizan con un escalador ajustado solo con el entrenamiento. Los valores atípicos son roya avanzada y se "
        f"conservan."),
      P(f"La clase casi no depende del día (V de Cramér = {n(conf['dia']['V_cramer'],3)}) ni del celular "
        f"(V = {n(conf['celular']['V_cramer'],3)}). Aun así, ninguno de los dos entra al modelo, y el error se reporta "
        f"por día."),
      P(f"Hay {H['fotos_sha_repetido']} fotos repetidas, en {H['pares_casi_duplicados']} pares que caen en plantas "
        f"distintas. Por eso la partición 70/15/15 se agrupa por planta y por copia ({H['grupos']} grupos). Quedan "
        f"{part['entrenamiento']['fotos']} fotos de entrenamiento, {part['validacion']['fotos']} de validación y "
        f"{part['prueba']['fotos']} de prueba."),
      P(f"<b>Qué muestra la Figura 1.</b> Solo {F1['n_efecto_mediano']} de los {F1['n_rasgos']} rasgos separan las clases "
        f"con un efecto mediano (umbrales de Cohen, 1988): la proporción de píxeles color pústula (d = {n(F1['d']['pct_amarillo_naranja'],2)}) y la "
        f"variación del tono (d = {n(F1['d']['H_std'],2)}). {F1['n_efecto_pequeno_o_menos']} tienen |d| &lt; 0,2. La roya "
        f"no cambia el color promedio de la hoja: le agrega manchas. Por eso la proporción de píxeles color pústula es la "
        f"línea base de escalar crudo, y por eso el MLP no la supera (sección 4)."),
      P(f"El panel B muestra que esa señal crece con la severidad, pero en el nivel 1 la mancha ocupa una mediana del "
        f"{n(F1['por_severidad'][1]['mediana_pct'],2)} % de la hoja, y el {pct(F1['nivel1_bajo_p90_sanas'],0)} de esas "
        f"hojas no supera la línea que deja debajo al 90 % de las sanas. Un promedio sobre toda la hoja diluye una lesión "
        f"tan pequeña: la Fase 2 la buscará con una CNN que localice la pústula."),
      figura("eda_distribuciones.png", 16.5, "Figura 1. A: cuánto separa cada rasgo las hojas sanas de las que tienen "
             "roya (diferencia de medias en desviaciones estándar, con IC 95 % por planta). B: proporción de píxeles color "
             "pústula por nivel de severidad.")]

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
sel = {c["candidato"]: c for c in R["seleccion_modelo"]}
eleg = next(c for c in R["seleccion_modelo"] if c["elegido"])
menor_perd = min(R["seleccion_modelo"], key=lambda c: c["perdida_min_val"])
r0 = corr["R0_base"]; r3 = corr["R3_red_pequena"]
E += [P("3. Modelo y entrenamiento", h1),
      P("En pocas palabras: una red neuronal pequeña convierte los 19 números en una probabilidad de roya. Con pocos "
        "datos, la red memoriza en lugar de aprender, y eso se puede corregir.", lead),
      P("El MLP está escrito en PyTorch. Tiene capas <i>Linear → ReLU → Dropout</i> y termina en <i>Linear(k, 1)</i>, "
        "que devuelve un <b>logit</b>. La sigmoide la aplica <i>BCEWithLogitsLoss</i> al entrenar, así que no hay doble "
        "sigmoide."),
      P("La ReLU aporta la no linealidad: sin ella, las capas se reducen a una sola transformación lineal. Aquí hace "
        "falta, porque el nivel 1 tiene poca lesión pero más contraste, y el nivel 4 mucha lesión y menos verde."),
      P("El bucle sigue el orden del curso: forward, pérdida, zero_grad, backward y step. Usa Adam, lote completo y "
        "semilla 42. Al terminar, restaura la época con menor pérdida de validación."),
      P(f"La corrida base R0 ((16, 8), 50 épocas) tocó su mínimo de validación en la época {r0['epoca_min_val']}. "
        f"Después la validación subió mientras el entrenamiento bajaba: incluso la red de referencia empieza a "
        f"memorizar."),
      P(f"Para elegir el tamaño se probaron tres redes (Tabla 1). Ganó <b>{eleg['ocultas']}</b> por tener el menor "
        f"costo de errores en validación ({eleg['costo_val']}). La red {menor_perd['ocultas']} tuvo algo menos de "
        f"pérdida, pero más errores costosos ({menor_perd['costo_val']}) y {miles(menor_perd['parametros'])} parámetros "
        f"frente a {eleg['parametros']}."),
      P(f"Para provocar el sobreajuste, R1 usó {r1['n_train']} fotos y una red {r1['ocultas']} sin regularizar. La "
        f"validación tocó su mínimo en la época {r1['epoca_min_val']} y terminó en {n(R['verificacion_sobreajuste'][-1]['perdida_val_final'],2)} "
        f"en la época {r1['epocas_ejecutadas']}. De las tres correcciones (Tabla 2, Figura 2), la mejor fue reducir la "
        f"red (R3): mínimo en la época {r3['epoca_min_val']} y la menor pérdida."),
      tabla(filas_s, [2.4, 1.6, 1.8, 2.2, 1.8, 2.0, 1.6, 1.4]),
      P("Tabla 1. Selección del modelo final en validación.", pie),
      tabla(filas_c, [2.6, 1.5, 1.7, 1.4, 1.7, 1.9, 1.9, 1.7]),
      P("Tabla 2. Corridas. La brecha es la pérdida de validación menos la de entrenamiento.", pie),
      figura("curvas_regularizacion.png", 13, "Figura 2. Pérdida de validación del sobreajuste (R1) y de sus tres "
             "correcciones; el punto marca el mínimo de cada una.")]

# ---------------- 4 ----------------
filas_m = [["Modelo (prueba)", "Exactitud", "Precisión roya", "Recall roya", "F1 roya", "Recall sana", "AUC", "FN", "FP"]]
for m in (mf, m05, mesc, mmay):
    filas_m.append([m["modelo"], n(m["exactitud"]), n(m["precision_roya"]), n(m["recall_roya"]), n(m["f1_roya"]),
                    n(m["recall_sana"]), n(m["auc"]), int(m["FN"]), int(m["FP"])])
roya_sev = {k: v for k, v in sev.items() if k.startswith("roya")}
peor = min(roya_sev, key=lambda k: roya_sev[k]["recall_o_tasa_alerta"])
fp_rate = sev.get("sana (tasa de FP)", {}).get("recall_o_tasa_alerta")
cv = {c["modelo"].split(" ")[0]: c for c in R["comparacion_val"]}
c_mlp = R["comparacion_val"][0]; c_esc = R["comparacion_val"][1]
E += [P("4. Resultados y errores", h1),
      P(f"En pocas palabras: en hojas nuevas, el modelo detectó {int(mf['VP'])} de {int(mf['VP'] + mf['FN'])} hojas con "
        f"roya y dio {int(mf['FP'])} falsas alarmas en {int(mf['FP'] + mf['VN'])} hojas sanas.", lead),
      P(f"El umbral de alerta se eligió en validación, buscando el menor costo 5·FN + FP. Quedó en <b>{n(u,2)}</b>: el "
        f"costo bajó de {R['costo_val_05']} (con 0,5) a {R['costo_val_umbral']}. La prueba se evaluó una sola vez con "
        f"ese umbral (Tabla 3)."),
      P(f"El MLP logró un <i>recall</i> de roya de {n(mf['recall_roya'])}, con precisión {n(mf['precision_roya'])} y "
        f"AUC {n(mf['auc'])}. La clase mayoritaria no detecta ninguna hoja con roya."),
      tabla(filas_m, [4.6, 1.4, 1.6, 1.4, 1.2, 1.4, 1.1, 0.8, 0.8]),
      P("Tabla 3. Métricas en prueba frente a las líneas base comprometidas en la Propuesta.", pie),
      P(f"<b>El MLP no le gana a una regla simple de color.</b> En validación empatan: costo {c_mlp['costo_val']} "
        f"frente a {c_esc['costo_val']}. En prueba la regla «¿hay píxeles color pústula?» fue mejor: costo "
        f"{int(mesc['costo'])} frente a {int(mf['costo'])}."),
      P(f"La señal útil está casi entera en esa variable. Además, tiene {pct(R['sesgo_pct_amarillo']['ceros_pct'],0)} "
        f"de ceros, y estandarizarla borra las diferencias pequeñas que delatan el nivel 1. No se corrigió aquí porque "
        f"la prueba ya se había usado."),
      P(f"Por severidad (Figura 3), el <i>recall</i> fue {n(roya_sev['roya nivel 1 (recall)']['recall_o_tasa_alerta'],2)} en el "
        f"nivel 1 y {n(roya_sev['roya nivel 2 (recall)']['recall_o_tasa_alerta'],2)} en el nivel 2. En los niveles 3 y 4 "
        f"no se escapó ninguna hoja. La tasa de falsas alarmas en hojas sanas fue {n(fp_rate,2)}."),
      P("Las hojas con pocas pústulas son las más difíciles, porque un promedio sobre toda la hoja diluye una lesión "
        "pequeña. Esa es la limitación que resuelve la CNN de la Fase 2."),
      figura("matriz_confusion_prueba.png", 5.8, f"Figura 3. Matriz de confusión en prueba (umbral {n(u,2)}).")]

# ---------------- 5 ----------------
E += [P("5. Decisión recomendada y riesgos éticos", h1),
      P("En pocas palabras: la alerta sirve para decidir qué hojas revisar primero, nunca para fumigar sin que un "
        "técnico lo confirme.", lead),
      P("Se aplica el <i>Marco ético para la inteligencia artificial en Colombia</i> (Guío Español et al., 2021). Por "
        "<b>control humano</b>, la alerta dispara una visita de verificación y no una fumigación."),
      P("Por transparencia, al cliente se le entregan los falsos negativos, los falsos positivos y el <i>recall</i> por "
        "severidad, no solo la exactitud. Por beneficio social, que incluye el ambiente, el umbral no se baja sin límite."),
      P(f"<b>Decisión:</b> usar la alerta con el umbral {n(u,2)} y la regla «alerta, luego verificación en campo». La "
        f"regla de color empató en validación, fue mejor en prueba y es más fácil de explicar, así que se le presenta al "
        f"técnico como alternativa."),
      P(f"La meta de la Fase 2 queda fijada: superar a ambos en el <i>recall</i> del nivel 1, que hoy es "
        f"{n(roya_sev['roya nivel 1 (recall)']['recall_o_tasa_alerta'],2)}. La razón de costos 5:1 es un supuesto que "
        f"se revisará con los técnicos."),
      P("Riesgos. Primero, sesgo de muestreo: un solo sitio, café robusta y pocos celulares; no debe usarse en arábica "
        "colombiano sin validarlo con fotos locales. Segundo, no hay grupos de población (son hojas), así que se revisó "
        "el error por día y por cara de la hoja."),
      P(f"Tercero, el uso de IA generativa, declarado completo en la bitácora. Una recomendación de la IA tenía un error "
        f"que bajaba el AUC de validación a {n(alab[0]['auc_val'])}; corregido, sube a {n(alab[1]['auc_val'])}."),
      Spacer(1, 4), P("Referencias", h1)]
for r in [
    "Cohen, J. (1988). <i>Statistical power analysis for the behavioral sciences</i> (2.ª ed.). Lawrence Erlbaum "
    "Associates. https://doi.org/10.4324/9780203771587",
    "Guío Español, A., Tamayo Uribe, E., Gómez Ayerbe, P., &amp; Mujica, M. P. (2021). <i>Marco ético para la inteligencia "
    "artificial en Colombia</i>. Departamento Administrativo de la Presidencia de la República. "
    "https://dapre.presidencia.gov.co/TD/MARCO-ETICO-PARA-LA-INTELIGENCIA-ARTIFICIAL-EN-COLOMBIA-2021.pdf",
    "NASA Langley Research Center. (2026). <i>Prediction of Worldwide Energy Resources (POWER) Project</i> [Conjunto de "
    "datos y API]. https://power.larc.nasa.gov/",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019a). <i>RoCoLe: A robusta coffee leaf images dataset</i> "
    "(Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019b). RoCoLe: A robusta coffee leaf images dataset for "
    "evaluation of machine learning based methods in plant diseases recognition. <i>Data in Brief, 25</i>, 104414. "
    "https://doi.org/10.1016/j.dib.2019.104414",
    "Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J., Chanan, G., ... Chintala, S. (2019). PyTorch: An imperative "
    "style, high-performance deep learning library. <i>Advances in Neural Information Processing Systems, 32</i>. "
    "https://doi.org/10.48550/arXiv.1912.01703",
    "Congreso de la República de Colombia. (2012). <i>Ley Estatutaria 1581 de 2012, por la cual se dictan disposiciones "
    "generales para la protección de datos personales</i>. Diario Oficial 48.587. "
    "https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981"]:
    E.append(P(r, ref))

def numerar(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#777777"))
    c.drawRightString(letter[0] - 1.8 * cm, 1.1 * cm, f"Centinela del Café · Fase 1 · página {d.page}"); c.restoreState()

doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.5 * cm,
                        bottomMargin=1.6 * cm, title="Informe técnico-ético · Centinela del Café · Fase 1",
                        author="Garcia Barros, Grateron Ramirez, Doncel Murillo")
doc.build(E, onFirstPage=numerar, onLaterPages=numerar)
print("Informe escrito en", SALIDA)
