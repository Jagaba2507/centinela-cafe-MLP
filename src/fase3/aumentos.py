"""Aumento de datos de la Fase 3 (D26).

Cinco transformaciones, las mismas en PyTorch y en Keras:
    volteo horizontal y vertical  la hoja no tiene orientación preferida en la foto
    rotación de ±20°              el técnico no fotografía la hoja siempre derecha
    recorte con acercamiento      cambia la distancia de la cámara (escala 0,8 a 1,0)
    brillo y contraste ±20 %      luz de campo distinta (sol, sombra, nublado)
NO se cambia el tono ni la saturación: el amarillo-naranja de la pústula es la señal diagnóstica (Fase 2, D26).
Técnica avanzada: CutMix (Yun et al., 2019), que pega un parche de otra hoja y mezcla las etiquetas por área.
"""
import numpy as np
import torch

from . import GRIS

GRIS_01 = tuple(c / 255 for c in GRIS)


def transformaciones_torch():
    from torchvision.transforms import v2
    return v2.Compose([
        v2.RandomHorizontalFlip(),
        v2.RandomVerticalFlip(),
        v2.RandomRotation(20, fill=list(GRIS_01)),
        v2.RandomResizedCrop(224, scale=(0.8, 1.0), ratio=(0.9, 1.1), antialias=True),
        v2.ColorJitter(brightness=0.2, contrast=0.2, saturation=0, hue=0),   # tono y saturación intactos
    ])


def capa_aumento_keras(semilla=42):
    import keras
    return keras.Sequential([
        keras.layers.RandomFlip("horizontal_and_vertical", seed=semilla),
        keras.layers.RandomRotation(20 / 360, fill_mode="constant", fill_value=0.5, seed=semilla),
        keras.layers.RandomZoom((-0.2, 0.0), seed=semilla),             # acercamiento de hasta 20 %
        keras.layers.RandomBrightness(0.2, value_range=(0, 1), seed=semilla),
        keras.layers.RandomContrast(0.2, seed=semilla),
    ], name="aumento")


def cutmix(x, y, n_clases=3, alfa=1.0, generador=None):
    """CutMix por lote: cada imagen recibe un rectángulo de otra del mismo lote; la etiqueta es la mezcla de ambas
    en proporción al área. Devuelve (x mezclado, y suave de forma (n, n_clases))."""
    g = generador if generador is not None else np.random.default_rng()
    n, _, alto, ancho = x.shape
    lam = g.beta(alfa, alfa)
    perm = torch.from_numpy(g.permutation(n)).to(x.device)
    h, w = int(alto * np.sqrt(1 - lam)), int(ancho * np.sqrt(1 - lam))
    cy, cx = g.integers(alto), g.integers(ancho)
    y0, y1 = max(cy - h // 2, 0), min(cy + h // 2, alto)
    x0, x1 = max(cx - w // 2, 0), min(cx + w // 2, ancho)
    x = x.clone(); x[:, :, y0:y1, x0:x1] = x[perm, :, y0:y1, x0:x1]
    lam_real = 1 - (y1 - y0) * (x1 - x0) / (alto * ancho)
    y1h = torch.nn.functional.one_hot(y, n_clases).float()
    return x, lam_real * y1h + (1 - lam_real) * y1h[perm]


def grilla_3x3(imagenes_originales, transformacion, ruta_png, semilla=42):
    """Figura con 3 hojas: original y dos versiones aumentadas de cada una (grilla 3 × 3)."""
    import matplotlib.pyplot as plt
    torch.manual_seed(semilla)
    fig, axs = plt.subplots(3, 3, figsize=(7.5, 7.5))
    for i, img in enumerate(imagenes_originales[:3]):
        x = torch.from_numpy(img).permute(2, 0, 1).float().div(255)
        vistas = [x, transformacion(x), transformacion(x)]
        for j, v in enumerate(vistas):
            axs[i, j].imshow(v.permute(1, 2, 0).clamp(0, 1).numpy()); axs[i, j].axis("off")
            axs[i, j].set_title("original" if j == 0 else f"aumentada {j}", fontsize=9)
    plt.tight_layout(); plt.savefig(ruta_png, dpi=150, bbox_inches="tight")
    return fig
