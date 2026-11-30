"""Prepara los datos de la Fase 3: recortes de 224 × 224 en carpetas train/val/test por clase, y un zip para Drive.

Usa el mismo recorte que el cuaderno 02 (§2.2: polígono de la hoja, fondo gris, sin rotar por EXIF) y la misma
partición de las fases 1 y 2 (resultados/particion.csv). Excluye el ácaro rojo (D02).

Uso (desde la raíz del repositorio):
    python scripts/preparar_datos_fase3.py [carpeta_salida]
Por defecto escribe datos/centinela_fase3_recortes_224/ y datos/centinela_fase3_recortes_224.zip (no se suben a Git).
"""
import csv
import hashlib
import io
import json
import os
import sys
import zipfile

import pandas as pd
from PIL import Image, ImageDraw

TAM, GRIS, MARGEN = 224, (124, 116, 104), 0.04
MAPA_CLASE = {"healthy": "sana", "rust_level_1": "leve", "rust_level_2": "moderada_severa",
              "rust_level_3": "moderada_severa", "rust_level_4": "moderada_severa"}
SUBCONJ = {"entrenamiento": "train", "validacion": "val", "prueba": "test"}
CANDIDATAS = [os.environ.get("ROCOLE_DIR", ""), "datos/rocole", "../RoCoLe A robusta coffee leaf images dataset"]


def buscar_rocole():
    for base in CANDIDATAS:
        if base and os.path.isdir(base):
            for raiz, dirs, _ in os.walk(base):
                if "Annotations" in dirs and "Photos" in dirs:
                    return raiz
    raise FileNotFoundError("No se encontró RoCoLe (Annotations/ y Photos/). Define ROCOLE_DIR.")


def recortar(ruta, poligono, tam=TAM, margen=MARGEN):
    """Idéntico a `recortar` del cuaderno 02, §2.2."""
    with Image.open(ruta) as im:
        ancho0, alto0 = im.size
        im.draft("RGB", (ancho0 // 2, alto0 // 2)); im = im.convert("RGB")
    s = im.width / ancho0
    pts = [(p["x"] * s, p["y"] * s) for p in poligono]
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    im = Image.composite(im, Image.new("RGB", im.size, GRIS), m)
    xs, ys = zip(*pts); dx, dy = (max(xs) - min(xs)) * margen, (max(ys) - min(ys)) * margen
    caja = (max(0, int(min(xs) - dx)), max(0, int(min(ys) - dy)), min(im.width, int(max(xs) + dx) + 1),
            min(im.height, int(max(ys) + dy) + 1))
    im = im.crop(caja)
    esc = tam / max(im.size); nuevo = (max(1, round(im.width * esc)), max(1, round(im.height * esc)))
    lienzo = Image.new("RGB", (tam, tam), GRIS)
    lienzo.paste(im.resize(nuevo, Image.BILINEAR), ((tam - nuevo[0]) // 2, (tam - nuevo[1]) // 2))
    return lienzo


def main():
    salida = sys.argv[1] if len(sys.argv) > 1 else os.path.join("datos", f"centinela_fase3_recortes_{TAM}")
    raiz = buscar_rocole()
    fotos, anot = os.path.join(raiz, "Photos"), os.path.join(raiz, "Annotations")
    with open(os.path.join(anot, "RoCoLE-json.json"), encoding="utf-8") as f:
        poligonos = {r["External ID"]: r["Label"]["Leaf"][0]["geometry"] for r in json.load(f)}  # 'Created By' se descarta
    part = pd.read_csv("resultados/particion.csv")
    part = part[part["Multiclass.Label"].isin(MAPA_CLASE)].reset_index(drop=True)
    assert len(part) == 1393, f"se esperaban 1.393 fotos sin ácaro, hay {len(part)}"

    filas = []
    for k, r in part.iterrows():
        clase, sub = MAPA_CLASE[r["Multiclass.Label"]], SUBCONJ[r["subconjunto"]]
        destino = os.path.join(salida, sub, clase); os.makedirs(destino, exist_ok=True)
        nombre = os.path.splitext(r.File)[0] + ".png"
        buf = io.BytesIO(); recortar(os.path.join(fotos, r.File), poligonos[r.File]).save(buf, "PNG", optimize=True)
        datos = buf.getvalue()
        with open(os.path.join(destino, nombre), "wb") as f:
            f.write(datos)
        filas.append({"archivo": f"{sub}/{clase}/{nombre}", "foto_original": r.File, "planta": r.planta,
                      "grupo": r.grupo, "etiqueta_rocole": r["Multiclass.Label"], "clase": clase, "subconjunto": sub,
                      "sha256_recorte": hashlib.sha256(datos).hexdigest()})
        if (k + 1) % 200 == 0:
            print(f"  {k + 1}/{len(part)} recortes")
    with open(os.path.join(salida, "manifiesto.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)

    ruta_zip = salida.rstrip("/\\") + ".zip"
    with zipfile.ZipFile(ruta_zip, "w", zipfile.ZIP_STORED) as z:          # PNG ya va comprimido
        for carpeta, _, archivos in os.walk(salida):
            for a in sorted(archivos):
                ruta = os.path.join(carpeta, a)
                z.write(ruta, os.path.relpath(ruta, os.path.dirname(salida)))
    conteo = pd.DataFrame(filas).groupby(["subconjunto", "clase"]).size().unstack()
    print(conteo.to_string())
    print(f"Zip: {ruta_zip} ({os.path.getsize(ruta_zip) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
