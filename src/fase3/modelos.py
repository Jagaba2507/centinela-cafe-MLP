"""Modelos de la Fase 3.

`ResNet18Centinela` (PyTorch) y `resnet18_keras` (Keras) son dos implementaciones equivalentes de la misma red (D25):
la de Keras replica capa a capa la ResNet-18 de torchvision y `copiar_pesos_a_keras` le pasa los pesos entrenados.
Ambas reciben la foto recortada en [0, 1] y normalizan por dentro con la media y la desviación de ImageNet (D27).
"""
import numpy as np
import torch
import torch.nn as nn

from . import CLASES, DESV_IMAGENET, MEDIA_IMAGENET


class ResNet18Centinela(nn.Module):
    def __init__(self, preentrenada=True, n_clases=len(CLASES), p_drop=0.2):
        super().__init__()
        from torchvision import models
        pesos = models.ResNet18_Weights.IMAGENET1K_V1 if preentrenada else None
        self.red = models.resnet18(weights=pesos)
        self.red.fc = nn.Sequential(nn.Dropout(p_drop), nn.Linear(self.red.fc.in_features, n_clases))
        self.register_buffer("media", torch.tensor(MEDIA_IMAGENET).view(1, 3, 1, 1))
        self.register_buffer("desv", torch.tensor(DESV_IMAGENET).view(1, 3, 1, 1))

    def forward(self, x):                                  # x: (n, 3, 224, 224) en [0, 1]
        return self.red((x - self.media) / self.desv)      # logits de las 3 clases


def contar_parametros(modelo):
    return sum(p.numel() for p in modelo.parameters())


# ------------------------------------------------------------------ Keras
def resnet18_keras(n_clases=len(CLASES), nombre="resnet18_centinela"):
    """ResNet-18 de torchvision escrita en Keras (NHWC). El relleno explícito (ZeroPadding2D + 'valid') reproduce el
    padding de PyTorch; BatchNorm usa epsilon = 1e-5 como en PyTorch."""
    import keras
    from keras import layers as L

    def conv(x, filtros, k, s, nombre):
        if k > 1:
            x = L.ZeroPadding2D(k // 2, name=f"{nombre}_pad")(x)
        return L.Conv2D(filtros, k, strides=s, padding="valid", use_bias=False, name=nombre)(x)

    def bn(x, nombre):
        return L.BatchNormalization(epsilon=1e-5, momentum=0.9, name=nombre)(x)

    def bloque(x, filtros, s, nombre):
        atajo = x
        y = L.ReLU()(bn(conv(x, filtros, 3, s, f"{nombre}_conv1"), f"{nombre}_bn1"))
        y = bn(conv(y, filtros, 3, 1, f"{nombre}_conv2"), f"{nombre}_bn2")
        if s != 1 or x.shape[-1] != filtros:
            atajo = bn(conv(x, filtros, 1, s, f"{nombre}_down"), f"{nombre}_downbn")
        return L.ReLU()(L.Add()([y, atajo]))

    entrada = keras.Input((224, 224, 3), name="entrada")                       # foto en [0, 1]
    x = L.Normalization(mean=list(MEDIA_IMAGENET), variance=[d ** 2 for d in DESV_IMAGENET], name="imagenet")(entrada)
    x = L.ReLU()(bn(conv(x, 64, 7, 2, "conv1"), "bn1"))
    x = L.ZeroPadding2D(1)(x); x = L.MaxPooling2D(3, 2)(x)                     # tras ReLU, rellenar con 0 = con -inf
    for i, (filtros, s) in enumerate([(64, 1), (128, 2), (256, 2), (512, 2)], start=1):
        x = bloque(x, filtros, s, f"layer{i}_0")
        x = bloque(x, filtros, 1, f"layer{i}_1")
    x = L.GlobalAveragePooling2D()(x)
    x = L.Dropout(0.2)(x)
    salida = L.Dense(n_clases, name="fc")(x)                                   # logits
    return keras.Model(entrada, salida, name=nombre)


def copiar_pesos_a_keras(modelo_torch, modelo_keras):
    """Copia los pesos de ResNet18Centinela al modelo Keras. Conv: (out, in, kh, kw) → (kh, kw, in, out)."""
    sd = {k: v.detach().cpu().numpy() for k, v in modelo_torch.red.state_dict().items()}

    def poner_conv(nombre_k, clave_t):
        modelo_keras.get_layer(nombre_k).set_weights([sd[f"{clave_t}.weight"].transpose(2, 3, 1, 0)])

    def poner_bn(nombre_k, clave_t):
        modelo_keras.get_layer(nombre_k).set_weights([sd[f"{clave_t}.{p}"] for p in
                                                      ("weight", "bias", "running_mean", "running_var")])

    poner_conv("conv1", "conv1"); poner_bn("bn1", "bn1")
    for i in range(1, 5):
        for b in range(2):
            n, t = f"layer{i}_{b}", f"layer{i}.{b}"
            poner_conv(f"{n}_conv1", f"{t}.conv1"); poner_bn(f"{n}_bn1", f"{t}.bn1")
            poner_conv(f"{n}_conv2", f"{t}.conv2"); poner_bn(f"{n}_bn2", f"{t}.bn2")
            if f"{t}.downsample.0.weight" in sd:
                poner_conv(f"{n}_down", f"{t}.downsample.0"); poner_bn(f"{n}_downbn", f"{t}.downsample.1")
    modelo_keras.get_layer("fc").set_weights([sd["fc.1.weight"].T, sd["fc.1.bias"]])
    return modelo_keras


def comparar_salidas(modelo_torch, modelo_keras, imagenes_01, atol=1e-4):
    """Logits de ambos modelos sobre las mismas imágenes NHWC en [0, 1]; devuelve (máxima diferencia, ¿iguales?)."""
    modelo_torch.eval()
    with torch.no_grad():
        lt = modelo_torch(torch.from_numpy(imagenes_01).permute(0, 3, 1, 2).float()).numpy()
    lk = np.asarray(modelo_keras(imagenes_01.astype(np.float32), training=False))
    return float(np.abs(lt - lk).max()), bool(np.allclose(lt, lk, atol=atol))
