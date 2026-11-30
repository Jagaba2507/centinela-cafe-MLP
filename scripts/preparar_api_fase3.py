"""Prepara la rama temporal para la API REST (D28): la GRU de la Fase 2 exportada a ONNX y sus parámetros.

1. Descarga la serie diaria de NASA POWER 1981–2026-10-31 con los mismos parámetros del cuaderno 02 (§3.1) y compara
   su SHA-256 con el registrado en la Fase 2.
2. Recalcula la normalización (media y desviación del tramo de entrenamiento, 1981-01-01 a 2012-02-27).
3. Carga `checkpoints/fase2/rnn_final.pth` y verifica que reproduce el error de la Fase 2 en validación y en prueba.
4. Exporta la GRU a `api/modelos/gru_humedad.onnx` (torch.export, un solo archivo) y verifica ONNX frente a PyTorch.
5. Escribe `api/modelos/gru_parametros.json` con la normalización, la ventana y los percentiles de la humedad.

Uso (desde la raíz del repositorio): python scripts/preparar_api_fase3.py
"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
import requests
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.fase3.exportar import exportar_onnx, verificar_onnx  # noqa: E402

LAT, LON, VARS, INICIO, FIN = -0.834206, -80.177159, ["T2M", "RH2M", "PRECTOTCORR"], 1981, "20261031"
SHA_FASE2 = "8a9ffa7bf35320dba5232faff24d7aec3fb854e4d70a9dad50de4f81ea5516d1"
RUTA = os.path.join("datos", f"nasa_power_ciidea_diario_{INICIO}_{FIN[:4]}.csv")
W = 14


def sha256(ruta):
    return hashlib.sha256(open(ruta, "rb").read()).hexdigest()


def descargar():
    partes = []
    for a in range(INICIO, int(FIN[:4]) + 1, 10):                     # por décadas, como en el cuaderno 02
        ini, fin = f"{a}0101", min(f"{a + 9}1231", FIN)
        r = requests.get("https://power.larc.nasa.gov/api/temporal/daily/point",
                         params=dict(parameters=",".join(VARS), community="AG", latitude=LAT, longitude=LON,
                                     start=ini, end=fin, format="JSON"), timeout=300)
        r.raise_for_status(); partes.append(pd.DataFrame(r.json()["properties"]["parameter"]))
    s = pd.concat(partes); s.index = pd.to_datetime(s.index, format="%Y%m%d"); s.index.name = "fecha"
    os.makedirs("datos", exist_ok=True); s.to_csv(RUTA)


class Recurrente(nn.Module):                                           # idéntica al cuaderno 02, §3.4
    def __init__(self, celda="GRU", n_in=5, oculto=64):
        super().__init__()
        self.celda = celda
        self.rnn = {"RNN": nn.RNN, "LSTM": nn.LSTM, "GRU": nn.GRU}[celda](n_in, oculto, batch_first=True)
        self.salida = nn.Linear(oculto, 1)

    def forward(self, x):
        out, _ = self.rnn(x)
        return self.salida(out[:, -1]).squeeze(-1)


def main():
    if not os.path.exists(RUTA):
        descargar()
    huella = sha256(RUTA)
    print("SHA-256 de la serie:", huella, "| igual a la Fase 2:", huella == SHA_FASE2)

    serie = pd.read_csv(RUTA, index_col="fecha", parse_dates=True)[VARS].replace(-999, np.nan)
    serie = serie.loc[:serie.dropna().index.max()].interpolate(limit=3).dropna()
    X = serie.copy()
    X["doy_sin"] = np.sin(2 * np.pi * X.index.dayofyear / 365.25)
    X["doy_cos"] = np.cos(2 * np.pi * X.index.dayofyear / 365.25)
    objetivo = serie["RH2M"].shift(-1)
    fechas = X.index; inicio_prueba = pd.Timestamp("2019-01-01")
    corte_val = fechas[int((fechas < inicio_prueba).sum() * 0.82)]
    tramo = np.where(fechas < corte_val, "entrenamiento", np.where(fechas < inicio_prueba, "validacion", "prueba"))
    ent = tramo == "entrenamiento"
    mu, sd = X[ent].mean(), X[ent].std()
    mu_y, sd_y = float(objetivo[ent].mean()), float(objetivo[ent].std())
    Xn = ((X - mu) / sd).to_numpy(np.float32)

    red = Recurrente(); red.load_state_dict(torch.load("checkpoints/fase2/rnn_final.pth", map_location="cpu")); red.eval()
    t = np.arange(W - 1, len(fechas) - 1)
    ok = (tramo[t] == tramo[t + 1]) & ~np.isnan(objetivo.to_numpy()[t])
    errores = {}
    for s in ("validacion", "prueba"):
        ts = t[ok & (tramo[t] == s)]
        xs = torch.tensor(np.stack([Xn[i - W + 1:i + 1] for i in ts]))
        with torch.no_grad():
            p = red(xs).numpy() * sd_y + mu_y
        y = objetivo.to_numpy()[ts]
        errores[s] = {"RMSE": float(np.sqrt(np.mean((y - p) ** 2))), "MAE": float(np.mean(np.abs(y - p))), "n": int(len(ts))}
    print("GRU de la Fase 2 (semilla 42):", {k: {m: round(v, 3) if isinstance(v, float) else v for m, v in e.items()}
                                              for k, e in errores.items()})

    os.makedirs("api/modelos", exist_ok=True)
    ruta_onnx = exportar_onnx(red, "api/modelos/gru_humedad.onnx", forma_ejemplo=(2, W, 5),
                              nombre_entrada="ventana", nombre_salida="humedad_normalizada")
    dif = verificar_onnx(red, ruta_onnx, formas=((1, W, 5), (8, W, 5)))
    print(f"ONNX de la GRU verificado: máxima diferencia {dif:.2e} (atol 1e-4)")

    hr_ent = serie["RH2M"][ent]
    parametros = {
        "descripcion": "GRU de la Fase 2: humedad relativa media de mañana (RH2M, %) con los 14 días previos",
        "sitio": {"nombre": "CIIDEA–ESPAM MFL", "lat": LAT, "lon": LON},
        "ventana_dias": W, "variables": list(X.columns),
        "media": mu.round(8).to_dict(), "desviacion": sd.round(8).to_dict(),
        "objetivo_media": mu_y, "objetivo_desviacion": sd_y,
        "percentiles_rh2m_entrenamiento": {str(q): float(np.percentile(hr_ent, q)) for q in (50, 75, 90)},
        "tramo_entrenamiento": [str(fechas[ent].min().date()), str(fechas[ent].max().date())],
        "serie_sha256": huella, "errores_verificacion": errores,
    }
    with open("api/modelos/gru_parametros.json", "w", encoding="utf-8") as f:
        json.dump(parametros, f, ensure_ascii=False, indent=1)
    print("Escrito api/modelos/gru_parametros.json")


if __name__ == "__main__":
    main()
