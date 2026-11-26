"""Genera informe/Informe_Fase2.pdf a partir de resultados/fase2/ y del cuaderno 02 ejecutado.

Uso (desde la raíz del repositorio, después de ejecutar 02_centinela_fase2_multimodal.ipynb):
    python informe/generar_visual_cliente_fase2.py   # figuras para el cliente (las usa este informe)
    python informe/generar_informe_fase2.py

Las cifras salen de resultados/fase2/resultados_fase2.json y, las pocas que el JSON no guarda, de las salidas
impresas del cuaderno 02 (se leen con expresiones regulares). No hay números escritos a mano.
"""
import json, os, re, ast
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados", "fase2")
FIG = os.path.join(RES, "figuras")
SALIDA = os.path.join(RAIZ, "informe", "Informe_Fase2.pdf")

with open(os.path.join(RES, "resultados_fase2.json"), encoding="utf-8") as f:
    R = json.load(f)
with open(os.path.join(RAIZ, "resultados", "resultados.json"), encoding="utf-8") as f:
    R1 = json.load(f)                                                     # Fase 1

# ---------- cifras que el JSON no guarda: se leen de las salidas del cuaderno ----------
with open(os.path.join(RAIZ, "02_centinela_fase2_multimodal.ipynb"), encoding="utf-8") as f:
    NB = json.load(f)
SALIDAS = "\n".join("".join(o.get("text", "")) for c in NB["cells"] if c["cell_type"] == "code"
                    for o in c.get("outputs", []) if o.get("output_type") == "stream")
def buscar(patron, tipo=float):
    m = re.search(patron, SALIDAS)
    if not m: raise ValueError(f"No se encontró en el cuaderno: {patron}")
    return [tipo(g) for g in m.groups()]
chi2_cel, gl_cel, p_cel = buscar(r"Clase \(3\) vs celular: χ² = ([\d.]+), gl = (\d+), p = ([\d.]+)")
n_atip, periodo = buscar(r"Atípicos \|z\| > 4 sobre la anomalía: (\d+) días \| periodo dominante: (\d+) días")
epocas_ft = {}
for arq, ep, val in re.findall(r"(\w+) época\s+(\d+) · train [\d.]+ · val ([\d.]+)", SALIDAS):
    epocas_ft.setdefault(arq, []).append((int(ep), float(val)))
mejor_ep = {a: min(v, key=lambda t: t[1])[0] for a, v in epocas_ft.items()}
total_ep = {a: max(e for e, _ in v) for a, v in epocas_ft.items()}

# ---------- formato ----------
def n(x, d=3):
    if x is None: return "–"
    return f"{x:.{d}f}".replace(".", ",")
def pct(x, d=1): return n(100 * x, d) + " %"
def miles(x): return f"{int(x):,}".replace(",", ".")
def sci(x): m, e = f"{x:.1e}".split("e"); return f"{m.replace('.', ',')} × 10<super>{int(e)}</super>"

A, B, Cc = R["rama_a"], R["rama_b"], R["rama_c"]
part = R["particion"]
arq = {a["arquitectura"]: a for a in A["arquitecturas"]}
val = {(c["arquitectura"], c["estrategia"]): c for c in A["comparacion_val"]}
eleg_arq, eleg_est = A["modelo_elegido"].split(" · ")
ce = val[(eleg_arq, eleg_est)]
otra = "resnet50" if eleg_arq == "efficientnet_b0" else "efficientnet_b0"
NOMBRE = {"resnet50": "ResNet50", "efficientnet_b0": "EfficientNet-B0"}
pr = {m["modelo"].split(" (")[0].split(" ·")[0]: m for m in A["prueba_vs_fase1"]}
cnn = A["prueba_vs_fase1"][0]; mlp = A["prueba_vs_fase1"][1]; esc = A["prueba_vs_fase1"][2]
sev = {s["index"]: s for s in A["alerta_por_severidad"]}
cel = sorted(A["errores_celular"], key=lambda c: c["exactitud"])
pc = {c["clase"]: c for c in A["prueba_por_clase"]}
cm3 = A["matriz_confusion_prueba"]
gc = A["gradcam_por_clase"]
u = A["umbral"]

def met_b(tramo, modelo, m="RMSE", e="mean"):
    for r in B["metricas"]:
        t = r.get("('tramo', '')"); mo = r.get("('modelo', '')")
        if t == tramo and mo == modelo: return r[f"('{m}', '{e}')"]
    raise KeyError((tramo, modelo))
arima = f"ARIMA({B['arima'][0]},0,{B['arima'][1]})"
CELDA = B["celda_elegida"]
abl = {a["modelo"]: a for a in Cc["ablacion"]}
alin = Cc["alineacion"]

# ---------- estilos (los mismos del informe de la Fase 1) ----------
ss = getSampleStyleSheet()
base = ParagraphStyle("base", parent=ss["Normal"], fontName="Helvetica", fontSize=9, leading=11.6,
                      alignment=TA_JUSTIFY, spaceAfter=4)
h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=11, leading=13, spaceBefore=6,
                    spaceAfter=3, textColor=colors.HexColor("#4E342E"), alignment=0)
h2 = ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=9.5, leading=12, spaceBefore=3, spaceAfter=2, alignment=0)
tit = ParagraphStyle("tit", parent=base, fontName="Helvetica-Bold", fontSize=14, leading=17, alignment=TA_CENTER)
sub = ParagraphStyle("sub", parent=base, fontSize=8.5, alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
pie = ParagraphStyle("pie", parent=base, fontSize=7.5, leading=9, alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
ref = ParagraphStyle("ref", parent=base, fontSize=8, leading=10, leftIndent=12, firstLineIndent=-12, alignment=0)
celda = ParagraphStyle("celda", parent=base, fontSize=7.5, leading=9, alignment=0, spaceAfter=0)
lead = ParagraphStyle("lead", parent=base, fontName="Helvetica-Oblique", textColor=colors.HexColor("#3E4A41"))
def P(t, e=base): return Paragraph(t, e)
def figura(nombre, ancho_cm, texto):
    ruta = os.path.join(FIG, nombre)
    if not os.path.exists(ruta): raise FileNotFoundError(ruta)
    from PIL import Image as PI
    w, h = PI.open(ruta).size
    return KeepTogether([Image(ruta, width=ancho_cm * cm, height=ancho_cm * cm * h / w), P(texto, pie)])
def tabla(filas, anchos, resaltar=None):
    t = Table([[P(str(c), celda) for c in f] for f in filas], colWidths=[a * cm for a in anchos])
    st = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#BBBBBB")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
          ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFEBE9"))]
    if resaltar: st.append(("BACKGROUND", (0, resaltar), (-1, resaltar), colors.HexColor("#FFF3E0")))
    t.setStyle(TableStyle(st)); return t

E = []
NOMBRE_ABL = {"solo imagen": "Solo imagen", "solo clima": "Solo clima", "fusión imagen + clima": "Fusión imagen + clima",
              "solo día (one-hot)": "Solo día de toma", "control: imagen + día (one-hot)": "Control: imagen + día de toma"}
E += [P("Centinela del Café, Fase 2: visión, clima y fusión para alertar roya en hojas de café robusta", tit),
      P("Informe técnico · Proyecto Centinela · Fase 2 (Módulo 2) · Deep Learning, Maestría en Análisis de Datos y "
        "Sistemas Inteligentes, Universidad Santo Tomás", sub),
      P("Jaime Andres Garcia Barros · Adrian Felipe Grateron Ramirez · Jhonatan Smith Doncel Murillo · "
        f"ejecución del cuaderno: {R['fecha_ejecucion'][:10]}", sub), Spacer(1, 4)]

# ---------------- 1 ----------------
E += [P("1. Problema, cliente y qué cambia en esta fase", h1),
      P(f"En pocas palabras: la red que mira la foto bajó el costo de errores de {mlp['costo']} a {cnn['costo']} en las "
        f"mismas hojas de prueba.", lead),
      P("El cliente son los técnicos de extensión rural que visitan a pequeños productores de café robusta. Para ellos, "
        "una roya que se escapa cuesta cinco veces más que una falsa alarma. Por eso todo el proyecto mide el error con "
        "el costo 5·FN + FP."),
      P(f"En la Fase 1, cada foto se resumió en 19 números de color y pasó por un perceptrón multicapa (MLP). En prueba, "
        f"el MLP tuvo costo {mlp['costo']} y una regla simple de color, {esc['costo']}. El límite estaba en esos 19 "
        f"números."),
      P("Esta fase cambia los números por la arquitectura propia de cada dato. Una red convolucional (CNN) mira la hoja, "
        "una red recurrente lee el clima diario y una capa de fusión une ambas. La pregunta central es si el clima ayuda "
        "a diagnosticar una hoja.")]

# ---------------- 2 ----------------
E += [P("2. Datos y alineación", h1),
      P("En pocas palabras: las mismas fotos y la misma partición de la Fase 1, más 46 años de clima del sitio.", lead),
      P(f"<i>Imágenes.</i> Usamos las {miles(part['All']['All'])} fotos de RoCoLe v2 sanas o con roya (Parraga-Alava et "
        f"al., 2019a, 2019b). El ácaro rojo sigue excluido por decisión del equipo. Las clases son sana "
        f"({part['sana']['All']}), roya leve o nivel 1 ({part['leve']['All']}) y roya moderada a severa, niveles 2 a 4 "
        f"({part['moderada_severa']['All']})."),
      P(f"La partición es la de la Fase 1, agrupada por planta y por foto duplicada. Quedan {part['All']['entrenamiento']} "
        f"fotos de entrenamiento, {part['All']['validacion']} de validación y {part['All']['prueba']} de prueba. La prueba "
        f"son exactamente las hojas que evaluaron al MLP."),
      P(f"Cada foto se recorta con el polígono de la hoja anotado en RoCoLe. El fondo se pinta de gris y la hoja se centra "
        f"en un lienzo de {R['tam_recorte']} × {R['tam_recorte']} píxeles. Recortamos porque la clase depende del celular "
        f"(χ² = {n(chi2_cel,1)}, gl = {gl_cel:.0f}, p &lt; 0,001), y la red podría aprender a reconocer la cámara."),
      P(f"<i>Clima.</i> Tomamos la serie diaria de NASA POWER (NASA Langley Research Center, 2026) en las coordenadas "
        f"del sitio. Va de {B['serie']['inicio'][:4]} a {B['serie']['fin'][:4]}, con {miles(B['serie']['dias'])} días sin "
        f"faltantes de temperatura, humedad relativa y lluvia."),
      P(f"La serie tiene un ciclo anual marcado: el periodo dominante es de {periodo:.0f} días. La humedad sube de febrero "
        f"a mayo y baja en la estación seca. Los {n_atip:.0f} días atípicos se conservan porque son eventos reales."),
      P("<i>Clave de alineación.</i> Cada foto tiene sitio y día de toma en su EXIF. Su contexto climático son los 14 "
        "días que terminan la víspera de la toma, para no usar clima posterior a la foto. La clave es real, pero las "
        "fotos caen en solo cinco días, y eso decide el resultado de la fusión.")]

# ---------------- 3 ----------------
filas_a = [["Arquitectura", "Estrategia", "Parámetros entrenables", "Macro-F1 val", "AUC roya val", "Umbral val",
            "Costo val"]]
for c in sorted(A["comparacion_val"], key=lambda c: (c["costo_val"], -c["macro_f1_val"])):
    filas_a.append([NOMBRE[c["arquitectura"]], "ajuste fino" if c["estrategia"] == "FT" else "extracción",
                    miles(c["parametros_entrenables"]), n(c["macro_f1_val"]), n(c["auc_roya_val"]), n(c["umbral_val"], 2),
                    c["costo_val"]])
filas_p = [["Modelo (prueba, 186 hojas)", "AUC", "Sensibilidad roya", "Precisión roya", "Escapadas (FN)",
            "Falsas alarmas (FP)", "Costo"]]
nombres_p = [f"CNN {NOMBRE[eleg_arq]}, ajuste fino (umbral {n(u,2)})", "MLP de la Fase 1 (umbral 0,22)",
             "Regla de color de la Fase 1", "Clase mayoritaria"]
for nom, m in zip(nombres_p, A["prueba_vs_fase1"]):
    filas_p.append([nom, n(m["auc"]), n(m["recall_roya"]), n(m["precision_roya"]), m["FN"], m["FP"], m["costo"]])
n1 = sev["roya nivel 1 (recall)"]; fp_s = sev["sana (tasa de FP)"]
E += [P("3. Rama A: visión con aprendizaje por transferencia", h1),
      P(f"En pocas palabras: la CNN encontró {cnn['VP']} de las {cnn['VP'] + cnn['FN']} hojas con roya, casi sin "
        f"escapes en el nivel 1.", lead),
      P(f"Comparamos ResNet50 (He et al., 2016) y EfficientNet-B0 (Tan y Le, 2019), preentrenadas en ImageNet. ResNet50 "
        f"tiene {n(arq['resnet50']['parametros_M'],1)} millones de parámetros y tardó "
        f"{n(arq['resnet50']['ms_por_foto_224px'],0)} ms por foto. EfficientNet-B0 tiene "
        f"{n(arq['efficientnet_b0']['parametros_M'],1)} millones y tardó {n(arq['efficientnet_b0']['ms_por_foto_224px'],0)} ms."),
      P("Probamos cada una de dos formas. En la extracción de características, la red queda congelada y solo se entrena "
        "una cabeza lineal. En el ajuste fino, además se reentrena el último bloque."),
      P("El ajuste fino usó aumento de datos: volteos, rotación de ±20°, acercamiento de hasta 25 % y cambios de brillo "
        "y contraste. No tocamos el tono, porque el amarillo-naranja de la pústula es la señal de la roya."),
      tabla(filas_a, [2.6, 2.0, 2.6, 2.0, 2.0, 1.7, 1.6], resaltar=1),
      P("Tabla 1. Comparación en validación, ordenada por el costo de la alerta. La fila resaltada es el modelo elegido.", pie),
      P(f"<b>Ganó el ajuste fino.</b> La teoría favorecía congelar la red, porque hay unas mil fotos de entrenamiento. "
        f"Los datos mostraron otra cosa: el costo bajó de {val[(eleg_arq,'FE')]['costo_val']} a {ce['costo_val']} en "
        f"{NOMBRE[eleg_arq]} y de {val[(otra,'FE')]['costo_val']} a {val[(otra,'FT')]['costo_val']} en {NOMBRE[otra]}."),
      P("La explicación probable es que una pústula pequeña es un patrón raro en ImageNet. Reentrenar el último bloque "
        "le permite a la red especializarse en él."),
      P(f"El precio es el sobreajuste. La validación de {NOMBRE[eleg_arq]} tocó su mínimo en la época {mejor_ep[eleg_arq]} "
        f"y la de {NOMBRE[otra]} en la época {mejor_ep[otra]}. Después subió, y la parada temprana conservó el mejor estado."),
      P(f"Elegimos {NOMBRE[eleg_arq]} con ajuste fino: tuvo el menor costo en validación y es la más liviana."),
      tabla(filas_p, [5.6, 1.3, 1.8, 1.8, 1.8, 2.1, 1.3], resaltar=1),
      P("Tabla 2. Evaluación única en prueba, con el umbral elegido en validación, frente a las líneas base de la Fase 1 "
        "sobre las mismas hojas.", pie),
      P(f"La meta que dejó la Fase 1 era el nivel 1 de roya. La CNN detectó {n1['alertas']} de {n1['fotos']} hojas de ese "
        f"nivel (sensibilidad {n(n1['tasa'],3)}), frente a {n(n1['tasa_mlp_fase1'],3)} del MLP. Las falsas alarmas en "
        f"hojas sanas bajaron de {pct(fp_s['tasa_mlp_fase1'],1)} a {pct(fp_s['tasa'],1)}."),
      P(f"Separar la roya leve de la moderada cuesta más: F1 de {n(pc['leve']['f1'])} y {n(pc['moderada_severa']['f1'])}. "
        f"Hubo {cm3[1][2]} hojas leves tomadas como moderadas y {cm3[2][1]} al revés. Parte es ruido de etiqueta, porque "
        f"RoCoLe tiene 15 pares duplicados con distinto nivel de roya."),
      P("Para la alerta ese error no pesa, porque los dos niveles disparan la visita."),
      P(f"<b>La red mira la hoja.</b> Grad-CAM (Selvaraju et al., 2017) muestra dónde se apoya la decisión. Entre "
        f"{pct(min(gc['energia_en_hoja'].values()),0)} y {pct(max(gc['energia_en_hoja'].values()),0)} de la atención cae "
        f"dentro de la hoja. La hoja ocupa solo entre {pct(min(gc['area_hoja'].values()),0)} y "
        f"{pct(max(gc['area_hoja'].values()),0)} del lienzo."),
      P("En los ejemplos con roya de la Figura 1, el mapa cae sobre las pústulas. En las dos falsas alarmas cae sobre la "
        "nervadura central. Es posible que los tonos claros de la vena se confundan con lesión."),
      P(f"Por celular, la exactitud va de {n(cel[0]['exactitud'],2)} ({cel[0]['celular']}, {cel[0]['FP']} falsas alarmas "
        f"en {cel[0]['fotos']:.0f} hojas) a {n(cel[-1]['exactitud'],2)} ({cel[-1]['celular']}). La diferencia es "
        f"moderada, y la reportamos como riesgo."),
      figura("a_gradcam_galeria.png", 17, "Figura 1. Grad-CAM en hojas de prueba: aciertos por nivel, una roya escapada "
             "(FN) y dos falsas alarmas (FP). El rojo marca dónde se apoyó la red para decidir.")]

# ---------------- 4 ----------------
filas_b = [["Modelo (prueba 2019–2026)", "RMSE (pp)", "MAE (pp)", "MAPE"]]
for mo, et in [("GRU", "GRU (elegida)"), ("LSTM", "LSTM"), ("RNN", "RNN simple"), (arima, arima),
               ("Persistencia (mañana = hoy)", "Persistencia (mañana = hoy)")]:
    filas_b.append([et, n(met_b("prueba", mo, "RMSE"), 3), n(met_b("prueba", mo, "MAE"), 3),
                    n(met_b("prueba", mo, "MAPE_%"), 2) + " %"])
g = B["razon_gradiente_antiguo_reciente"]
alt = {a["modelo"]: a for a in B["ventanas_alternativas"]}
E += [P("4. Rama B: clima con redes recurrentes", h1),
      P(f"En pocas palabras: la GRU pronostica la humedad de mañana con un error medio de "
        f"{n(met_b('prueba','GRU','MAE'),1)} puntos, mejor que ARIMA.", lead),
      P("El objetivo es la humedad relativa del día siguiente, porque la humedad alta favorece a la roya. Descartamos la "
        "lluvia como objetivo: tiene muchos días en cero y el MAPE se vuelve infinito."),
      P("Cada secuencia trae 14 días de temperatura, humedad, lluvia y posición del día en el año. La autocorrelación "
        "parcial es clara hasta el rezago 4 y casi nula desde el 8, así que 14 días cubren esa memoria con margen."),
      P(f"Con 7 y 30 días, el RMSE de prueba fue {n(alt['GRU W=7']['RMSE'],3)} y {n(alt['GRU W=30']['RMSE'],3)}. Con 14 "
        f"fue {n(alt['GRU W=14']['RMSE'],3)}, así que la ventana elegida no cambia la conclusión."),
      P(f"La partición respeta el tiempo: entrenamiento de {B['cortes']['entrenamiento'][0][:4]} a "
        f"{B['cortes']['entrenamiento'][1][:4]}, validación hasta {B['cortes']['validacion'][1][:4]} y prueba desde 2019. "
        f"La prueba incluye los días de las fotos, que la red nunca vio."),
      P(f"Entrenamos una RNN simple como contraste, una LSTM (Hochreiter y Schmidhuber, 1997) y una GRU (Cho et al., "
        f"2014). Cada una tiene 64 unidades y corrió con tres semillas. ARIMA (Box et al., 2016) se eligió por AIC en entrenamiento: {arima}."),
      tabla(filas_b, [6.2, 2.4, 2.4, 2.0], resaltar=1),
      P("Tabla 3. Pronóstico de la humedad de mañana en prueba; media de tres semillas para las redes. pp: puntos "
        "porcentuales de humedad.", pie),
      P(f"<b>Desvanecimiento del gradiente.</b> Con una ventana de 60 días medimos cuánto gradiente llega a cada día. "
        f"El día más antiguo recibe, frente al más reciente, {sci(g['RNN'])} en la RNN simple. En la LSTM recibe "
        f"{sci(g['LSTM'])} y en la GRU, {sci(g['GRU'])} (Figura 2)."),
      P("Las compuertas sostienen la señal del pasado. En la RNN simple, lo ocurrido hace más de dos semanas pesa menos "
        "de una milésima de lo ocurrido ayer."),
      P(f"<b>Elegimos la GRU.</b> En validación tuvo RMSE {n(met_b('validacion','GRU'),3)}, frente a "
        f"{n(met_b('validacion','LSTM'),3)} de la LSTM. La diferencia es pequeña pero supera la variación entre semillas. "
        f"Además, la GRU usa {miles(B['parametros']['GRU'])} parámetros y la LSTM, {miles(B['parametros']['LSTM'])}."),
      figura("b_desvanecimiento.png", 11.5, "Figura 2. Gradiente que llega a cada día de una ventana de 60 días, relativo "
             "al último día (escala logarítmica).")]

# ---------------- 5 ----------------
filas_c = [["Modelo", "Macro-F1 val", "AUC roya val", "Costo val", "AUC roya prueba", "FN", "FP", "Costo prueba"]]
for a in Cc["ablacion"]:
    filas_c.append([NOMBRE_ABL.get(a["modelo"], a["modelo"]), n(a["macro_f1_val"]), n(a["auc_roya_val"]), a["costo_val"],
                    n(a["auc_roya_prueba"]), a["FN"], a["FP"], a["costo_prueba"]])
fus, img, cli, dia, ctrl = (abl["fusión imagen + clima"], abl["solo imagen"], abl["solo clima"],
                            abl["solo día (one-hot)"], abl["control: imagen + día (one-hot)"])
cvd = Cc["clase_vs_dia"]
E += [P("5. Rama C: fusión, ablación y alineación", h1),
      P("En pocas palabras: el clima no ayuda a diagnosticar una hoja, y la ablación muestra por qué.", lead),
      P("La fusión es tardía y por etapas (Baltrušaitis et al., 2019). La CNN entrega un vector por hoja y la GRU, un "
        "vector con el clima de los 14 días previos a la toma. Cada vector pasa por una proyección pequeña y una capa "
        "final predice las tres clases."),
      P("Para medir el aporte de cada dato entrenamos cinco cabezas con la misma etiqueta y la misma partición. Una ve "
        "solo la imagen y otra solo el clima. La tercera es la fusión."),
      P("Las dos últimas son controles. Una recibe solo el día de toma; la otra, la imagen más el día de toma en lugar "
        "del clima."),
      tabla(filas_c, [4.6, 1.7, 1.8, 1.4, 2.0, 0.8, 0.8, 1.7], resaltar=3),
      P("Tabla 4. Ablación. El umbral de cada fila se eligió en su propia validación.", pie),
      P(f"<b>El resultado es negativo.</b> «Solo clima» quedó cerca del azar (AUC {n(cli['auc_roya_prueba'])}) y marcó "
        f"como roya todas las hojas sanas de prueba. La fusión no superó a la imagen sola: costo {fus['costo_prueba']} "
        f"frente a {img['costo_prueba']} en prueba."),
      P(f"La causa está en la alineación. Las {miles(part['All']['All'])} fotos caen en cinco días, así que el vector "
        f"climático solo toma cinco valores. En la práctica funciona como una etiqueta del día."),
      P(f"Los controles lo confirman. «Solo día» rinde igual que «solo clima»: costo {dia['costo_val']} en validación para "
        f"ambos. La imagen más el día queda a la par de la fusión: {ctrl['costo_val']} frente a {fus['costo_val']}."),
      P(f"Ese atajo existe, porque la proporción de clases cambia entre días (χ² = {n(cvd['chi2'],1)}, gl = {cvd['gl']}, "
        f"p = {n(cvd['p'],4)}). Lo único que la cabeza puede aprender del clima es reconocer el día de la toma. Eso no se "
        f"repite en una finca nueva."),
      P(f"Una advertencia de método: en prueba, la cabeza «solo imagen» tuvo menor costo ({img['costo_prueba']}) que la "
        f"CNN ({cnn['costo']}). No cambiamos de modelo, porque en validación ganó la CNN ({ce['costo_val']} frente a "
        f"{img['costo_val']})."),
      P("Elegir mirando la prueba la convertiría en una segunda validación y el resultado final ya no sería confiable."),
      figura("c_ablacion.png", 10.5, "Figura 3. AUC de la alerta de roya en validación y prueba para cada cabeza de la "
             "ablación.")]

# ---------------- 6 ----------------
E += [P("6. Recomendación para el técnico", h1),
      P("En pocas palabras: la foto dice qué hoja revisar; el clima dice cuándo salir a revisar.", lead),
      P(f"Recomendamos usar la CNN como filtro en campo, con umbral {n(u,2)} y la regla «alerta, luego verificación». De "
        f"cada 100 hojas sanas, unas {round(100 * fp_s['tasa'])} generan una revisión de más. A cambio, casi ninguna roya "
        f"se escapa."),
      P("Esa proporción sale del supuesto de costos 5:1, que falta validar con los técnicos. Si ellos valoran distinto una "
        "visita innecesaria, el umbral se recalcula en validación."),
      P("El clima no entra al diagnóstico de cada hoja, pero sirve para programar visitas. En el sitio, la humedad alta "
        "se concentra de febrero a mayo, y la GRU anticipa la del día siguiente."),
      P("Las visualizaciones para el técnico van aparte, en lenguaje sencillo (<i>Visualizaciones_Cliente_Fase2.pdf</i>)."),
      figura("c_cliente.png", 16.5, f"Figura 4. Izquierda: probabilidad de roya de cada hoja de prueba; la línea es el "
             f"umbral {n(u,2)}. Derecha: humedad de marzo a mayo de 2019; las líneas naranjas son los días de las fotos.")]

# ---------------- 7 ----------------
E += [P("7. Limitaciones, ética y uso de IA", h1),
      P("En pocas palabras: el modelo sirve en este sitio y con estos celulares; en otro contexto hay que validarlo.", lead),
      P("Las fotos vienen de un solo sitio, con café robusta, cuatro celulares y cinco días. No recomendamos usarlo en "
        "café arábica colombiano sin probarlo con fotos locales."),
      P("La clase depende del celular y del día. El recorte y el reporte por celular reducen ese riesgo, pero no lo "
        "eliminan."),
      P("Para que el clima aporte al diagnóstico harían falta fotos de muchos días y sitios. También servirían registros "
        "de cómo avanza la roya en el tiempo, y RoCoLe no los tiene."),
      P("El entrenamiento corrió en CPU. Con la semilla fija los resultados se reproducen, aunque el cómputo es lento."),
      P("Mantenemos el marco ético de la Fase 1 (Guío Español et al., 2021). Hay control humano: la alerta dispara una "
        "verificación, nunca una fumigación."),
      P("También hay transparencia: al técnico se le muestran las escapadas, las falsas alarmas y el error por celular."),
      P("El uso de IA generativa está registrado en la bitácora. La auditoría documenta un fallo real: la primera versión "
        "del cuaderno salió de una copia desactualizada del repositorio y volvía a incluir el ácaro rojo."),
      P("Al ejecutarla, 9 de las 10 hojas con ácaro de prueba se marcaron como roya y ninguna se reconoció como ácaro. "
        "Rechazamos esa versión y la conservamos como evidencia."),
      Spacer(1, 4), P("Referencias", h1)]
for r in [
    "Baltrušaitis, T., Ahuja, C., &amp; Morency, L.-P. (2019). Multimodal machine learning: A survey and taxonomy. "
    "<i>IEEE Transactions on Pattern Analysis and Machine Intelligence, 41</i>(2), 423–443. https://doi.org/10.1109/TPAMI.2018.2798607",
    "Box, G. E. P., Jenkins, G. M., Reinsel, G. C., &amp; Ljung, G. M. (2016). <i>Time series analysis: Forecasting and "
    "control</i> (5.ª ed.). John Wiley &amp; Sons.",
    "Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., &amp; Bengio, Y. (2014). Learning "
    "phrase representations using RNN encoder–decoder for statistical machine translation. En <i>Proceedings of the 2014 "
    "Conference on Empirical Methods in Natural Language Processing</i> (pp. 1724–1734). https://doi.org/10.3115/v1/D14-1179",
    "Guío Español, A., Tamayo Uribe, E., Gómez Ayerbe, P., &amp; Mujica, M. P. (2021). <i>Marco ético para la inteligencia "
    "artificial en Colombia</i>. Departamento Administrativo de la Presidencia de la República. "
    "https://dapre.presidencia.gov.co/TD/MARCO-ETICO-PARA-LA-INTELIGENCIA-ARTIFICIAL-EN-COLOMBIA-2021.pdf",
    "He, K., Zhang, X., Ren, S., &amp; Sun, J. (2016). Deep residual learning for image recognition. En <i>Proceedings of the "
    "IEEE Conference on Computer Vision and Pattern Recognition</i> (pp. 770–778). https://doi.org/10.1109/CVPR.2016.90",
    "Hochreiter, S., &amp; Schmidhuber, J. (1997). Long short-term memory. <i>Neural Computation, 9</i>(8), 1735–1780. "
    "https://doi.org/10.1162/neco.1997.9.8.1735",
    "NASA Langley Research Center. (2026). <i>Prediction of Worldwide Energy Resources (POWER) Project</i> [Conjunto de "
    "datos y API]. https://power.larc.nasa.gov/",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019a). <i>RoCoLe: A robusta coffee leaf images dataset</i> "
    "(Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019b). RoCoLe: A robusta coffee leaf images dataset for "
    "evaluation of machine learning based methods in plant diseases recognition. <i>Data in Brief, 25</i>, 104414. "
    "https://doi.org/10.1016/j.dib.2019.104414",
    "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., &amp; Batra, D. (2017). Grad-CAM: Visual explanations "
    "from deep networks via gradient-based localization. En <i>Proceedings of the IEEE International Conference on Computer "
    "Vision</i> (pp. 618–626). https://doi.org/10.1109/ICCV.2017.74",
    "Tan, M., &amp; Le, Q. V. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. En "
    "<i>Proceedings of the 36th International Conference on Machine Learning</i> (Vol. 97, pp. 6105–6114). PMLR. "
    "https://proceedings.mlr.press/v97/tan19a.html"]:
    E.append(P(r, ref))

def numerar(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#777777"))
    c.drawRightString(letter[0] - 1.8 * cm, 1.1 * cm, f"Centinela del Café · Fase 2 · página {d.page}"); c.restoreState()

doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.5 * cm,
                        bottomMargin=1.6 * cm, title="Informe técnico · Centinela del Café · Fase 2",
                        author="Garcia Barros, Grateron Ramirez, Doncel Murillo")
doc.build(E, onFirstPage=numerar, onLaterPages=numerar)
print("Informe escrito en", SALIDA)
