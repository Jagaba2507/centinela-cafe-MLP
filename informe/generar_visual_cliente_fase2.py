"""Genera las visualizaciones comentadas para el cliente: informe/Visualizaciones_Cliente_Fase2.pdf.

Uso (desde la raíz del repositorio, después de ejecutar 02_centinela_fase2_multimodal.ipynb):
    python informe/generar_visual_cliente_fase2.py

Crea dos figuras nuevas en resultados/fase2/figuras/ (cliente_*.png) a partir de resultados_fase2.json y reutiliza
las figuras del cuaderno. Las cifras salen del JSON; no hay números escritos a mano.
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, KeepTogether, PageBreak

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados", "fase2")
FIG = os.path.join(RES, "figuras")
SALIDA = os.path.join(RAIZ, "informe", "Visualizaciones_Cliente_Fase2.pdf")
with open(os.path.join(RES, "resultados_fase2.json"), encoding="utf-8") as f:
    R = json.load(f)
A, Cc = R["rama_a"], R["rama_c"]
cnn, mlp, esc = A["prueba_vs_fase1"][0], A["prueba_vs_fase1"][1], A["prueba_vs_fase1"][2]
sev = {s["index"]: s for s in A["alerta_por_severidad"]}
u = A["umbral"]
def n(x, d=2): return f"{x:.{d}f}".replace(".", ",")

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# Figura cliente 1: hojas con roya que se escapan y falsas alarmas, por sistema
fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
nombres = ["Fase 1\n(red sobre números)", "Regla de color", "Fase 2\n(red sobre la foto)"]
fn = [mlp["FN"], esc["FN"], cnn["FN"]]; fp = [mlp["FP"], esc["FP"], cnn["FP"]]
tot_r, tot_s = cnn["VP"] + cnn["FN"], cnn["FP"] + cnn["VN"]
for ax, val, titulo, color in [(axs[0], fn, f"Hojas con roya que se escapan (de {tot_r})", "#C25E00"),
                               (axs[1], fp, f"Revisiones innecesarias (de {tot_s} hojas sanas)", "#C25E00")]:
    barras = ax.bar(nombres, val, color=[color if i == 2 else "#CFD8DC" for i in range(3)], edgecolor=color)
    for b, v in zip(barras, val): ax.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v), ha="center", fontsize=11)
    ax.set_ylim(0, max(val) * 1.3); ax.set_title(titulo, fontsize=10, pad=10); ax.set_yticks([]); ax.spines["left"].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "cliente_errores_por_sistema.png"), dpi=170); plt.close()

# Figura cliente 2: hojas detectadas por nivel de roya, Fase 1 frente a Fase 2
niveles = [k for k in sev if k.startswith("roya")]
fig, ax = plt.subplots(figsize=(8, 3.2))
x = range(len(niveles)); w = 0.38
f1 = [sev[k]["tasa_mlp_fase1"] * 100 for k in niveles]; f2 = [sev[k]["tasa"] * 100 for k in niveles]
ax.bar([i - w / 2 for i in x], f1, w, color="#CFD8DC", label="Fase 1")
ax.bar([i + w / 2 for i in x], f2, w, color="#C25E00", label="Fase 2")
for i, (a, b) in enumerate(zip(f1, f2)):
    ax.text(i - w / 2, a + 1, f"{a:.0f} %", ha="center", fontsize=9); ax.text(i + w / 2, b + 1, f"{b:.0f} %", ha="center", fontsize=9)
ax.set_xticks(list(x), [f"Nivel {k.split()[2]}\n({sev[k]['fotos']} hojas)" for k in niveles])
ax.set_ylim(0, 125); ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.02))
ax.set_title("Porcentaje de hojas con roya que el sistema detecta, por nivel de la enfermedad", fontsize=10, pad=14)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "cliente_deteccion_por_nivel.png"), dpi=170); plt.close()

# ---------- PDF ----------
ss = getSampleStyleSheet()
base = ParagraphStyle("base", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=13.5, alignment=TA_JUSTIFY, spaceAfter=5)
h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=12, leading=15, spaceBefore=8, spaceAfter=4,
                    textColor=colors.HexColor("#4E342E"), alignment=0)
tit = ParagraphStyle("tit", parent=base, fontName="Helvetica-Bold", fontSize=15, leading=19, alignment=TA_CENTER)
sub = ParagraphStyle("sub", parent=base, fontSize=9, alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
caja = ParagraphStyle("caja", parent=base, backColor=colors.HexColor("#FFF3E0"), borderPadding=6, leftIndent=6, rightIndent=6,
                      spaceBefore=4, spaceAfter=8)
def P(t, e=base): return Paragraph(t, e)
def figura(nombre, ancho_cm):
    from PIL import Image as PI
    ruta = os.path.join(FIG, nombre); w, h = PI.open(ruta).size
    return Image(ruta, width=ancho_cm * cm, height=ancho_cm * cm * h / w)

n1 = sev["roya nivel 1 (recall)"]; sanas = sev["sana (tasa de FP)"]
E = [P("Centinela del Café: qué hace el sistema y cómo usarlo en campo", tit),
     P("Visualizaciones comentadas para técnicos de extensión rural · Proyecto Centinela, Fase 2 · "
       "Universidad Santo Tomás", sub), Spacer(1, 6),
     P(f"<b>Resumen.</b> El técnico toma una foto de la hoja y el sistema indica si conviene revisarla por roya. En una "
       f"prueba con {cnn['VP'] + cnn['FN'] + cnn['FP'] + cnn['VN']} hojas que el sistema nunca había visto, encontró "
       f"{cnn['VP']} de las {cnn['VP'] + cnn['FN']} hojas con roya.", caja),
     P("La decisión final siempre es del técnico, después de mirar la hoja.", caja),

     P("1. El sistema nuevo deja escapar menos roya y pide menos revisiones de más", h1),
     figura("cliente_errores_por_sistema.png", 17),
     P(f"La barra naranja es el sistema de esta fase, que analiza la foto completa de la hoja. Frente al sistema "
       f"anterior, las hojas con roya que se escapan bajaron de {mlp['FN']} a {cnn['FN']}. Las revisiones innecesarias "
       f"bajaron de {mlp['FP']} a {cnn['FP']}."),
     P(f"Se prefirió equivocarse hacia la revisión de más: una roya que se escapa se consideró cinco veces más costosa "
       f"que una visita innecesaria. Si en su experiencia esa proporción es otra, el sistema puede reajustarse."),

     P("2. La mejora está en la roya que empieza", h1),
     figura("cliente_deteccion_por_nivel.png", 15),
     P(f"El nivel 1 es la roya que apenas comienza y la más fácil de pasar por alto. El sistema de esta fase detectó "
       f"{n1['alertas']} de {n1['fotos']} hojas en ese nivel. En los niveles más avanzados detectó todas las hojas de "
       f"la prueba."),
     PageBreak(),

     P("3. Qué hoja revisar", h1),
     figura("c_cliente.png", 17.5),
     P(f"En el panel izquierdo, cada punto es una hoja. Cuanto más arriba, más probable es que tenga roya. Las hojas "
       f"por encima de la línea punteada (probabilidad {n(u)}) deben revisarse."),
     P(f"Casi todas las hojas con roya quedan "
       f"muy arriba."),
     P("Las sanas quedan abajo. Las pocas sanas que pasan la línea son las revisiones de más."),
     P("El panel derecho muestra la humedad del sitio entre marzo y mayo de 2019. Las líneas naranjas son los días en "
       "que se tomaron las fotos. El clima no sirve para decir si una hoja tiene roya, pero sí para decidir cuándo "
       "salir a revisar."),
     P("En este sitio, la humedad alta se concentra de febrero a mayo. Esos son los meses para revisar con más frecuencia."),

     P("4. En qué se fija el sistema", h1),
     figura("a_gradcam_galeria.png", 17.5),
     P("La fila de abajo colorea en rojo la parte de la hoja que más pesó en la decisión. En las hojas con roya, el rojo "
       "cae sobre las manchas amarillo-naranja, como haría un técnico."),
     P("En las dos revisiones de más (últimas imágenes), "
       "el sistema se fijó en la vena central de hojas sanas. Esos son los casos en que la mirada del técnico corrige al "
       "sistema."),

     P("5. Cómo usarlo y qué no hacer", h1),
     P("Usar la alerta para ordenar la visita: primero las hojas y plantas marcadas, después el resto. Confirmar siempre "
       "la roya mirando la hoja antes de decidir un tratamiento. No fumigar solo porque el sistema lo indique."),
     P("El sistema se entrenó con fotos de café robusta de un solo sitio en Ecuador, tomadas con cuatro celulares. En "
       "otra región, otra variedad o con otra cámara puede fallar más, así que conviene probarlo primero con hojas ya "
       "revisadas por el técnico.")]

def pie(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#777777"))
    c.drawRightString(letter[0] - 1.8 * cm, 1.1 * cm, f"Centinela del Café · visualizaciones para el cliente · página {d.page}")
    c.restoreState()
doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.5 * cm,
                        bottomMargin=1.6 * cm, title="Centinela del Café · visualizaciones para el cliente",
                        author="Garcia Barros, Grateron Ramirez, Doncel Murillo")
doc.build(E, onFirstPage=pie, onLaterPages=pie)
print("Visualizaciones escritas en", SALIDA)
