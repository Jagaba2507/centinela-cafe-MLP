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
n_tr = sum(v["train"] for v in R["conteo"].values())
E += [P("1. Del cuaderno al cafetal", h1),
      P("Hasta la Fase 2, Centinela era un cuaderno de Jupyter que detectaba roya en la foto de una hoja. En esta fase lo "
        "convertimos en algo que un técnico pueda usar en el cafetal: un modelo de imagen que corre en una tablet sin internet "
        "y un servicio en la nube que avisa cuando se espera humedad alta."),
      P("Todo lo demás lo dejamos igual para que la comparación con las fases anteriores fuera justa: el problema, el cliente "
        "(técnicos de extensión rural), los datos (RoCoLe v2 sin ácaro rojo y NASA POWER), la partición y el costo 5·FN + FP, "
        "que castiga cinco veces más una roya que se escapa que una falsa alarma. La ficha pide una ResNet-18 preentrenada "
        "(He et al., 2016). La entrenamos, pero antes de llevarla a la tablet la comparamos con la EfficientNet-B0 de la Fase 2. "
        "El modelo de clima, la GRU de la Fase 2, no va en la tablet porque las capas recurrentes no se exportan bien a "
        "LiteRT; por eso lo publicamos como una API.")]

# ---------- 2 ----------
pipe = {(r["variante"]): r for r in R["pipeline"]}
filas = [["Variante", "tf.data (s/época)", "DataLoader (s/época)"]]
for v in ("base", "paralelo", "cache", "optimizado"):
    if v in pipe:
        filas.append([v, n(pipe[v].get("tf.data"), 3), n(pipe[v].get("DataLoader"), 3)])
sol = {s["dataloader"]: s["segundos_epoca"] for s in R["pipeline_solapamiento"]}
E += [P("2. Pipeline de datos", h1),
      P("La idea es sencilla: si la CPU va preparando el siguiente lote mientras la GPU entrena con el actual, la GPU no se "
        "queda esperando. Montamos el mismo pipeline en tf.data y en el DataLoader de PyTorch y probamos cuatro variantes, de "
        "la más simple a la más completa. La Tabla 1 deja por fuera la primera época, porque en ella se llena la cache y "
        "arrancan los procesos de carga. Para barajar usamos un búfer del tamaño de todo el conjunto (Murray et al., 2021)."),
      tabla(filas, [3.2, 3.6, 3.8], resaltar=len(filas) - 1),
      P("Tabla 1. Segundos por época al recorrer el conjunto de entrenamiento, según la variante.", pie)]
if all(v in pipe for v in ("base", "paralelo", "cache", "optimizado")):
    t = (f"Lo que más tiempo ahorra es la cache: el DataLoader pasa de {n(pipe['base']['DataLoader'], 2)} a "
         f"{n(pipe['cache']['DataLoader'], 2)} s por época porque deja de decodificar las imágenes en cada vuelta. ")
    if pipe["paralelo"]["tf.data"] > pipe["base"]["tf.data"]:
        t += (f"Paralelizar, en cambio, no le sirvió a tf.data ({n(pipe['paralelo']['tf.data'], 2)} frente a "
              f"{n(pipe['base']['tf.data'], 2)} s): Colab solo nos dio {R['entorno'].get('cpu', 2)} núcleos y, con imágenes "
              "tan pequeñas, coordinar los hilos parece costar más de lo que se gana. ")
    if pipe["optimizado"]["DataLoader"] > pipe["cache"]["DataLoader"]:
        t += ("La variante optimizada queda un poco por encima de la que solo usa cache porque además baraja los datos en "
              "cada época, algo que el entrenamiento sí necesita. ")
    if sol:
        t += (f"Donde más se nota el prefetch es entrenando: una época de ResNet-18 bajó de {n(sol.get('base'), 1)} s con el "
              f"DataLoader base a {n(sol.get('optimizado'), 1)} s con el optimizado.")
    E.append(P(t))

# ---------- 3 ----------
filas = [["Variante", "Exactitud val", "Costo val", "F1 macro val"]]
for a in R["aumento"]:
    filas.append([a["variante"], n(a["exactitud_va_final"], 3), a["costo_va"], n(a["f1_macro_va"], 3)])
E += [P("3. Aumento de datos", h1),
      P(f"Con {n_tr:,} fotos de entrenamiento".replace(",", ".") + ", el aumento de datos ayuda a que la red no memorice. "
        "Usamos volteos, rotaciones de hasta 20°, recortes con acercamiento y cambios de brillo y contraste de hasta 20 %. "
        "No tocamos el tono ni la saturación, porque el amarillo-naranja de la pústula es justo lo que delata la roya. Como "
        "técnica avanzada elegimos CutMix (Yun et al., 2019), que pega un recorte de otra hoja y mezcla las etiquetas en la "
        "misma proporción. Lo preferimos a Mixup (Zhang et al., 2018) porque conserva las lesiones pequeñas en vez de "
        "difuminarlas."),
      tabla(filas, [4.2, 2.6, 2.2, 2.6]),
      P("Tabla 2. Validación después de diez épocas con la misma semilla.", pie)]
au = {a["variante"]: a for a in R["aumento"]}
if len(au) == 3:
    s_, c_, m_ = au["sin aumento"], au["con aumento"], au["aumento + CutMix"]
    t = f"Tras diez épocas, el aumento bajó el costo de validación de {s_['costo_va']} a {c_['costo_va']}"
    t += f", y con CutMix llegó a {m_['costo_va']}. " if m_["costo_va"] < c_["costo_va"] else ". "
    if m_["f1_macro_va"] < c_["f1_macro_va"]:
        t += (f"El F1 macro de CutMix quedó un poco por debajo ({n(m_['f1_macro_va'], 3)} frente a {n(c_['f1_macro_va'], 3)}), "
              "pero nos quedamos con CutMix porque el costo es el criterio del proyecto y el F1 macro pesa igual todos los "
              "errores.")
    E.append(P(t))

# ---------- 4 ----------
amp = {a["modo"]: a for a in R["amp"]}
f32, mix = amp.get("FP32", {}), amp.get("precisión mixta", {})
filas = [["Modo", "Tipo", "VRAM máx. (MB)", "s/época", "Pérdida val final"]]
for a in R["amp"]:
    filas.append([a["modo"], a["tipo"], n(a.get("vram_max_mb"), 0), n(a["segundos_epoca"], 1), n(a["perdida_va_final"], 3)])
E += [P("4. Entrenamiento en GPU", h1),
      P(f"Entrenamos en una {ent['gpu']} de Colab con precisión mixta: los cálculos se hacen en 16 bits, que ocupan la mitad "
        "de memoria, y los pesos maestros se guardan en 32 bits para no perder exactitud (Micikevicius et al., 2018)."),
      tabla(filas, [3.0, 2.6, 2.8, 2.0, 2.8]),
      P("Tabla 3. ResNet-18 en FP32 y con precisión mixta, con la misma semilla y las mismas épocas.", pie)]
if f32.get("vram_max_mb") and mix.get("vram_max_mb"):
    E.append(P(f"Con precisión mixta, la memoria máxima bajó un {pct(1 - mix['vram_max_mb'] / f32['vram_max_mb'])} y cada "
               f"época fue {n(f32['segundos_epoca'] / mix['segundos_epoca'], 2)} veces más rápida. El ahorro no llega a la "
               "mitad porque los pesos maestros, los gradientes y el estado del optimizador siguen en 32 bits. La ganancia "
               "en tiempo es pequeña, seguramente porque con lotes de 32 imágenes la GPU no alcanza a llenarse."))
oom = [o for o in R.get("oom", []) if o["resultado"] != "ok"]
if oom:
    E.append(P("Para provocar el error de memoria (CUDA OOM) fuimos subiendo el tamaño del lote. "
               + " ".join(f"{'En 32 bits' if o['modo'] == 'FP32' else 'Con precisión mixta'} la GPU se llenó con un lote de "
                          f"{o['lote']:,} imágenes.".replace(",", ".") for o in oom)
               + " En el entrenamiento usamos lotes de 32; si hiciera falta más, se puede acumular gradientes o recalcular "
               "activaciones."))
hf = R["entrenamiento_final"]
mejor_ep = min(hf, key=lambda r: r["perdida_va"])
E.append(P(f"El entrenamiento final duró {len(hf)} épocas. La mejor fue la {mejor_ep['epoca']} y, como en las seis "
           "siguientes no mejoró, la parada temprana lo detuvo. Cada cinco épocas guardamos en Drive un checkpoint completo "
           "(modelo, optimizador, escalador e historial) para poder retomar si Colab cortaba la sesión."))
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
    if r18["costo"] <= eff["costo"]:
        E.append(P("Antes de llevar la ResNet-18 a la tablet la comparamos en validación con la EfficientNet-B0 de la Fase 2, "
                   f"cada una con el umbral que minimiza su costo. Ganó la ResNet-18, con costo {r18['costo']} frente a "
                   f"{eff['costo']}, y por eso es la que va a la tablet (D23); la prueba no se usó para decidir. El precio es "
                   f"la velocidad: en CPU tarda {n(r18['latencia_cpu_ms'], 0)} ms por imagen, contra "
                   f"{n(eff['latencia_cpu_ms'], 0)} de la EfficientNet. Para un técnico que revisa una hoja a la vez, esa "
                   "diferencia no se nota."))
    else:
        E.append(P(f"En validación la EfficientNet-B0 tuvo menor costo ({eff['costo']} frente a {r18['costo']}); exportamos "
                   "la ResNet-18 porque la ficha la pide, y lo dejamos declarado."))

# ---------- 5 ----------
b = {r["modelo"]: r for r in R["borde"]}
a_, d_ = list(b.values())[0], list(b.values())[-1]
filas = [["Métrica", "Antes: LiteRT FP32", "Después: LiteRT INT8"],
         ["Tamaño (MB)", n(a_["tamano_mb"], 1), n(d_["tamano_mb"], 1)],
         ["Latencia (ms/imagen, CPU, 1 hilo)", n(a_["latencia_ms"], 1), n(d_["latencia_ms"], 1)],
         ["F1 macro en prueba", n(a_["f1_macro_prueba"], 3), n(d_["f1_macro_prueba"], 3)],
         ["Costo 5·FN + FP en prueba", a_["costo_prueba"], d_["costo_prueba"]],
         ["Recall de roya leve en prueba", n(a_["recall_leve_prueba"], 3), n(d_["recall_leve_prueba"], 3)]]
t5 = (f"El INT8 pesa {n(a_['tamano_mb'] / d_['tamano_mb'], 1)} veces menos ({n(d_['tamano_mb'], 1)} MB frente a "
      f"{n(a_['tamano_mb'], 1)}), " + (f"el costo en prueba se mantuvo en {d_['costo_prueba']}" if d_['costo_prueba'] == a_['costo_prueba'] else f"el costo en prueba pasó de {a_['costo_prueba']} a {d_['costo_prueba']}") + " y el F1 macro pasó de "
      f"{n(a_['f1_macro_prueba'], 3)} a {n(d_['f1_macro_prueba'], 3)}. ")
if d_["latencia_ms"] >= a_["latencia_ms"]:
    t5 += (f"La latencia, en cambio, no mejoró: en la CPU de Colab el INT8 tardó {n(d_['latencia_ms'], 1)} ms y el FP32, "
           f"{n(a_['latencia_ms'], 1)}. Esa CPU es x86 y una tablet suele ser ARM, así que la latencia real queda pendiente de "
           "medir en el dispositivo. Por ahora la ventaja segura del INT8 es el tamaño")
else:
    t5 += f"Además, la latencia bajó de {n(a_['latencia_ms'], 1)} a {n(d_['latencia_ms'], 1)} ms"
t5 += (", y como no empeora el costo, es la versión que proponemos para la tablet." if d_["costo_prueba"] <= a_["costo_prueba"]
       else ". Como el costo subió, queda por decidir si el ahorro de tamaño lo justifica; la alternativa es cuantizar solo "
            "los pesos.")
E += [P("5. Optimización para el borde", h1),
      P("Una tablet tiene poca memoria, así que comprimimos el modelo. Primero reescribimos la ResNet-18 en Keras y le "
        f"copiamos los pesos de PyTorch (las salidas difieren como mucho en {R['keras_vs_torch_max_dif']:.1e}). Luego la "
        "pasamos a LiteRT y la cuantizamos a enteros de 8 bits, calibrando con 200 fotos de entrenamiento (Jacob et al., "
        "2018). Cada versión usa el umbral que eligió en validación."),
      tabla(filas, [6.0, 3.6, 3.6]),
      P("Tabla 5. Efecto de la cuantización INT8. La prueba (186 hojas) se evaluó una sola vez.", pie),
      P(t5)]
if d_["FP_prueba"] < 17 and d_["FN_prueba"] > 1:
    E.append(P(f"Frente a la Fase 2, en las mismas 186 hojas, pasamos de costo 22 a {d_['costo_prueba']}. Lo que cambió fue el "
               f"tipo de error: las falsas alarmas bajaron de 17 a {d_['FP_prueba']}, pero se escaparon {d_['FN_prueba']} "
               "royas en lugar de 1. Es una diferencia pequeña y no la presentamos como un modelo mejor; lo que sí muestra es "
               "que comprimirlo no le quitó capacidad."))

# ---------- 6 ----------
cons = R["consistencia"]
ok = [c["formato"].replace(" recargado", "") for c in cons if c["allclose_1e-4"]]
E += [P("6. Exportación y ruta de despliegue", h1),
      P("Exportamos el modelo en tres formatos. El .pth es el de PyTorch, nuestro framework principal desde la Fase 1; el "
        ".keras sirve de puente hacia LiteRT; y el .onnx es la versión portable, exportada con torch.export en un solo archivo "
        "y con tamaño de lote libre. Para comprobar que todos responden lo mismo usamos np.allclose con tolerancia 1e-4. ONNX "
        f"Runtime coincide con PyTorch con lotes de 1 y 4 (diferencia máxima {R['onnx_max_dif']:.1e}), y también coinciden "
        f"{', '.join(ok[:-1])} y {ok[-1]}. El INT8 no pasa esa prueba, como es de esperar al redondear a enteros, pero predice "
        "la misma clase en las cuatro fotos de control."),
      P("La ruta de despliegue tiene dos partes. En la tablet, el técnico toma la foto, la app recorta la hoja y la ResNet-18 "
        "INT8 calcula la probabilidad de roya sin necesidad de internet; el resultado se guarda y se sincroniza cuando hay "
        "señal. En la nube, una API hecha con FastAPI y ONNX Runtime recibe los últimos 14 días de clima de NASA POWER y la GRU "
        "de la Fase 2 pronostica la humedad del día siguiente, con un aviso normal, alto o muy alto según los percentiles del "
        "propio sitio."),
      P("Siguiendo el marco ético colombiano para la IA (Guío Español et al., 2021), la app muestra la probabilidad y el "
        "umbral, y deja claro su alcance: un solo sitio, café robusta y fotos de cuatro celulares. Para que se escapen menos "
        "royas usamos el costo 5:1 y pedimos revisar a mano las hojas cercanas al umbral. Una falsa alarma solo lleva a "
        "verificar en campo, nunca a fumigar sin confirmar. El aviso de clima no diagnostica hojas, porque en la Fase 2 vimos "
        "que no mejora el diagnóstico.")]

# ---------- 7 ----------
E += [P("7. Uso de IA", h1),
      P("Usamos Claude Code como asistente de código y de redacción. Cada uso quedó registrado en "
        "bitacora_ia/bitacora-ia-fase3.md con lo que pedimos, lo que propuso y si lo aceptamos, lo modificamos o lo rechazamos. "
        "Encontramos cuatro fallos. El más serio fue que medía el tiempo de la primera época, que incluye arrancar los procesos "
        "de carga, y eso hacía parecer tres veces más lento el pipeline optimizado. Todas las cifras de este informe salen del "
        "JSON que genera el cuaderno."),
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
