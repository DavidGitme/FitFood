# Carpeta `data/`

| Archivo | Descripción | ¿Va a Git? |
|---|---|---|
| `fitfood_db.json` | Catálogo de 33 alimentos con valores por 100 g y categoría | Sí |
| `models/fitfood-yoloe-seg.pt` | Modelo YOLOE-seg con las clases del catálogo | No |
| `history.db` | Historial local (se crea al abrir la app) | No |

## Preparar el modelo (solo una vez, con internet)

Desde la raíz del proyecto:

```bash
pip install git+https://github.com/ultralytics/CLIP.git
python scripts/prepare_model.py
```

El script descarga `yoloe-11s-seg.pt`, le indica los 33 alimentos de `fitfood_db.json` (más algunos objetos que no son comida, para poder rechazarlos) y guarda el resultado en `data/models/fitfood-yoloe-seg.pt`. La primera vez también descarga un modelo de texto de unos 570 MB que solo se usa en este paso.

Después de esto la app funciona sin conexión. Si se agrega un alimento al JSON, hay que volver a ejecutar el script.

> Antes se usaba `yolov8n-seg.pt` (COCO), que solo conoce 10 de los 33 alimentos del catálogo. Por eso arroz, pollo, carne, arepa, frijoles, etc. nunca se detectaban.
