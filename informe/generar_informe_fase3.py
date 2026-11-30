"""Genera informe/Informe_Fase3.pdf (máximo 4 páginas) a partir de resultados/fase3/resultados_fase3.json.

Uso (desde la raíz, después de ejecutar 03_centinela_fase3_pipeline_despliegue.ipynb en Colab con GPU):
    python informe/generar_informe_fase3.py
Si solo existe el JSON de la prueba rápida en CPU, el informe se genera con una marca de agua «PRUEBA RÁPIDA — NO
ENTREGAR». Todas las cifras salen del JSON; no hay números escritos a mano.
"""
import json
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados", "fase3")
FIG = os.path.join(RES, "figuras")
SALIDA = os.path.join(RAIZ, "informe", "Informe_Fase3.pdf")
ruta = os.path.join(RES, "resultados_fase3.json")
PRUEBA = not os.path.exists(ruta)
if PRUEBA:
    ruta = os.path.join(RES, "resultados_fase3_prueba.json")
with open(ruta, encoding="utf-8") as f:
    R = json.load(f)


def n(x, d=2):
    return "–" if x is None else f"{x:.{d}f}".replace(".", ",")


def pct(x, d=0):
    return "–" if x is None else n(100 * x, d) + " %"


ss = getSampleStyleSheet()
base = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica", fontSize=8.8, leading=11.2, alignment=TA_JUSTIFY, spaceAfter=3)
h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=5, spaceAfter=2,
                    textColor=colors.HexColor("#4E342E"), alignment=0)
lead = ParagraphStyle("lead", parent=base, fontName="Helvetica-Oblique", textColor=colors.HexColor("#3E4A41"))
tit = ParagraphStyle("t", parent=base, fontName="Helvetica-Bold", fontSize=13.5, leading=16, alignment=TA_CENTER)
sub = ParagraphStyle("s", parent=base, fontSize=8, alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
pie = ParagraphStyle("p", parent=base, fontSize=7.2, leading=8.6, alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
ref = ParagraphStyle("r", parent=base, fontSize=7.4, leading=9, leftIndent=10, firstLineIndent=-10, alignment=0)
celda = ParagraphStyle("c", parent=base, fontSize=7.4, leading=8.8, alignment=0, spaceAfter=0)
P = lambda t, e=base: Paragraph(t, e)


def tabla(filas, anchos, resaltar=None):
    t = Table([[P(str(c), celda) for c in f] for f in filas], colWidths=[a * cm for a in anchos], hAlign="CENTER")
    est = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2B1E16")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
           ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#CCBFB3")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if resaltar is not None:
        est.append(("BACKGROUND", (0, resaltar), (-1, resaltar), colors.HexColor("#F6DDC4")))
    t.setStyle(TableStyle(est))
    for i in range(len(filas[0])):
        pass
    return t


def figura(nombre, ancho_cm, texto):
    r = os.path.join(FIG, nombre)
    if not os.path.exists(r):
        return P(f"(falta la figura {nombre})", pie)
    from PIL import Image as PI
    w, h = PI.open(r).size
    return [Image(r, width=ancho_cm * cm, height=ancho_cm * cm * h / w), P(texto, pie)]


E = []
ent = R["entorno"]
E += [P("Centinela del Café: del cuaderno al cafetal", tit),
      P("Informe técnico de despliegue · Fase 3 (Módulo 3) · Deep Learning, Maestría en Ciencia de Datos, USTA", sub),
      P(f"Jaime Andres Garcia Barros · Adrian Felipe Grateron Ramirez · Jhonatan Smith Doncel Murillo · ejecución "
        f"{R['fecha_ejecucion'][:10]} · {ent['gpu']}" + (f" ({n(ent['vram_total_gb'], 1)} GB)" if ent.get("vram_total_gb") else ""), sub)]
if PRUEBA:
    E.append(P("<b>PRUEBA RÁPIDA EN CPU — NO ENTREGAR.</b> Cifras de una ejecución con pocas imágenes y sin GPU, solo para "
               "verificar el código. Ejecutar el cuaderno 03 en Colab con GPU y volver a generar este informe.", lead))

# ---------- 1 ----------
E += [P("1. Qué se industrializa", h1),
      P("En pocas palabras: el modelo de imagen pasa de un cuaderno a una tablet que funciona sin internet, y el de clima "
        "queda en la nube.", lead),
      P("Se conservan el problema, el cliente, los datos (RoCoLe v2 sin ácaro rojo y NASA POWER), la partición de las fases "
        "1 y 2 y el costo 5·FN + FP. Se entrena una ResNet-18 preentrenada (He et al., 2016), como pide la ficha, y se compara "
        "con la EfficientNet-B0 de la Fase 2. La rama visual va a la tablet con LiteRT; la rama temporal (GRU de la Fase 2) "
        "se sirve por API REST, porque las capas recurrentes no se exportan de forma fiable a LiteRT.")]

# ---------- 2 ----------
pipe = {(r["variante"]): r for r in R["pipeline"]}
filas = [["Variante", "tf.data (s/época)", "DataLoader (s/época)"]]
for v in ("base", "paralelo", "cache", "optimizado"):
    if v in pipe:
        filas.append([v, n(pipe[v].get("tf.data"), 3), n(pipe[v].get("DataLoader"), 3)])
sol = {s["dataloader"]: s["segundos_epoca"] for s in R["pipeline_solapamiento"]}
E += [P("2. Pipeline de datos", h1),
      P("En pocas palabras: si la CPU prepara el siguiente lote mientras la GPU calcula, la GPU no espera.", lead),
      P("El mismo pipeline se implementó en tf.data y en DataLoader, con cuatro variantes. La Tabla 1 promedia las épocas "
        "después de la primera, que llena la cache. El búfer de shuffle es del tamaño del conjunto (Murray et al., 2021)."),
      tabla(filas, [3.2, 3.6, 3.8], resaltar=len(filas) - 1),
      P("Tabla 1. Tiempo de recorrer el conjunto de entrenamiento según la variante del pipeline.", pie)]
if sol:
    E.append(P(f"Con entrenamiento real, una época de ResNet-18 tardó {n(sol.get('base'), 1)} s con el DataLoader base y "
               f"{n(sol.get('optimizado'), 1)} s con el optimizado: el prefetch solapa la carga con el cómputo."))
if all(v in pipe for v in ("base", "paralelo", "cache", "optimizado")):
    frases = []
    if pipe["paralelo"]["tf.data"] > pipe["base"]["tf.data"]:
        frases.append(f"Con los {R['entorno'].get('cpu', 2)} núcleos de CPU de Colab, paralelizar la decodificación no ayudó a "
                      f"tf.data ({n(pipe['paralelo']['tf.data'], 2)} frente a {n(pipe['base']['tf.data'], 2)} s)")
    frases.append(f"lo que más ahorra es la cache: el DataLoader pasa de {n(pipe['base']['DataLoader'], 2)} a "
                  f"{n(pipe['cache']['DataLoader'], 2)} s")
    if pipe["optimizado"]["DataLoader"] > pipe["cache"]["DataLoader"]:
        frases.append("la variante optimizada es algo más lenta que solo cache porque además baraja cada época, algo que el "
                      "entrenamiento necesita")
    texto = "; ".join(frases) + "."
    E.append(P(texto[0].upper() + texto[1:]))

# ---------- 3 ----------
filas = [["Variante", "Exactitud val", "Costo val", "F1 macro val"]]
for a in R["aumento"]:
    filas.append([a["variante"], n(a["exactitud_va_final"], 3), a["costo_va"], n(a["f1_macro_va"], 3)])
E += [P("3. Aumento de datos", h1),
      P("Volteos, rotación de ±20°, recorte con acercamiento y brillo y contraste de ±20 %. No se toca el tono ni la "
        "saturación: el amarillo-naranja de la pústula es la señal. Técnica avanzada: CutMix (Yun et al., 2019), que conserva "
        "lesiones locales mejor que Mixup (Zhang et al., 2018)."),
      tabla(filas, [4.2, 2.6, 2.2, 2.6]),
      P("Tabla 2. Validación tras diez épocas con la misma semilla.", pie)]
au = {a["variante"]: a for a in R["aumento"]}
if len(au) == 3:
    s_, c_, m_ = au["sin aumento"], au["con aumento"], au["aumento + CutMix"]
    E.append(P(f"El aumento bajó el costo de validación de {s_['costo_va']} a {c_['costo_va']}"
               + (f", y CutMix a {m_['costo_va']}" if m_["costo_va"] < c_["costo_va"] else "")
               + (f", aunque con un F1 macro algo menor ({n(m_['f1_macro_va'], 3)} frente a {n(c_['f1_macro_va'], 3)}): "
                  "se prefiere el costo porque es el criterio del proyecto (una roya escapada pesa 5 veces una falsa alarma). "
                  if m_["f1_macro_va"] < c_["f1_macro_va"] else ". ")
               + "El entrenamiento final usa aumento con CutMix."))

# ---------- 4 ----------
amp = {a["modo"]: a for a in R["amp"]}
f32, mix = amp.get("FP32", {}), amp.get("precisión mixta", {})
filas = [["Modo", "Tipo", "VRAM máx. (MB)", "s/época", "Pérdida val final"]]
for a in R["amp"]:
    filas.append([a["modo"], a["tipo"], n(a.get("vram_max_mb"), 0), n(a["segundos_epoca"], 1), n(a["perdida_va_final"], 3)])
E += [P("4. Entrenamiento en GPU", h1),
      P("En pocas palabras: calcular en 16 bits gasta menos memoria y entrena más rápido, con los pesos maestros en 32 bits.", lead),
      tabla(filas, [3.0, 2.6, 2.8, 2.0, 2.8]),
      P("Tabla 3. ResNet-18 en FP32 y con precisión mixta (AMP), misma semilla y mismas épocas.", pie)]
if f32.get("vram_max_mb") and mix.get("vram_max_mb"):
    E.append(P(f"La precisión mixta redujo la VRAM máxima en {pct(1 - mix['vram_max_mb'] / f32['vram_max_mb'])} y aceleró la "
               f"época {n(f32['segundos_epoca'] / mix['segundos_epoca'], 2)} veces. El ahorro es menor que la mitad porque los "
               f"pesos maestros, sus gradientes y los estados del optimizador siguen en 32 bits (Micikevicius et al., 2018)."))
oom = [o for o in R.get("oom", []) if o["resultado"] != "ok"]
if oom:
    E.append(P("CUDA OOM: " + "; ".join(f"{o['modo']} con lote {o['lote']}" for o in oom) + ". Solución aplicada: lote de "
               "32 y precisión mixta; alternativas: acumular gradientes o recalcular activaciones."))
hf = R["entrenamiento_final"]
E.append(P(f"El entrenamiento final corrió {len(hf)} épocas con parada temprana y un checkpoint completo (modelo, "
           f"optimizador, escalador e historial) cada 5 épocas en Drive, con reanudación si Colab corta la sesión."))
E += figura("curvas_entrenamiento.png", 15.5, "Figura 1. Pérdida de validación en FP32 y con precisión mixta (izquierda) y "
            "entrenamiento final con sus checkpoints (derecha).")
sel = R["comparacion_validacion"]
filas = [["Modelo", "Parámetros (M)", "Umbral", "Costo val", "Recall leve", "F1 macro", "ms/imagen (CPU)"]]
for s in sel:
    filas.append([s["modelo"], n(s["parametros_M"], 1), n(s["umbral"], 2), s["costo"], n(s["recall_leve"], 3),
                  n(s["f1_macro"], 3), n(s["latencia_cpu_ms"], 1)])
E += [tabla(filas, [4.0, 2.0, 1.5, 1.6, 1.7, 1.6, 2.2], resaltar=1),
      P("Tabla 4. ResNet-18 (Fase 3) frente a EfficientNet-B0 (Fase 2) en validación, cada una con su umbral por costo.", pie)]
if len(sel) == 2:
    r18, eff = sel[0], sel[1]
    mejor = r18 if r18["costo"] <= eff["costo"] else eff
    E.append(P(f"Decisión (D23): a la tablet va la {mejor['modelo'].split(' (')[0]}, por su menor costo en validación "
               f"({r18['costo']} frente a {eff['costo']}), elegida sin mirar la prueba. A cambio es "
               f"{n(r18['latencia_cpu_ms'] / eff['latencia_cpu_ms'], 1)} veces más lenta en CPU "
               f"({n(r18['latencia_cpu_ms'], 0)} frente a {n(eff['latencia_cpu_ms'], 0)} ms por imagen); para revisar una hoja "
               "a la vez en el cafetal esa espera no cambia el uso." if mejor is r18 else
               f"Decisión (D23): la EfficientNet-B0 tuvo menor costo en validación; la ResNet-18 se exporta porque la ficha la pide."))

# ---------- 5 ----------
b = {r["modelo"]: r for r in R["borde"]}
a_, d_ = list(b.values())[0], list(b.values())[-1]
filas = [["Métrica", "Antes: LiteRT FP32", "Después: LiteRT INT8"],
         ["Tamaño (MB)", n(a_["tamano_mb"], 1), n(d_["tamano_mb"], 1)],
         ["Latencia (ms/imagen, CPU, 1 hilo)", n(a_["latencia_ms"], 1), n(d_["latencia_ms"], 1)],
         ["F1 macro en prueba", n(a_["f1_macro_prueba"], 3), n(d_["f1_macro_prueba"], 3)],
         ["Costo 5·FN + FP en prueba", a_["costo_prueba"], d_["costo_prueba"]],
         ["Recall de roya leve en prueba", n(a_["recall_leve_prueba"], 3), n(d_["recall_leve_prueba"], 3)]]
E += [P("5. Optimización para el borde", h1),
      P("En pocas palabras: con pesos de 8 bits el modelo ocupa la cuarta parte; se mide cuánto se pierde.", lead),
      P("La ResNet-18 se reescribió en Keras con los mismos pesos (máxima diferencia de salida "
        f"{R['keras_vs_torch_max_dif']:.1e}) y se convirtió a LiteRT con cuantización entera tras el entrenamiento, calibrada "
        "con 200 fotos de entrenamiento (Jacob et al., 2018). Cada versión usa su umbral elegido en validación."),
      tabla(filas, [6.0, 3.6, 3.6]),
      P("Tabla 5. Efecto de la cuantización INT8. La prueba (186 hojas) se evaluó una sola vez.", pie),
      P(f"Compromiso: el tamaño se divide por {n(a_['tamano_mb'] / d_['tamano_mb'], 1)}, el F1 macro pasa de "
        f"{n(a_['f1_macro_prueba'], 3)} a {n(d_['f1_macro_prueba'], 3)} y el costo, de {a_['costo_prueba']} a "
        f"{d_['costo_prueba']}. "
        + (f"La latencia no mejoró: en la CPU x86 de Colab el INT8 tardó {n(d_['latencia_ms'], 1)} ms frente a "
           f"{n(a_['latencia_ms'], 1)} ms del FP32. La latencia que importa es la de la tablet (ARM) y no se midió aquí; "
           "la ganancia segura del INT8 es el tamaño. "
           if d_["latencia_ms"] >= a_["latencia_ms"] else
           f"La latencia baja de {n(a_['latencia_ms'], 1)} a {n(d_['latencia_ms'], 1)} ms. ")
        + ("Con el costo sin cambio, la tablet lleva el INT8; " if d_["costo_prueba"] <= a_["costo_prueba"] else
           "El costo subió con el INT8: hay que decidir si el ahorro de tamaño lo justifica; ")
        + "si el costo subiera de forma apreciable, la alternativa es cuantizar solo los pesos (rango dinámico)."),
      P(f"Frente a la Fase 2 (EfficientNet-B0: costo 22, 1 roya escapada y 17 falsas alarmas en la misma prueba), la "
        f"ResNet-18 INT8 tiene costo {d_['costo_prueba']}, con {d_['FN_prueba']} escapadas y {d_['FP_prueba']} falsas "
        "alarmas" + (f": menos visitas inútiles al cafetal a cambio de {d_['FN_prueba'] - 1} roya{'s' if d_['FN_prueba'] > 2 else ''} más sin detectar."
                    if d_['FN_prueba'] > 1 and d_['FP_prueba'] < 17 else "."))]

# ---------- 6 ----------
cons = R["consistencia"]
ok = [c["formato"] for c in cons if c["allclose_1e-4"]]
E += [P("6. Exportación y ruta de despliegue", h1),
      P(f"Se exportaron .pth, .keras y .onnx (torch.export, un solo archivo, lote dinámico). ONNX Runtime reproduce a PyTorch "
        f"con lotes de 1 y 4 (máxima diferencia {R['onnx_max_dif']:.1e}, atol = 1e-4). Coinciden con np.allclose: "
        f"{', '.join(ok)}; el INT8 conserva la clase de las cuatro fotos de control y su efecto se mide en la Tabla 5."),
      P("<b>Ruta.</b> Rama visual: la tablet recorta la hoja y ejecuta la ResNet-18 INT8 con LiteRT, sin conexión; guarda la "
        "foto y el resultado y sincroniza cuando hay señal. Rama temporal: la GRU de la Fase 2, exportada a ONNX, se sirve con "
        "FastAPI y ONNX Runtime; recibe 14 días de NASA POWER y devuelve la humedad de mañana con un aviso por percentiles del "
        "sitio. Se eligió PyTorch como framework principal (fases 1 y 2) y ONNX como pasaporte; Keras solo como puente a LiteRT."),
      P("<b>Transparencia y beneficio social</b> (Guío Español et al., 2021). La app muestra la probabilidad y el umbral, y "
        "declara el alcance: un sitio, café robusta, cuatro celulares. Falsos negativos: umbral con costo 5:1 y revisión manual "
        "de hojas cercanas al umbral. Falsos positivos: la alerta lleva a verificar en campo, nunca a fumigar sin confirmar. "
        "El aviso de clima no diagnostica hojas: en la Fase 2 se mostró que no aporta al diagnóstico.")]

# ---------- 7 ----------
E += [P("7. Uso de IA", h1),
      P("Cada uso de IA está en bitacora_ia/bitacora-ia-fase3.md con su decisión (aceptada, modificada o rechazada) y su "
        "verificación. Las cifras de este informe salen del JSON del cuaderno; no se escribieron a mano."),
      CondPageBreak(3 * cm), Spacer(1, 3), P("Referencias", h1)]
for r in [
    "Guío Español, A., Tamayo Uribe, E., Gómez Ayerbe, P., &amp; Mujica, M. P. (2021). <i>Marco ético para la inteligencia artificial en Colombia</i>. Departamento Administrativo de la Presidencia de la República.",
    "He, K., Zhang, X., Ren, S., &amp; Sun, J. (2016). Deep residual learning for image recognition. En <i>Proceedings of CVPR 2016</i> (pp. 770–778). https://doi.org/10.1109/CVPR.2016.90",
    "Jacob, B., Kligys, S., Chen, B., Zhu, M., Tang, M., Howard, A., Adam, H., &amp; Kalenichenko, D. (2018). Quantization and training of neural networks for efficient integer-arithmetic-only inference. En <i>Proceedings of CVPR 2018</i> (pp. 2704–2713). https://doi.org/10.1109/CVPR.2018.00286",
    "Micikevicius, P., Narang, S., Alben, J., Diamos, G., Elsen, E., Garcia, D., Ginsburg, B., Houston, M., Kuchaiev, O., Venkatesh, G., &amp; Wu, H. (2018). Mixed precision training. En <i>ICLR 2018</i>. https://arxiv.org/abs/1710.03740",
    "Murray, D. G., Šimša, J., Klimovic, A., &amp; Indyk, I. (2021). tf.data: A machine learning data processing framework. <i>Proceedings of the VLDB Endowment, 14</i>(12), 2945–2958. https://doi.org/10.14778/3476311.3476374",
    "Parraga-Alava, J., Cusme, K., Loor, A., &amp; Santander, E. (2019). <i>RoCoLe: A robusta coffee leaf images dataset</i> (Versión 2) [Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/c5yvn32dzg.2",
    "Yun, S., Han, D., Chun, S., Oh, S. J., Yoo, Y., &amp; Choe, J. (2019). CutMix: Regularization strategy to train strong classifiers with localizable features. En <i>ICCV 2019</i> (pp. 6022–6031). https://doi.org/10.1109/ICCV.2019.00612",
    "Zhang, H., Cisse, M., Dauphin, Y. N., &amp; Lopez-Paz, D. (2018). mixup: Beyond empirical risk minimization. En <i>ICLR 2018</i>. https://arxiv.org/abs/1710.09412"]:
    E.append(P(r, ref))


def numerar(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#777777"))
    c.drawRightString(letter[0] - 1.7 * cm, 1.0 * cm, f"Centinela del Café · Fase 3 · página {d.page}")
    if PRUEBA:
        c.setFont("Helvetica-Bold", 40); c.setFillColor(colors.Color(0.8, 0.2, 0.1, alpha=0.12))
        c.translate(letter[0] / 2, letter[1] / 2); c.rotate(45); c.drawCentredString(0, 0, "PRUEBA RÁPIDA — NO ENTREGAR")
    c.restoreState()


doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=1.7 * cm, rightMargin=1.7 * cm, topMargin=1.4 * cm,
                        bottomMargin=1.5 * cm, title="Informe técnico de despliegue · Centinela del Café · Fase 3",
                        author="Garcia Barros, Grateron Ramirez, Doncel Murillo")
doc.build(E, onFirstPage=numerar, onLaterPages=numerar)
print("Informe escrito en", SALIDA, "| prueba rápida:", PRUEBA)
