# Carpeta `data/`

| Archivo | Descripción | ¿Va a Git? |
|---|---|---|
| `fitfood_db.json` | Catálogo de 33 alimentos con valores por 100 g y categoría | Sí |
| `models/yolov8n-seg.pt` | Pesos del modelo YOLOv8n-seg | No |
| `history.db` | Historial local (se crea al abrir la app) | No |

## Descargar el modelo (solo una vez, con internet)

Desde la raíz del proyecto:

```bash
python -c "from ultralytics import YOLO; YOLO('data/models/yolov8n-seg.pt')"
```

Después de esto la app funciona sin conexión.

Si el equipo entrena un modelo propio de alimentos, se reemplaza este archivo con el mismo nombre. Los nombres de las clases deben coincidir con las claves de `fitfood_db.json`.
