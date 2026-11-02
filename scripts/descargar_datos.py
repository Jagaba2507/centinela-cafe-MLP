"""Descarga las fuentes del Proyecto Centinela del Café desde su productor primario.

- RoCoLe v2 (Mendeley Data, DOI 10.17632/c5yvn32dzg.2, CC BY 4.0)
- NASA POWER, clima mensual y diario del sitio de colecta (CIIDEA, Calceta, Manabí, Ecuador)

Uso: python scripts/descargar_datos.py
Los archivos quedan en datos/, carpeta excluida del repositorio por .gitignore.
"""
import hashlib
import os
import zipfile

import pandas as pd
import requests

DATA_DIR = "datos"
URL_API = "https://data.mendeley.com/public-api/datasets/c5yvn32dzg/files"
URL_POWER = "https://power.larc.nasa.gov/api/temporal/monthly/point"
URL_POWER_DIARIO = "https://power.larc.nasa.gov/api/temporal/daily/point"
LAT, LON = -0.834206, -80.177159


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar_rocole():
    """Descarga los archivos del DOI con la API pública de Mendeley Data.

    Si la API falla, descarga el .zip a mano con «Download All» en
    https://data.mendeley.com/datasets/c5yvn32dzg/2 y guárdalo en datos/.
    """
    destino_dir = os.path.join(DATA_DIR, "rocole")
    os.makedirs(destino_dir, exist_ok=True)
    zips = [f for f in os.listdir(DATA_DIR) if f.endswith(".zip")]
    if zips:
        for nombre in zips:
            ruta = os.path.join(DATA_DIR, nombre)
            with zipfile.ZipFile(ruta) as z:
                z.extractall(destino_dir)
            print("RoCoLe:", ruta, "SHA-256:", sha256(ruta))
        return
    r = requests.get(URL_API, params={"folder_id": "root", "version": 2}, timeout=120)
    r.raise_for_status()
    for a in r.json():
        destino = os.path.join(destino_dir, a["filename"])
        if not os.path.exists(destino):
            with requests.get(a["content_details"]["download_url"], stream=True, timeout=600) as d:
                d.raise_for_status()
                with open(destino, "wb") as f:
                    for bloque in d.iter_content(1 << 20):
                        f.write(bloque)
        print("RoCoLe:", destino, "SHA-256:", sha256(destino))


def descargar_power(inicio=2018, fin=2019):
    params = dict(parameters="T2M,RH2M,PRECTOTCORR", community="AG",
                  latitude=LAT, longitude=LON, start=inicio, end=fin, format="JSON")
    r = requests.get(URL_POWER, params=params, timeout=120)
    r.raise_for_status()
    clima = pd.DataFrame(r.json()["properties"]["parameter"]).reset_index()
    clima = clima.rename(columns={"index": "periodo"})
    clima = clima[~clima["periodo"].str.endswith("13")]
    destino = os.path.join(DATA_DIR, "nasa_power_ciidea_mensual.csv")
    clima.to_csv(destino, index=False)
    print("NASA POWER:", destino, "SHA-256:", sha256(destino))


def descargar_power_diario(inicio="20190310", fin="20190502"):
    """Serie diaria desde 30 días antes de la primera foto (2019-04-09) hasta la última (2019-05-02)."""
    params = dict(parameters="T2M,RH2M,PRECTOTCORR", community="AG",
                  latitude=LAT, longitude=LON, start=inicio, end=fin, format="JSON")
    r = requests.get(URL_POWER_DIARIO, params=params, timeout=120)
    r.raise_for_status()
    diario = pd.DataFrame(r.json()["properties"]["parameter"]).reset_index()
    diario = diario.rename(columns={"index": "fecha"})
    diario["fecha"] = pd.to_datetime(diario["fecha"], format="%Y%m%d")
    diario = diario.replace(-999, float("nan"))   # -999 = dato faltante en NASA POWER
    destino = os.path.join(DATA_DIR, "nasa_power_ciidea_diario.csv")
    diario.to_csv(destino, index=False)
    print("NASA POWER diario:", destino, "SHA-256:", sha256(destino))


if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    descargar_rocole()
    descargar_power()
    descargar_power_diario()
