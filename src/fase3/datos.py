"""Datos de la Fase 3: lectura de carpetas, pipelines en PyTorch (DataLoader) y TensorFlow (tf.data), y tiempos.

Los recortes salen de `scripts/preparar_datos_fase3.py`: `<raiz>/{train,val,test}/{sana,leve,moderada_severa}/*.png`,
224 × 224, la misma partición de las fases 1 y 2. Las imágenes se entregan como float en [0, 1]; la normalización de
ImageNet va dentro del modelo (D27).
"""
import glob
import os
import time

import numpy as np
from PIL import Image

from . import CLASES


def listar(raiz, subconjunto):
    """Rutas y etiquetas (0, 1, 2) de un subconjunto, en orden determinista."""
    rutas, etiquetas = [], []
    for k, c in enumerate(CLASES):
        archivos = sorted(glob.glob(os.path.join(raiz, subconjunto, c, "*.png")))
        rutas += archivos; etiquetas += [k] * len(archivos)
    return rutas, np.array(etiquetas, dtype=np.int64)


def cargar_arreglo(rutas):
    """Todas las imágenes en memoria como uint8 (n, 224, 224, 3); sirve para evaluar y para la cuantización."""
    return np.stack([np.asarray(Image.open(r).convert("RGB")) for r in rutas])


# ------------------------------------------------------------------ PyTorch
import torch
from torch.utils.data import Dataset


class Hojas(Dataset):
    """Lee cada PNG con PIL. Con cache=True decodifica todo una vez y lo guarda en RAM (uint8), así cada proceso de
    carga (worker) parte con las imágenes listas; es el equivalente de .cache() en tf.data."""

    def __init__(self, rutas, etiquetas, transformacion=None, cache=False):
        self.rutas, self.y, self.t = list(rutas), np.asarray(etiquetas), transformacion
        self.cache = torch.from_numpy(cargar_arreglo(self.rutas)).permute(0, 3, 1, 2).contiguous() if cache else None

    def __len__(self):
        return len(self.rutas)

    def __getitem__(self, i):
        if self.cache is not None:
            img = self.cache[i]
        else:
            img = torch.from_numpy(np.array(Image.open(self.rutas[i]).convert("RGB"))).permute(2, 0, 1)
        x = img.float().div(255)
        if self.t is not None:
            x = self.t(x)
        return x, int(self.y[i])


def dataset_torch(rutas, etiquetas, transformacion=None, cache=False):
    return Hojas(rutas, etiquetas, transformacion, cache)


def dataloader(ds, lote=32, optimizado=True, barajar=True, semilla=42):
    """DataLoader sin optimizar (0 workers) u optimizado (workers, pin_memory, prefetch_factor, workers persistentes)."""
    from torch.utils.data import DataLoader
    g = torch.Generator().manual_seed(semilla)
    if not optimizado:
        return DataLoader(ds, batch_size=lote, shuffle=barajar, num_workers=0, generator=g)
    workers = max(1, min(4, (os.cpu_count() or 2)))
    return DataLoader(ds, batch_size=lote, shuffle=barajar, num_workers=workers, pin_memory=torch.cuda.is_available(),
                      prefetch_factor=2, persistent_workers=True, generator=g)


# ------------------------------------------------------------------ TensorFlow
def pipeline_tf(rutas, etiquetas, lote=32, variante="optimizado", aumento=None, semilla=42):
    """El mismo pipeline en tf.data. Variantes: 'base' (map secuencial, sin cache ni prefetch), 'paralelo',
    'cache' (paralelo + cache) y 'optimizado' (paralelo + cache + shuffle + prefetch(AUTOTUNE))."""
    import tensorflow as tf
    AUTOTUNE = tf.data.AUTOTUNE

    def carga(ruta, y):
        img = tf.io.decode_png(tf.io.read_file(ruta), channels=3)
        return tf.cast(img, tf.float32) / 255.0, y

    ds = tf.data.Dataset.from_tensor_slices((list(rutas), etiquetas))
    paralelo = None if variante == "base" else AUTOTUNE
    ds = ds.map(carga, num_parallel_calls=paralelo)
    if variante in ("cache", "optimizado"):
        ds = ds.cache()                                            # se llena en la primera época
    if variante == "optimizado":
        ds = ds.shuffle(len(rutas), seed=semilla, reshuffle_each_iteration=True)   # búfer = tamaño del conjunto
    ds = ds.batch(lote)
    if aumento is not None:                                        # aumento por lote, después de la cache
        ds = ds.map(lambda x, y: (aumento(x, training=True), y), num_parallel_calls=paralelo)
    if variante == "optimizado":
        ds = ds.prefetch(AUTOTUNE)
    return ds


# ------------------------------------------------------------------ tiempos
def medir_epocas(iterable_por_epoca, n_epocas=3, trabajo=None):
    """Segundos por época al recorrer el pipeline. `trabajo(lote)` simula el cómputo del modelo si se pasa.
    Devuelve la lista de tiempos: la primera época incluye llenar la cache."""
    tiempos = []
    for _ in range(n_epocas):
        t0 = time.perf_counter()
        for lote in iterable_por_epoca():
            if trabajo is not None:
                trabajo(lote)
        tiempos.append(time.perf_counter() - t0)
    return tiempos
