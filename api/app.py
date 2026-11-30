"""API REST de la rama temporal del Centinela del Café (Fase 3, D28).

La tablet diagnostica la hoja sin conexión (LiteRT). Cuando hay señal, consulta esta API para saber si la humedad de
mañana en la finca será alta, lo que ayuda a decidir cuándo adelantar visitas. La GRU de la Fase 2 corre en ONNX Runtime.

Ejecutar (desde la raíz del repositorio):
    uvicorn api.app:app --port 8000
Documentación interactiva: http://localhost:8000/docs
"""
import datetime as dt
import json
import os
from typing import List

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelos")
with open(os.path.join(DIR, "gru_parametros.json"), encoding="utf-8") as f:
    P = json.load(f)
SESION = ort.InferenceSession(os.path.join(DIR, "gru_humedad.onnx"), providers=["CPUExecutionProvider"])
VARS, W = P["variables"], P["ventana_dias"]
MEDIA = np.array([P["media"][v] for v in VARS], dtype=np.float32)
DESV = np.array([P["desviacion"][v] for v in VARS], dtype=np.float32)
P75, P90 = P["percentiles_rh2m_entrenamiento"]["75"], P["percentiles_rh2m_entrenamiento"]["90"]

app = FastAPI(title="Centinela del Café · rama temporal",
              description="Pronóstico de la humedad relativa de mañana con la GRU de la Fase 2 (NASA POWER, CIIDEA).",
              version="1.0")


class Dia(BaseModel):
    fecha: dt.date = Field(description="Día observado (AAAA-MM-DD)")
    T2M: float = Field(description="Temperatura media a 2 m (°C)")
    RH2M: float = Field(ge=0, le=100, description="Humedad relativa media a 2 m (%)")
    PRECTOTCORR: float = Field(ge=0, description="Precipitación corregida (mm/día)")


class Ventana(BaseModel):
    dias: List[Dia] = Field(min_length=W, max_length=W, description=f"Exactamente {W} días consecutivos")


class Pronostico(BaseModel):
    fecha_pronostico: dt.date
    humedad_manana_pct: float
    nivel: str
    mensaje: str
    modelo: str = "GRU · Fase 2 · ONNX Runtime"


def a_entrada(dias):
    fechas = [d.fecha for d in dias]
    if any((b - a).days != 1 for a, b in zip(fechas, fechas[1:])):
        raise HTTPException(422, f"Los {W} días deben ser consecutivos y estar en orden.")
    filas = []
    for d in dias:
        doy = d.fecha.timetuple().tm_yday
        filas.append([d.T2M, d.RH2M, d.PRECTOTCORR, np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)])
    return ((np.array(filas, dtype=np.float32) - MEDIA) / DESV)[None]


@app.get("/salud")
def salud():
    return {"estado": "ok", "ventana_dias": W, "variables": VARS[:3], "sitio": P["sitio"]["nombre"]}


@app.post("/pronostico", response_model=Pronostico)
def pronostico(ventana: Ventana):
    z = SESION.run(None, {"ventana": a_entrada(ventana.dias)})[0][0]
    hr = float(z * P["objetivo_desviacion"] + P["objetivo_media"])
    if hr >= P90:
        nivel, msg = "muy alta", "Humedad en el 10 % más alto del registro del sitio: conviene adelantar las visitas."
    elif hr >= P75:
        nivel, msg = "alta", "Humedad en el 25 % más alto del registro del sitio: priorizar la revisión de roya."
    else:
        nivel, msg = "normal", "Humedad dentro de lo habitual para el sitio."
    return Pronostico(fecha_pronostico=ventana.dias[-1].fecha + dt.timedelta(days=1), humedad_manana_pct=round(hr, 2),
                      nivel=nivel, mensaje=msg + " La alerta de cada hoja la da la foto, no el clima.")
