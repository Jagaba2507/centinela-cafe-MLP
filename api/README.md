# API REST de la rama temporal (Fase 3)

**En una frase:** un servicio pequeño en la nube que recibe los últimos 14 días de clima de la finca y devuelve la humedad pronosticada para mañana, con un aviso si es alta.

La tablet diagnostica cada hoja **sin conexión** con el modelo de imagen (LiteRT). Cuando hay señal, consulta esta API. Las capas recurrentes no se llevan a la tablet porque su exportación a LiteRT es poco fiable (ficha de la Fase 3); en la nube basta con ONNX Runtime (decisión D28).

## Archivos
| Archivo | Qué es |
| --- | --- |
| `app.py` | Servicio FastAPI con `GET /salud` y `POST /pronostico` |
| `modelos/gru_humedad.onnx` | La GRU de la Fase 2 (`checkpoints/fase2/rnn_final.pth`) exportada a ONNX |
| `modelos/gru_parametros.json` | Normalización del tramo de entrenamiento, ventana, percentiles de humedad y verificación |
| `ejemplo_solicitud.json` | 14 días reales de NASA POWER (abril de 2019) para probar |

Los dos archivos de `modelos/` los genera `python scripts/preparar_api_fase3.py`, que además verifica que la GRU reproduce sus errores de la Fase 2 y que ONNX da lo mismo que PyTorch.

## Ejecutar
```bash
pip install fastapi "uvicorn[standard]" onnxruntime numpy
uvicorn api.app:app --port 8000
```
Documentación interactiva: http://localhost:8000/docs

## Ejemplo
```bash
curl -X POST http://localhost:8000/pronostico -H "Content-Type: application/json" -d @api/ejemplo_solicitud.json
```

## Cómo leer el aviso
- **normal:** la humedad de mañana está por debajo del percentil 75 del registro del sitio (1981–2012).
- **alta:** entre los percentiles 75 y 90.
- **muy alta:** por encima del percentil 90.

Los umbrales salen de la propia serie del sitio, no de una regla agronómica, y el aviso no diagnostica hojas: eso lo hace la foto (Fase 2, resultado de la rama C).
