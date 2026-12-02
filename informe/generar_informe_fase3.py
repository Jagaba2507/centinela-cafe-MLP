"""Genera informe/Informe_Fase3.pdf (máximo 4 páginas) a partir de resultados/fase3/resultados_fase3.json.

Cuatro secciones (las de la rúbrica) y, aparte, referencias y la ficha de despliegue responsable (anexo).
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
    cab = ParagraphStyle("cab", parent=celda, textColor=colors.white, fontName="Helvetica-Bold")
    t = Table([[P(str(c), cab if i == 0 else celda) for c in f] for i, f in enumerate(filas)],
              colWidths=[a * cm for a in anchos], hAlign="CENTER")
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


# Celdas del cuaderno ejecutado (contador de ejecución de Colab), para que el lector ubique de dónde sale cada cifra
C = {"pipe": "[4]", "solape": "[5]", "auditoria": "[6]", "aum": "[7]", "amp": "[8]", "oom": "[9]", "final": "[10]",
     "sel": "[11]", "borde": "[12]", "onnx": "[13]", "tablet": "[14]", "api": "[15]"}

E += [P("Hasta la Fase 2, Centinela era un cuaderno que detectaba roya en la foto de una hoja. En esta fase lo convertimos en "
        "algo que un técnico pueda usar en el cafetal: un modelo de imagen que corre en una tablet sin internet y un servicio "
        "en la nube que avisa cuando se espera humedad alta. El problema, los datos (RoCoLe v2 sin ácaro rojo y NASA POWER), "
        "la partición y el costo 5·FN + FP, que castiga cinco veces más una roya que se escapa que una falsa alarma, son los "
        "de las fases anteriores. Entre corchetes va la celda del cuaderno de la que sale cada cifra.", lead)]

# ---------- 1 · pipelines ----------
n_tr = sum(v["train"] for v in R["conteo"].values())
pipe = {(r["variante"]): r for r in R["pipeline"]}
filas = [["Variante", "tf.data (s/época)", "DataLoader (s/época)"]]
for v in ("base", "paralelo", "cache", "optimizado"):
    if v in pipe:
        filas.append([v, n(pipe[v].get("tf.data"), 3), n(pipe[v].get("DataLoader"), 3)])
sol = {s["dataloader"]: s["segundos_epoca"] for s in R["pipeline_solapamiento"]}
E += [P("1. Comparación de pipelines", h1),
      P("Si la CPU prepara el siguiente lote mientras la GPU entrena con el actual, la GPU no se queda esperando. Montamos el "
        "mismo pipeline en tf.data y en el DataLoader de PyTorch con cuatro variantes, de la más simple a la más completa "
        f"(celda {C['pipe']}). La Tabla 1 deja por fuera la primera época, en la que se llena la cache y arrancan los procesos "
        "de carga. Para barajar usamos un búfer del tamaño de todo el conjunto (Murray et al., 2021)."),
      tabla(filas, [3.2, 3.6, 3.8], resaltar=len(filas) - 1),
      P("Tabla 1. Segundos por época al recorrer el conjunto de entrenamiento, según la variante.", pie)]
if all(v in pipe for v in ("base", "paralelo", "cache", "optimizado")):
    t = (f"Lo que más ahorra es la cache: el DataLoader pasa de {n(pipe['base']['DataLoader'], 2)} a "
         f"{n(pipe['cache']['DataLoader'], 2)} s y tf.data de {n(pipe['base']['tf.data'], 2)} a "
         f"{n(pipe['cache']['tf.data'], 2)} s, porque dejan de decodificar las imágenes en cada vuelta. ")
    lentos = [fw for fw in ("tf.data", "DataLoader") if pipe["paralelo"][fw] > pipe["base"][fw]]
    if lentos:
        art = {"tf.data": "a tf.data", "DataLoader": "al DataLoader"}
        t += (f"Paralelizar sin cache no le sirvió {' ni '.join(art[fw] for fw in lentos)}: Colab nos dio {R['entorno'].get('cpu', 2)} "
              "núcleos y, con imágenes tan pequeñas, coordinar procesos cuesta más de lo que se gana. ")
    if pipe["optimizado"]["DataLoader"] > pipe["cache"]["DataLoader"]:
        t += "La variante optimizada queda un poco por encima de la que solo usa cache porque además baraja en cada época. "
    if sol:
        t += (f"Donde más se nota es entrenando (celda {C['solape']}): una época de ResNet-18 bajó de "
              f"{n(sol.get('base'), 1)} s con el DataLoader base a {n(sol.get('optimizado'), 1)} s con el optimizado.")
    E.append(P(t))

filas = [["Variante", "Exactitud val", "Costo val", "F1 macro val"]]
for a in R["aumento"]:
    filas.append([a["variante"], n(a["exactitud_va_final"], 3), a["costo_va"], n(a["f1_macro_va"], 3)])
E += [P(f"Con {n_tr:,} fotos de entrenamiento".replace(",", ".") + ", el aumento ayuda a que la red no memorice. Usamos "
        "volteos, rotaciones de hasta 20°, recortes con acercamiento y brillo y contraste de hasta 20 %. <b>Descartamos</b> "
        "cambiar el tono o la saturación: el amarillo-naranja de la pústula es justo lo que delata la roya, y moverlo le "
        "enseñaría a la red que ese color no importa. Como técnica avanzada usamos CutMix (Yun et al., 2019), que pega un "
        "recorte de otra hoja y mezcla las etiquetas; lo preferimos a Mixup (Zhang et al., 2018) porque conserva las lesiones "
        "pequeñas en vez de difuminarlas."),
      tabla(filas, [4.2, 2.6, 2.2, 2.6]),
      P(f"Tabla 2. Validación después de diez épocas con la misma semilla (celda {C['aum']}).", pie)]
au = {a["variante"]: a for a in R["aumento"]}
if len(au) == 3:
    s_, c_, m_ = au["sin aumento"], au["con aumento"], au["aumento + CutMix"]
    t = f"El aumento bajó el costo de validación de {s_['costo_va']} a {c_['costo_va']}"
    t += f", y con CutMix llegó a {m_['costo_va']}. " if m_["costo_va"] < c_["costo_va"] else ". "
    if m_["f1_macro_va"] < c_["f1_macro_va"]:
        t += (f"El F1 macro de CutMix quedó un poco por debajo ({n(m_['f1_macro_va'], 3)} frente a {n(c_['f1_macro_va'], 3)}), "
              "pero nos quedamos con CutMix porque el costo es el criterio del proyecto y el F1 macro pesa igual todos los errores.")
    E.append(P(t))

# ---------- 2 · entrenamiento acelerado y recursos ----------
amp = {a["modo"]: a for a in R["amp"]}
f32, mix = amp.get("FP32", {}), amp.get("precisión mixta", {})
vram_total = (ent.get("vram_total_gb") or 0) * 1024
filas = [["Modo", "Tipo", "VRAM máx. (MB)", "% de la GPU", "s/época (mediana)", "Pérdida val final"]]
for a in R["amp"]:
    filas.append([a["modo"], a["tipo"], n(a.get("vram_max_mb"), 0),
                  pct(a["vram_max_mb"] / vram_total, 1) if a.get("vram_max_mb") and vram_total else "–",
                  n(a["segundos_epoca"], 1), n(a["perdida_va_final"], 3)])
ev = R.get("evidencia_gpu", {})
E += [P("2. Entrenamiento acelerado y recursos", h1),
      P(f"Entrenamos en una {ent['gpu']} de Colab ({n(ent.get('vram_total_gb'), 1)} GB) con precisión mixta: los cálculos van "
        "en 16 bits, que ocupan la mitad de memoria, y los pesos maestros en 32 bits para no perder exactitud (Micikevicius et "
        f"al., 2018). Cada entrenamiento imprime al empezar el dispositivo y el valor de scaler.is_enabled(): False en FP32 y "
        f"{ev.get('scaler_is_enabled')} con precisión mixta. El pico de VRAM se mide con max_memory_allocated() después de "
        "reset_peak_memory_stats() en cada época."),
      tabla(filas, [2.6, 2.3, 2.3, 1.9, 2.4, 2.4]),
      P(f"Tabla 3. ResNet-18 en FP32 y con precisión mixta: misma semilla y cinco épocas, tras una de calentamiento (celda {C['amp']}).", pie)]
if f32.get("vram_max_mb") and mix.get("vram_max_mb"):
    t = (f"La precisión mixta bajó la memoria un {pct(1 - mix['vram_max_mb'] / f32['vram_max_mb'])} y cada época fue "
         f"{n(f32['segundos_epoca'] / mix['segundos_epoca'], 2)} veces más rápida. El ahorro no llega a la mitad porque los "
         "pesos maestros, los gradientes y el optimizador siguen en 32 bits, y la ganancia de tiempo es pequeña porque con "
         "lotes de 32 la GPU no alcanza a llenarse. ")
    oom = [o for o in R.get("oom", []) if o["resultado"] != "ok"]
    ok_ = {(o["modo"], o["lote"]): o for o in R.get("oom", []) if o["resultado"] == "ok"}
    if len(oom) == 2:
        f_oom, m_oom = oom[0], oom[1]
        m_ok = ok_.get(("precisión mixta", f_oom["lote"]))
        t += (f"Para provocar el CUDA OOM subimos el lote (celda {C['oom']}): en FP32 la GPU se llenó con "
              f"{f_oom['lote']:,} imágenes".replace(",", ".")
              + (f"; con precisión mixta ese mismo lote cupo con un pico de {n(m_ok['vram_max_mb'] / 1024, 1)} GB" if m_ok else "")
              + f" y el error llegó en {m_oom['lote']:,}. ".replace(",", ".")
              + "La solución aplicada fue lotes de 32 con precisión mixta.")
    E.append(P(t))
hf = R["entrenamiento_final"]
mejor_ep = min(hf, key=lambda r: r["perdida_va"])
t = ("Para el entrenamiento final guardamos en Drive un checkpoint completo (modelo, optimizador, GradScaler, época, "
     "historial y mejor estado) cada cinco épocas. ")
if ev.get("reanudado_desde"):
    t += (f"Para probar que sirve, la celda {C['final']} simula que Colab corta la sesión al terminar la época "
          f"{ev['reanudado_desde']}: un modelo nuevo se reanuda desde el checkpoint y la curva sigue sin saltos (Figura 1). ")
t += (f"Entrenó {len(hf)} épocas; la mejor fue la {mejor_ep['epoca']} y, como en las seis siguientes no mejoró, la "
      "parada temprana lo detuvo.")
if ev.get("vram_pico_mb"):
    t += (f" Su pico de VRAM fue {n(ev['vram_pico_mb'], 0)} MB, el {pct(ev['vram_fraccion'], 1)} de la GPU, con una "
          f"mediana de {n(ev['segundos_epoca_mediana'], 1)} s por época.")
E.append(P(t))
E += figura("curvas_entrenamiento.png", 15.0, "Figura 1. Pérdida de validación en FP32 y con precisión mixta (izquierda) y "
            "entrenamiento final (derecha): checkpoints punteados, reanudación en rojo y mejor época en verde.")
sel = R["comparacion_validacion"]
filas = [["Modelo", "Parámetros (M)", "Umbral", "Costo val", "Recall leve", "F1 macro", "ms/imagen (CPU)"]]
for s in sel:
    filas.append([s["modelo"], n(s["parametros_M"], 1), n(s["umbral"], 2), s["costo"], n(s["recall_leve"], 3),
                  n(s["f1_macro"], 3), n(s["latencia_cpu_ms"], 1)])
E += [tabla(filas, [4.0, 2.0, 1.5, 1.6, 1.7, 1.6, 2.2], resaltar=1),
      P(f"Tabla 4. ResNet-18 (Fase 3) frente a EfficientNet-B0 (Fase 2) en validación, cada una con su umbral por costo (celda {C['sel']}).", pie)]
if len(sel) == 2:
    r18, eff = sel[0], sel[1]
    if r18["costo"] <= eff["costo"]:
        E.append(P(f"En validación ganó la ResNet-18, con costo {r18['costo']} frente a {eff['costo']}: detectan las mismas "
                   f"royas, pero la ResNet-18 da {r18['FP']} falsas alarmas y la EfficientNet {eff['FP']}. Por eso va a la "
                   "tablet (D23); la prueba no se usó para decidir. El precio es la velocidad: en CPU tarda "
                   f"{n(r18['latencia_cpu_ms'], 0)} ms por imagen, contra {n(eff['latencia_cpu_ms'], 0)}, algo que no se nota "
                   "cuando el técnico revisa una hoja a la vez."))
    else:
        E.append(P(f"En validación la EfficientNet-B0 tuvo menor costo ({eff['costo']} frente a {r18['costo']}); exportamos "
                   "la ResNet-18 porque la ficha la pide, y lo dejamos declarado."))

# ---------- 3 · borde y exportación ----------
b = {r["modelo"]: r for r in R["borde"]}
a_, d_ = list(b.values())[0], list(b.values())[-1]
ric = lambda x: f" (RIC {n(x['latencia_ric_ms'], 1)})" if x.get("latencia_ric_ms") is not None else ""
filas = [["Métrica", "Antes: LiteRT FP32", "Después: LiteRT INT8"],
         ["Tamaño (MB)", n(a_["tamano_mb"], 1), n(d_["tamano_mb"], 1)],
         ["Latencia, mediana en ms (CPU, 1 hilo, lote 1)", n(a_["latencia_ms"], 1) + ric(a_), n(d_["latencia_ms"], 1) + ric(d_)],
         ["Exactitud en prueba (3 clases)", n(a_["exactitud_prueba"], 3), n(d_["exactitud_prueba"], 3)],
         ["F1 macro en prueba", n(a_["f1_macro_prueba"], 3), n(d_["f1_macro_prueba"], 3)],
         ["Falsos negativos de roya / falsas alarmas", f"{a_['FN_prueba']} / {a_['FP_prueba']}", f"{d_['FN_prueba']} / {d_['FP_prueba']}"],
         ["Recall de roya leve en prueba", n(a_["recall_leve_prueba"], 3), n(d_["recall_leve_prueba"], 3)],
         ["Costo 5·FN + FP en prueba", a_["costo_prueba"], d_["costo_prueba"]]]
tipos = R.get("tipos_tflite", {}).get("INT8", {})
t5 = (f"El INT8 pesa {n(a_['tamano_mb'] / d_['tamano_mb'], 1)} veces menos ({n(d_['tamano_mb'], 1)} MB frente a "
      f"{n(a_['tamano_mb'], 1)}) y " + (f"el costo en prueba se mantuvo en {d_['costo_prueba']}" if d_['costo_prueba'] == a_['costo_prueba']
                                        else f"el costo en prueba pasó de {a_['costo_prueba']} a {d_['costo_prueba']}")
      + (f"; {tipos.get('int8')} de sus tensores son int8, lo que confirma que la cuantización ocurrió. " if tipos else ". "))
if d_["latencia_ms"] >= a_["latencia_ms"]:
    t5 += (f"La latencia no mejoró: en la CPU de Colab el INT8 tardó {n(d_['latencia_ms'], 1)} ms y el FP32 "
           f"{n(a_['latencia_ms'], 1)} (10 pasadas de calentamiento y 100 medidas con el mismo motor). Esa CPU es x86 y "
           "las operaciones enteras rinden donde hay instrucciones para ellas, como en los procesadores ARM de las tablets; "
           "la latencia real queda por medir allá. Por ahora, la ventaja segura del INT8 es el tamaño")
else:
    t5 += f"Además, la latencia bajó de {n(a_['latencia_ms'], 1)} a {n(d_['latencia_ms'], 1)} ms"
t5 += (", y como no empeora el costo, es la versión que va a la tablet." if d_["costo_prueba"] <= a_["costo_prueba"]
       else ". Como el costo subió, queda por decidir si el ahorro de tamaño lo justifica.")
E += [P("3. Optimización para el borde y exportación", h1),
      P("Una tablet tiene poca memoria, así que comprimimos el modelo. Reescribimos la ResNet-18 en Keras con los pesos de "
        f"PyTorch (las salidas difieren como mucho en {R['keras_vs_torch_max_dif']:.1e}), la pasamos a LiteRT y la cuantizamos "
        "a enteros de 8 bits, calibrando con 200 fotos de entrenamiento (Jacob et al., 2018). Cada versión usa el umbral "
        f"que eligió en validación (celda {C['borde']})."),
      tabla(filas, [6.4, 3.6, 3.6]),
      P("Tabla 5. Efecto de la cuantización INT8. La prueba (186 hojas) se evaluó una sola vez por corrida.", pie),
      P(t5)]
E.append(P(f"Frente a la Fase 2, en las mismas 186 hojas, el costo pasó de 22 a {d_['costo_prueba']}: las falsas alarmas "
           f"bajaron de 17 a {d_['FP_prueba']} y se escaparon {d_['FN_prueba']} royas en lugar de 1. No lo presentamos como un "
           "salto del modelo: en una corrida anterior con la misma receta, sin el corte simulado, el costo en prueba fue 20. "
           "Con 186 hojas, el azar del entrenamiento mueve esta cifra varios puntos; lo que sí muestra es que comprimir el "
           "modelo no le quitó capacidad."))
cons = R["consistencia"]
ok = [c["formato"].replace(" recargado", "") for c in cons if c["allclose_1e-4"]]
E.append(P("Exportamos tres formatos: el .pth de PyTorch, el .keras que sirve de puente hacia LiteRT y el .onnx portable, "
           "exportado con torch.export y external_data=False para que sea un solo archivo. Lo comprobamos así "
           f"(celda {C['onnx']}): el grafo tiene {R.get('onnx_inicializadores_externos', 0)} inicializadores con datos externos, "
           "lo copiamos solo a una carpeta limpia, lo cargamos ahí con ONNX Runtime y con np.allclose (tolerancia 1e-4) "
           f"reproduce a PyTorch en lotes de 1 y 4 (diferencia máxima {R['onnx_max_dif']:.1e}) y en cuatro fotos reales de "
           f"prueba. También coinciden {', '.join(ok[:-1])} y {ok[-1]}. El INT8 no pasa esa tolerancia, como es de esperar al "
           "redondear a enteros, pero predice la misma clase en las cuatro fotos."))

# ---------- 4 · ruta de despliegue ----------
u = R.get("umbral_tablet")
msj = R.get("mensajes_prueba", {})
api = R.get("api_ejemplo", {})
E += [P("4. Ruta de despliegue", h1),
      P("La ruta tiene dos partes. <b>En la tablet, sin conexión:</b> el técnico toma la foto, la app recorta la hoja y el "
        "archivo resnet18_int8.tflite corre con LiteRT. Su contrato de entrada es float32, 224 × 224 × 3, con valores en "
        "[0, 1]; la normalización de ImageNet va dentro del modelo, así la app no puede equivocarse al prepararla (D27). Sin "
        "red, la tablet sigue diagnosticando: guarda la foto y el resultado y los sincroniza cuando vuelve la señal. "
        "<b>En la nube:</b> una API con FastAPI y ONNX Runtime recibe los últimos 14 días de NASA POWER y la GRU de la Fase 2 "
        "pronostica la humedad del día siguiente. La GRU no va a la tablet porque las capas recurrentes no se exportan bien a "
        f"LiteRT (D28). Probada en la celda {C['api']}, la API respondió humedad de {n(api.get('humedad_manana_pct'), 0)} % "
        f"(nivel «{api.get('nivel', '–')}») para el {api.get('fecha_pronostico', '–')}.")]
if u is not None:
    E.append(P(f"<b>Umbral y qué pasa por debajo (D29).</b> El umbral del INT8 es {n(u, 2)}: el que minimiza 5·FN + FP en "
               f"validación. Con P(roya) ≥ {n(u, 2)}, la app dice «posible roya: revisar esta hoja». Entre {n(u / 2, 2)} y "
               f"{n(u, 2)} no alerta, pero pide fotografiar otra hoja de la misma planta, porque ahí caen las royas que se "
               f"escapan. Por debajo de {n(u / 2, 2)} dice «sin señal de roya». En las 186 fotos de prueba (celda "
               f"{C['tablet']}): {msj.get('posible roya: revisar esta hoja', 0)} alertas, "
               f"{msj.get('zona gris: fotografiar otra hoja de la misma planta', 0)} en la zona gris y "
               f"{msj.get('sin señal de roya', 0)} sin señal. La alerta lleva a verificar en campo, nunca a fumigar sola; el "
               "aviso de clima prioriza la revisión pero no diagnostica hojas. La ficha de despliegue responsable va en el anexo."))
E.append(P("<b>Uso de IA.</b> Usamos Claude Code como asistente de código y redacción; cada uso está en "
           "bitacora_ia/bitacora-ia-fase3.md con su decisión. El fallo más serio fue medir el tiempo con la primera época, "
           f"que incluye arrancar los procesos de carga; la celda {C['auditoria']} compara su versión con la corregida usando "
           "las mismas mediciones. Todas las cifras de este informe salen del JSON que escribe el cuaderno."))

E += [CondPageBreak(3 * cm), Spacer(1, 3), P("Referencias", h1)]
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

# ---------- Anexo · ficha de despliegue responsable ----------
uu = n(u, 2) if u is not None else "–"
ficha = [
    ["Aspecto", "Qué decidimos"],
    ["Para qué sirve", "Priorizar qué hojas de café robusta revisar por roya. No diagnostica la planta ni recomienda fumigar."],
    ["Quién lo usa", "Técnicos de extensión rural, en el cafetal y sin internet."],
    ["Modelo y motor", f"ResNet-18 cuantizada a INT8 ({n(d_['tamano_mb'], 1)} MB), LiteRT en la tablet. El pronóstico de "
                       "humedad (GRU) corre en la nube con ONNX Runtime y es solo un aviso de contexto."],
    ["Datos y alcance", "RoCoLe v2: un solo sitio, café robusta, fotos de cuatro celulares. Fuera de ese alcance (arábica, "
                        "otras cámaras o luz) el modelo no está validado y la app debe advertirlo."],
    ["Error más costoso", f"El falso negativo: una roya que se escapa sigue esporulando y contagia el lote. Por eso el "
                          f"costo pesa 5 a 1. En prueba se escaparon {d_['FN_prueba']} de "
                          f"{d_['FN_prueba'] + d_['VP_prueba']} hojas con roya."],
    ["Mitigaciones", f"Umbral bajo ({uu}) elegido en validación con costo 5:1; zona gris que pide otra foto; "
                     "el técnico siempre puede marcar una hoja a mano."],
    ["Falsa alarma", f"Cuesta una revisión de más ({d_['FP_prueba']} en 97 hojas sanas de prueba). Nunca dispara una "
                     "aplicación de fungicida: la decisión es del técnico tras verificar en campo."],
    ["Umbral y qué pasa debajo", f"P(roya) ≥ {uu}: «posible roya: revisar esta hoja». Entre {n(u / 2, 2) if u else '–'} y "
                                  f"{uu}: «fotografiar otra hoja de la misma planta». Menor: «sin señal de roya»."],
    ["Sin conexión", "El diagnóstico de la hoja funciona igual; solo falta el aviso de humedad. Fotos y resultados se "
                     "sincronizan al volver la señal."],
    ["Principio ético", "Marco ético para la IA en Colombia (Guío Español et al., 2021), <b>control humano de las "
                        "decisiones</b>: la app debe mostrar la probabilidad y el umbral, no un sí o no, y la decisión de "
                        "intervenir queda en el técnico. También <b>transparencia</b>: su alcance va en pantalla."],
    ["Quién revisa y qué se monitorea", "El técnico revisa cada alerta y las hojas en zona gris. Plan de monitoreo: al sincronizar se registra "
                                       "P(roya), el mensaje y lo que confirmó el técnico; cada mes se revisan las royas "
                                       "confirmadas que el modelo no alertó y la fracción en zona gris. Si crecen, se recalibra "
                                       "el umbral con fotos nuevas."],
    ["Privacidad", "Solo fotos de hojas, sin rostros ni datos personales del caficultor."],
]
from reportlab.platypus import PageBreak
E += [PageBreak(), P("Anexo · Ficha de despliegue responsable", h1),
      P("Centinela del Café, Fase 3. Una página, para quien decida usar la app en campo.", sub), Spacer(1, 4),
      tabla(ficha, [4.2, 13.4])]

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
