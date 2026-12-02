"""Entrenamiento de la Fase 3: precisión mixta (AMP), checkpointing cada N épocas con reanudación, parada temprana
y medición de VRAM y tiempo por época. En la T4 se usa float16 con GradScaler; en GPU Ampere o superior, bfloat16
sin escalado (Micikevicius et al., 2018). Sin GPU, el mismo código corre en FP32 (prueba rápida en CPU)."""
import copy
import os
import time

import numpy as np
import torch
import torch.nn as nn

from .aumentos import cutmix

# Lo que dejó la última llamada a `entrenar`: dispositivo, tipo de precisión mixta, scaler.is_enabled() y la época
# desde la que se reanudó (None si empezó de cero). Lo leen las celdas que imprimen la evidencia del cuaderno.
ULTIMA_CORRIDA = {}


def dtype_amp():
    """float16 en GPU anteriores a Ampere (T4); bfloat16 si la GPU lo soporta de forma nativa (L4, A100)."""
    if not torch.cuda.is_available():
        return None
    return torch.bfloat16 if torch.cuda.is_bf16_supported() and torch.cuda.get_device_capability()[0] >= 8 else torch.float16


def fijar_semillas(s=42):
    import random
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)


def entrenar(modelo, cargador_tr, cargador_va, *, epocas=30, lr=1e-4, peso_clase=None, amp=False, usar_cutmix=False,
             paciencia=6, cada_checkpoint=5, ruta_checkpoint=None, reanudar=True, semilla=42, registro=print):
    """Entrena y devuelve (modelo con el mejor estado de validación, historial). Guarda un checkpoint completo
    (modelo, optimizador, escalador, época, historial y mejor estado) cada `cada_checkpoint` épocas y al final.
    Si `reanudar` y existe el checkpoint, continúa desde ahí: sirve cuando Colab corta la sesión."""
    disp = next(modelo.parameters()).device
    en_gpu = disp.type == "cuda"
    tipo = dtype_amp() if (amp and en_gpu) else None
    escalador = torch.amp.GradScaler("cuda", enabled=tipo is torch.float16)
    opt = torch.optim.AdamW(modelo.parameters(), lr=lr, weight_decay=1e-4)
    perdida = nn.CrossEntropyLoss(weight=peso_clase.to(disp) if peso_clase is not None else None)
    gen = np.random.default_rng(semilla)
    hist, inicio, mejor, sin_mejora, mejor_estado = [], 0, np.inf, 0, None
    reanudado_desde = None

    if reanudar and ruta_checkpoint and os.path.exists(ruta_checkpoint):
        ck = torch.load(ruta_checkpoint, map_location=disp, weights_only=False)
        modelo.load_state_dict(ck["modelo"]); opt.load_state_dict(ck["optimizador"]); escalador.load_state_dict(ck["escalador"])
        hist, inicio, mejor, sin_mejora, mejor_estado = ck["historial"], ck["epoca"], ck["mejor"], ck["sin_mejora"], ck["mejor_estado"]
        reanudado_desde = inicio
        registro(f"Reanudado desde la época {inicio} ({ruta_checkpoint})")
    ULTIMA_CORRIDA.clear()
    ULTIMA_CORRIDA.update({"dispositivo": torch.cuda.get_device_name(disp) if en_gpu else "cpu",
                           "autocast": str(tipo) if tipo is not None else "desactivado",
                           "scaler_is_enabled": escalador.is_enabled(), "reanudado_desde": reanudado_desde})
    registro(f"Dispositivo: {ULTIMA_CORRIDA['dispositivo']} | autocast: {ULTIMA_CORRIDA['autocast']} | "
             f"scaler.is_enabled() = {escalador.is_enabled()}")

    def guardar(ep):
        if ruta_checkpoint:
            torch.save({"modelo": modelo.state_dict(), "optimizador": opt.state_dict(), "escalador": escalador.state_dict(),
                        "epoca": ep, "historial": hist, "mejor": mejor, "sin_mejora": sin_mejora,
                        "mejor_estado": mejor_estado, "amp": str(tipo)}, ruta_checkpoint)

    for ep in range(inicio, epocas):
        if en_gpu:
            torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize()
        t0 = time.perf_counter(); modelo.train(); suma, n = 0.0, 0
        for x, y in cargador_tr:
            x, y = x.to(disp, non_blocking=True), y.to(disp, non_blocking=True)
            objetivo = y
            if usar_cutmix and gen.random() < 0.5:                 # CutMix en la mitad de los lotes
                x, objetivo = cutmix(x, y, generador=gen)
            opt.zero_grad(set_to_none=True)
            with torch.autocast(disp.type, dtype=tipo, enabled=tipo is not None):
                loss = perdida(modelo(x), objetivo)
            escalador.scale(loss).backward(); escalador.step(opt); escalador.update()
            suma += loss.item() * len(y); n += len(y)
        if en_gpu:
            torch.cuda.synchronize()
        t_ep = time.perf_counter() - t0
        modelo.eval(); sv, nv, aciertos = 0.0, 0, 0
        with torch.no_grad():
            for x, y in cargador_va:
                x, y = x.to(disp), y.to(disp)
                with torch.autocast(disp.type, dtype=tipo, enabled=tipo is not None):
                    sal = modelo(x)
                sv += perdida(sal.float(), y).item() * len(y); nv += len(y); aciertos += int((sal.argmax(1) == y).sum())
        fila = {"epoca": ep + 1, "perdida_tr": suma / n, "perdida_va": sv / nv, "exactitud_va": aciertos / nv,
                "segundos": t_ep, "vram_max_mb": torch.cuda.max_memory_allocated() / 2**20 if en_gpu else float("nan")}
        hist.append(fila)
        registro(f"época {fila['epoca']:2d} | pérdida tr {fila['perdida_tr']:.4f} va {fila['perdida_va']:.4f} | "
                 f"exactitud va {fila['exactitud_va']:.3f} | {t_ep:.1f} s | VRAM máx {fila['vram_max_mb']:.0f} MB")
        if fila["perdida_va"] < mejor - 1e-5:
            mejor, sin_mejora, mejor_estado = fila["perdida_va"], 0, copy.deepcopy(modelo.state_dict())
        else:
            sin_mejora += 1
        if (ep + 1) % cada_checkpoint == 0:
            guardar(ep + 1)
        if sin_mejora >= paciencia:
            registro(f"Parada temprana en la época {ep + 1}; mejor pérdida de validación {mejor:.4f}")
            break
    guardar(len(hist))
    if mejor_estado is not None:
        modelo.load_state_dict(mejor_estado)
    return modelo, hist


def demostrar_oom(crear_modelo, tamanos_lote=(256, 512, 1024, 2048), lado=224, amp=False, registro=print):
    """Busca el primer tamaño de lote que agota la VRAM en un paso de entrenamiento (CUDA OOM), libera la memoria y
    devuelve una tabla. Sirve para documentar el error y probar las soluciones (lote menor, precisión mixta)."""
    if not torch.cuda.is_available():
        registro("Sin GPU: la demostración de CUDA OOM solo corre en Colab."); return []
    import gc
    filas = []
    tipo = dtype_amp() if amp else None
    for lote in tamanos_lote:
        modelo = crear_modelo().cuda(); opt = torch.optim.AdamW(modelo.parameters())
        x = y = loss = None
        torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
        oom = False
        try:
            x = torch.rand(lote, 3, lado, lado, device="cuda"); y = torch.randint(0, 3, (lote,), device="cuda")
            with torch.autocast("cuda", dtype=tipo, enabled=tipo is not None):
                loss = nn.functional.cross_entropy(modelo(x), y)
            loss.backward(); opt.step(); torch.cuda.synchronize()
            filas.append({"lote": lote, "amp": tipo is not None, "resultado": "ok",
                          "vram_max_mb": torch.cuda.max_memory_allocated() / 2**20})
        except torch.cuda.OutOfMemoryError as e:
            oom = True
            filas.append({"lote": lote, "amp": tipo is not None, "resultado": "CUDA OOM", "vram_max_mb": float("nan"),
                          "mensaje": str(e).splitlines()[0][:160]})
            registro(f"Lote {lote} (AMP={tipo is not None}): CUDA OOM")
        finally:
            del modelo, opt, x, y, loss                       # suelta todas las referencias antes de vaciar la cache
            gc.collect(); torch.cuda.empty_cache()
        if oom:
            break
    return filas
