"""Figuras compartidas entre el cuaderno de la Fase 1 y los scripts del informe.

figura_eda: Figura 1 del informe (rediseñada el 2026-11-14 tras la observación del docente).
  A. Tamaño del efecto (d) de los 19 rasgos, con intervalo bootstrap al 95 % remuestreando
     grupos completos (planta ∪ duplicados). Responde «¿cuáles rasgos separan sana de roya?».
  B. pct_amarillo_naranja por nivel de severidad (0 = sana, 1–4 = roya). Responde «¿por qué
     se escapan las hojas de nivel 1?» y motiva la CNN de la Fase 2.
Devuelve un diccionario con las cifras que cita el texto, para no escribir números a mano.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

FAMILIAS = {
    "Lesión": ["pct_amarillo_naranja", "pct_marron"],
    "Variación del color": ["H_std", "R_std", "G_std", "B_std", "S_std", "V_std"],
    "Color medio": ["R_media", "G_media", "B_media", "H_media", "S_media", "V_media",
                    "lab_a_media", "lab_b_media", "exg_media"],
    "Textura": ["gris_std", "laplaciano_media"],
}
COLOR_SANA, COLOR_ROYA = "#2E7D32", "#C25E00"
TINTA, TINTA_2, REJILLA = "#1F1F1F", "#5F5E5A", "#E6E4DF"
# Rampa secuencial de un solo tono (naranja) para los niveles de roya 1 → 4
ROYA_NIVELES = ["#E39A55", "#CF7424", "#A84F00", "#6B3300"]


def efecto_d(x, y):
    """Diferencia de medias (roya − sana) dividida por la DE de todas las hojas (misma definición que el cuaderno)."""
    return (x[y == 1].mean() - x[y == 0].mean()) / x.std(ddof=1)


def bootstrap_d(X, y, grupos, n_rep=1000, semilla=42):
    """IC 95 % de d remuestreando grupos completos con reemplazo (las fotos de una planta no son independientes)."""
    rng = np.random.default_rng(semilla)
    unicos = np.unique(grupos)
    idx_por_grupo = {g: np.flatnonzero(grupos == g) for g in unicos}
    reps = np.empty((n_rep, X.shape[1]))
    for b in range(n_rep):
        idx = np.concatenate([idx_por_grupo[g] for g in rng.choice(unicos, len(unicos), replace=True)])
        Xb, yb = X[idx], y[idx]
        reps[b] = [efecto_d(Xb[:, j], yb) for j in range(X.shape[1])]
    return np.percentile(reps, [2.5, 97.5], axis=0)


def figura_eda(df, ruta_png, col_sev="severidad", n_rep=1000, semilla=42):
    rasgos = [r for fam in FAMILIAS.values() for r in fam]
    X = df[rasgos].to_numpy(float); y = df["y"].to_numpy(int); grupos = df["grupo"].to_numpy()
    d = np.array([efecto_d(X[:, j], y) for j in range(len(rasgos))])
    ic = bootstrap_d(X, y, grupos, n_rep, semilla)

    plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA,
                         "xtick.color": TINTA_2, "ytick.color": TINTA_2, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, (axA, axB) = plt.subplots(1, 2, figsize=(11, 5.6), gridspec_kw={"width_ratios": [1.05, 1]})

    # ---------- A · tamaño del efecto, agrupado por familia ----------
    filas, etiquetas, ypos, y_actual, cabeceras = [], [], [], 0, []
    for fam, cols in FAMILIAS.items():
        orden = sorted(cols, key=lambda c: -abs(d[rasgos.index(c)]))
        cabeceras.append((y_actual, fam)); y_actual += 1
        for c in orden:
            filas.append(rasgos.index(c)); etiquetas.append(c); ypos.append(y_actual); y_actual += 1
        y_actual += 0.4
    for x0, txt in [(0.2, "pequeño"), (0.5, "mediano"), (0.8, "grande")]:
        for signo in (1, -1):
            if -0.6 < signo * x0 < 0.95:
                axA.axvline(signo * x0, color=REJILLA, lw=1, zorder=0)
        axA.text(x0, -1.3, f"|d| = {x0:.1f}\n{txt}".replace(".", ","), ha="center", va="bottom",
                 fontsize=7, color=TINTA_2)
    axA.axvline(0, color=TINTA_2, lw=0.8, zorder=1)
    for j, yp in zip(filas, ypos):
        color = COLOR_ROYA if d[j] > 0 else COLOR_SANA
        axA.plot([ic[0, j], ic[1, j]], [yp, yp], color=color, lw=2, solid_capstyle="round", zorder=2)
        axA.plot(d[j], yp, "o", ms=6.5, color=color, mec="white", mew=1.2, zorder=3)
    axA.set_yticks([yp for yp, _ in cabeceras] + ypos, [f for _, f in cabeceras] + etiquetas, fontsize=7.5)
    for lbl in axA.get_yticklabels()[:len(cabeceras)]:
        lbl.set_fontweight("bold"); lbl.set_color(TINTA); lbl.set_fontsize(8)
    axA.set_ylim(y_actual - 0.2, -2.6); axA.set_xlim(-0.6, 0.95)
    axA.set_xlabel("d = (media roya − media sana) / DE      ·  barra = IC 95 % bootstrap por planta")
    axA.tick_params(axis="y", length=0)
    n_med = int((np.abs(d) >= 0.5).sum())
    axA.set_title(f"A. Solo {n_med} de {len(rasgos)} rasgos separan las clases con efecto mediano",
                  loc="left", fontsize=9.5, color=TINTA, pad=16)
    axA.legend(handles=[Line2D([], [], marker="o", ls="-", color=COLOR_ROYA, label="mayor en roya"),
                        Line2D([], [], marker="o", ls="-", color=COLOR_SANA, label="mayor en sana")],
               loc="lower right", frameon=False, fontsize=7.5)

    # ---------- B · la señal de pústula por severidad ----------
    rng = np.random.default_rng(semilla)
    pct = df["pct_amarillo_naranja"].to_numpy(float) * 100            # % de la hoja
    sev = df[col_sev].to_numpy(int)
    colores = [COLOR_SANA] + ROYA_NIVELES
    resumen_sev = []
    for k in range(5):
        v = pct[sev == k]
        axB.scatter(k + rng.uniform(-0.28, 0.28, len(v)), v, s=7, color=colores[k], alpha=0.35, lw=0, zorder=2)
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        axB.plot([k - 0.32, k + 0.32], [med, med], color=TINTA, lw=2, solid_capstyle="round", zorder=4)
        axB.add_patch(plt.Rectangle((k - 0.32, q1), 0.64, max(q3 - q1, 1e-6), fill=False, ec=TINTA, lw=1, zorder=3))
        ceros = float((v == 0).mean())
        axB.text(k, 22, f"n = {len(v)}\n{ceros * 100:.0f} % sin\npíxeles", ha="center", va="bottom", fontsize=7, color=TINTA_2)
        resumen_sev.append({"nivel": k, "n": int(len(v)), "ceros": ceros, "mediana_pct": float(med), "q3_pct": float(q3)})
    p90_sanas = float(np.percentile(pct[sev == 0], 90))
    nivel1_bajo_p90 = float((pct[sev == 1] <= p90_sanas).mean())
    axB.plot([-0.6, 4.4], [p90_sanas, p90_sanas], color=COLOR_SANA, lw=1, ls="--", zorder=1)
    axB.text(4.45, p90_sanas, "90 % de\nlas sanas\nqueda debajo", fontsize=7, color=TINTA_2, va="center")
    axB.set_yscale("symlog", linthresh=0.01, linscale=0.6)
    axB.set_ylim(-0.003, 60)
    axB.set_yticks([0, 0.01, 0.1, 1, 10], ["0", "0,01", "0,1", "1", "10"])
    axB.set_xticks(range(5), ["sana", "roya\nnivel 1", "nivel 2", "nivel 3", "nivel 4"])
    axB.set_xlim(-0.6, 4.9)
    axB.set_ylabel("pct_amarillo_naranja (% de la hoja, escala logarítmica)")
    axB.grid(axis="y", color=REJILLA, lw=0.8); axB.set_axisbelow(True)
    axB.set_title(f"B. La señal crece con la severidad, pero el {nivel1_bajo_p90 * 100:.0f} % de las hojas de\n"
                  f"    nivel 1 no supera la línea del 90 % de las sanas", loc="left", fontsize=9.5, color=TINTA, pad=16)
    axB.text(0, -0.25, "caja = cuartiles · línea = mediana · puntos = hojas", transform=axB.transAxes,
             fontsize=7, color=TINTA_2)

    fig.tight_layout(w_pad=3)
    fig.savefig(ruta_png, dpi=200, bbox_inches="tight")
    resumen = {"d": {r: float(d[rasgos.index(r)]) for r in rasgos},
               "ic95": {r: [float(ic[0, rasgos.index(r)]), float(ic[1, rasgos.index(r)])] for r in rasgos},
               "n_efecto_mediano": n_med, "n_efecto_pequeno_o_menos": int((np.abs(d) < 0.2).sum()),
               "n_rasgos": len(rasgos), "por_severidad": resumen_sev, "p90_sanas_pct": p90_sanas, "nivel1_bajo_p90_sanas": nivel1_bajo_p90,
               "n_rep_bootstrap": n_rep, "semilla": semilla}
    return fig, resumen
