"""Exportación y optimización para el borde.

ONNX: exportador basado en torch.export (predeterminado desde PyTorch 2.9) con `external_data=False`, para obtener un
único archivo .onnx sin el .onnx.data aparte; se verifica con onnx.checker y np.allclose(atol=1e-4) en lotes de 1 y 4.
LiteRT: el modelo Keras (pesos copiados de PyTorch, D25) se convierte en FP32 y con cuantización entera INT8 tras el
entrenamiento, calibrada con un conjunto representativo de entrenamiento (Jacob et al., 2018).
"""
import os

import numpy as np
import torch


def tamano_mb(ruta):
    total = os.path.getsize(ruta)
    if os.path.exists(ruta + ".data"):
        total += os.path.getsize(ruta + ".data")
    return total / 2**20


# ------------------------------------------------------------------ ONNX
def exportar_onnx(modelo, ruta, forma_ejemplo=(2, 3, 224, 224), nombre_entrada="entrada", nombre_salida="salida"):
    """Exporta con torch.export y lote dinámico; devuelve la ruta. Un único archivo: sin .onnx.data."""
    import onnx
    modelo = modelo.eval().cpu()
    x = torch.rand(*forma_ejemplo)
    lote = torch.export.Dim("lote", min=1, max=1024)
    torch.onnx.export(modelo, (x,), ruta, input_names=[nombre_entrada], output_names=[nombre_salida],
                      dynamic_shapes=({0: lote},), external_data=False, dynamo=True)
    assert not os.path.exists(ruta + ".data"), "el exportador escribió los pesos aparte (.onnx.data)"
    onnx.checker.check_model(ruta)
    return ruta


def verificar_onnx(modelo, ruta, formas=((1, 3, 224, 224), (4, 3, 224, 224)), atol=1e-4, semilla=0):
    """Compara PyTorch y ONNX Runtime con lotes distintos del de ejemplo. Devuelve la máxima diferencia."""
    import onnxruntime as ort
    sesion = ort.InferenceSession(ruta, providers=["CPUExecutionProvider"])
    nombre = sesion.get_inputs()[0].name
    g = torch.Generator().manual_seed(semilla); dif = 0.0
    modelo = modelo.eval().cpu()
    for forma in formas:
        X = torch.rand(*forma, generator=g)
        with torch.no_grad():
            a = modelo(X).numpy()
        b = sesion.run(None, {nombre: X.numpy()})[0]
        assert np.allclose(a, b, atol=atol), f"ONNX difiere de PyTorch en la forma {forma}"
        dif = max(dif, float(np.abs(a - b).max()))
    return dif


# ------------------------------------------------------------------ LiteRT
def interprete_litert(ruta_o_bytes):
    """Intérprete de LiteRT: usa el paquete ai-edge-litert si está; si no, el de TensorFlow."""
    try:
        from ai_edge_litert.interpreter import Interpreter
    except ImportError:
        import tensorflow as tf
        Interpreter = tf.lite.Interpreter
    kw = {"model_content": ruta_o_bytes} if isinstance(ruta_o_bytes, (bytes, bytearray)) else {"model_path": ruta_o_bytes}
    it = Interpreter(num_threads=1, **kw); it.allocate_tensors()
    return it


def convertir_litert(modelo_keras, ruta, int8=False, representativas=None):
    """Keras → LiteRT (.tflite). Con int8=True: cuantización entera tras el entrenamiento; la entrada y la salida
    siguen en float32 para que la app no cambie su preprocesamiento."""
    import contextlib
    import io
    import tensorflow as tf
    with contextlib.redirect_stdout(io.StringIO()):              # el convertidor imprime toda la firma del grafo
        conv = tf.lite.TFLiteConverter.from_keras_model(modelo_keras)
    if int8:
        assert representativas is not None, "la cuantización INT8 necesita un conjunto representativo"

        def generador():
            for img in representativas:                         # NHWC float32 en [0, 1], una imagen por paso
                yield [img[None].astype(np.float32)]
        conv.optimizations = [tf.lite.Optimize.DEFAULT]
        conv.representative_dataset = generador
        conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    with contextlib.redirect_stdout(io.StringIO()):
        contenido = conv.convert()
    with open(ruta, "wb") as f:
        f.write(contenido)
    return ruta


def predecir_litert(ruta, X_01, lote=1):
    """Logits de un .tflite sobre imágenes NHWC float en [0, 1], una por una (como en la tablet)."""
    it = interprete_litert(ruta)
    ent, sal = it.get_input_details()[0], it.get_output_details()[0]
    salidas = []
    for img in X_01:
        it.set_tensor(ent["index"], img[None].astype(np.float32)); it.invoke()
        salidas.append(it.get_tensor(sal["index"])[0].copy())
    return np.stack(salidas)


def softmax(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z)
    return e / e.sum(1, keepdims=True)
