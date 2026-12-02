"""Evaluación con los criterios de las fases 1 y 2: umbral por costo 5·FN + FP elegido en validación (D08),
alerta binaria P(leve) + P(moderada a severa), macro-F1 de las tres clases y latencia de inferencia."""
import time

import numpy as np
import torch
from sklearn.metrics import f1_score, roc_auc_score

from . import COSTO_FN, COSTO_FP


def prob_roya(P):
    return P[:, 1] + P[:, 2]


def umbral_por_costo(y_roya, p_roya, rejilla=np.round(np.arange(0.01, 1.0, 0.01), 2)):
    """Umbral que minimiza 5·FN + FP; en empate, el mayor (menos falsas alarmas). Solo se usa en validación."""
    costos = [(COSTO_FN * int(((p_roya < u) & (y_roya == 1)).sum()) + COSTO_FP * int(((p_roya >= u) & (y_roya == 0)).sum()), -u)
              for u in rejilla]
    c, menos_u = min(costos)
    return float(-menos_u), int(c)


def metricas(y3, P, umbral):
    """Métricas de la alerta binaria con un umbral fijo y de las tres clases."""
    yb, pr = (y3 > 0).astype(int), prob_roya(P)
    alerta = pr >= umbral
    vp, fn = int((alerta & (yb == 1)).sum()), int((~alerta & (yb == 1)).sum())
    fp, vn = int((alerta & (yb == 0)).sum()), int((~alerta & (yb == 0)).sum())
    leve = y3 == 1
    return {"umbral": umbral, "costo": COSTO_FN * fn + COSTO_FP * fp, "VP": vp, "FN": fn, "FP": fp, "VN": vn,
            "recall_roya": vp / max(vp + fn, 1), "recall_leve": float(alerta[leve].mean()) if leve.any() else float("nan"),
            "auc_roya": float(roc_auc_score(yb, pr)) if len(set(yb)) > 1 else float("nan"),
            "f1_macro": float(f1_score(y3, P.argmax(1), average="macro")),
            "exactitud": float((P.argmax(1) == y3).mean())}


def probabilidades_torch(modelo, X_uint8, lote=64, dispositivo="cpu"):
    """Softmax de un modelo PyTorch sobre imágenes NHWC uint8."""
    modelo.eval(); salida = []
    with torch.no_grad():
        for i in range(0, len(X_uint8), lote):
            x = torch.from_numpy(X_uint8[i:i + lote]).permute(0, 3, 1, 2).float().div(255).to(dispositivo)
            salida.append(torch.softmax(modelo(x).float(), 1).cpu())
    return torch.cat(salida).numpy()


def latencia_resumen(funcion_una_imagen, n=100, calentamiento=10):
    """Protocolo de latencia: lote de 1, `calentamiento` pasadas que no cuentan y `n` medidas. Devuelve la mediana y
    el rango intercuartílico (RIC = p75 - p25) en milisegundos."""
    for _ in range(calentamiento):
        funcion_una_imagen()
    tiempos = []
    for _ in range(n):
        t0 = time.perf_counter(); funcion_una_imagen(); tiempos.append((time.perf_counter() - t0) * 1000)
    p25, p50, p75 = np.percentile(tiempos, [25, 50, 75])
    return {"mediana_ms": float(p50), "p25_ms": float(p25), "p75_ms": float(p75), "ric_ms": float(p75 - p25),
            "n": n, "calentamiento": calentamiento}


def latencia_ms(funcion_una_imagen, n=50, calentamiento=5):
    """Mediana de milisegundos por imagen (lote de 1), tras unas pasadas de calentamiento."""
    for _ in range(calentamiento):
        funcion_una_imagen()
    tiempos = []
    for _ in range(n):
        t0 = time.perf_counter(); funcion_una_imagen(); tiempos.append((time.perf_counter() - t0) * 1000)
    return float(np.median(tiempos))
