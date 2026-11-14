"""Regenera la Figura 1 sin ejecutar todo el cuaderno.

Usa la caché de rasgos (datos/rasgos_fase1.csv) y la partición guardada (resultados/particion.csv),
llama a src.figuras.figura_eda (la misma función que usa el cuaderno 01, sección 3) y escribe:
  resultados/figuras/eda_distribuciones.png
  resultados/figura1_resumen.json   ← cifras que cita el informe

Uso:  python scripts/generar_figura1.py
"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.figuras import figura_eda  # noqa: E402

SEVERIDAD = {"healthy": 0, "rust_level_1": 1, "rust_level_2": 2, "rust_level_3": 3, "rust_level_4": 4}

df = pd.read_csv("resultados/particion.csv").merge(pd.read_csv("datos/rasgos_fase1.csv"), on="File")
df["severidad"] = df["Multiclass.Label"].map(SEVERIDAD)
assert df["severidad"].notna().all() and len(df) == 1393, "la partición no coincide con la Fase 1"
_, resumen = figura_eda(df, "resultados/figuras/eda_distribuciones.png")
with open("resultados/figura1_resumen.json", "w", encoding="utf-8") as f:
    json.dump(resumen, f, ensure_ascii=False, indent=1)
print(f"Efecto mediano: {resumen['n_efecto_mediano']} de {resumen['n_rasgos']} | "
      f"|d| < 0,2: {resumen['n_efecto_pequeno_o_menos']} | "
      f"nivel 1 bajo el p90 de las sanas: {resumen['nivel1_bajo_p90_sanas']:.1%}")
