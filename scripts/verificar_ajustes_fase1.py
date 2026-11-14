"""Verificación de los ajustes a la Fase 1 (revisión del 2026-11-14).

1. Fecha EXIF: compara DateTimeOriginal (fecha de toma, tag 36867) con DateTime
   (fecha de modificación, tag 306) en las 1.560 fotos. Si coinciden en todas,
   la corrección de `leer_meta` no cambia ninguna cifra de la Fase 1.
2. Etiquetas contradictorias: de los pares duplicados de `resultados/duplicados.csv`
   (SHA-256 idéntico o dHash con Hamming <= 2), cuenta los que tienen etiquetas distintas.

Uso:
    python scripts/verificar_ajustes_fase1.py
Busca RoCoLe en ROCOLE_DIR, datos/rocole o "../RoCoLe A robusta coffee leaf images dataset".
Escribe resultados/verificacion_fecha_exif.csv y resultados/duplicados_etiqueta_distinta.csv.
"""
import csv
import os
from collections import Counter

from PIL import Image

CANDIDATAS = [os.environ.get("ROCOLE_DIR", ""), "datos/rocole",
              "../RoCoLe A robusta coffee leaf images dataset"]


def buscar_fotos():
    for base in CANDIDATAS:
        if base and os.path.isdir(os.path.join(base, "Photos")):
            return os.path.join(base, "Photos")
    raise FileNotFoundError("No se encontró RoCoLe/Photos. Define ROCOLE_DIR.")


def verificar_fechas(dir_fotos):
    filas = []
    for nombre in sorted(os.listdir(dir_fotos)):
        with Image.open(os.path.join(dir_fotos, nombre)) as im:
            ex = im.getexif()
            original, modificacion = ex.get_ifd(0x8769).get(36867), ex.get(306)
        filas.append({"File": nombre, "DateTimeOriginal": original, "DateTime": modificacion,
                      "coinciden": original == modificacion})
    with open("resultados/verificacion_fecha_exif.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    distintas = sum(not r["coinciden"] for r in filas)
    sin_original = sum(r["DateTimeOriginal"] is None for r in filas)
    print(f"1. Fecha EXIF: {len(filas)} fotos | DateTimeOriginal != DateTime en {distintas} | "
          f"sin DateTimeOriginal: {sin_original}")
    return distintas


def verificar_etiquetas():
    with open("resultados/duplicados.csv", encoding="utf-8") as f:
        pares = list(csv.DictReader(f))
    distintos = [p for p in pares if p["etiqueta_a"] != p["etiqueta_b"]]
    for p in distintos:
        p["involucra_acaro"] = "red_spider_mite" in (p["etiqueta_a"], p["etiqueta_b"])
        p["sana_vs_roya"] = "healthy" in (p["etiqueta_a"], p["etiqueta_b"]) and not p["involucra_acaro"]
    campos = list(pares[0]) + ["involucra_acaro", "sana_vs_roya"]
    with open("resultados/duplicados_etiqueta_distinta.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos); w.writeheader(); w.writerows(distintos)
    tipos = Counter("ácaro vs otra" if p["involucra_acaro"] else
                    "sana vs roya" if p["sana_vs_roya"] else "nivel de roya distinto" for p in distintos)
    exactos = sum(p["mismo_sha256"] == "True" for p in distintos)
    print(f"2. Duplicados: {len(pares)} pares | con etiqueta distinta: {len(distintos)} "
          f"({exactos} son el mismo archivo byte a byte) | {dict(tipos)}")


if __name__ == "__main__":
    os.makedirs("resultados", exist_ok=True)
    verificar_fechas(buscar_fotos())
    verificar_etiquetas()
