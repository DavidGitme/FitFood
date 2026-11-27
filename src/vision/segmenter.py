import io
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

MODEL_PATH = Path(__file__).resolve().parents[2] / "data" / "models" / "yolov8n-seg.pt"
ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png")
MAX_SIZE_MB = 10


@dataclass
class DetectedFood:
    name: str
    confidence: float
    area_px: int
    category: str


def validate_image(file_name, data):
    """Valida extensión, tamaño e integridad. Devuelve la imagen en memoria."""
    if not file_name.lower().endswith(ALLOWED_EXTENSIONS):
        raise ValueError("Formato no permitido. Usa una imagen .jpg, .jpeg o .png.")
    if len(data) > MAX_SIZE_MB * 1024 * 1024:
        raise ValueError(f"La imagen supera el límite de {MAX_SIZE_MB} MB.")
    try:
        Image.open(io.BytesIO(data)).verify()
        return Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        raise ValueError("El archivo está dañado o no es una imagen válida.")


def load_model(path=MODEL_PATH):
    if not Path(path).exists():
        raise FileNotFoundError(f"No se encontró el modelo en {path}. Revisa data/README.md.")

    from ultralytics import YOLO, settings
    settings.update({"sync": False})  # evita que Ultralytics envíe datos de uso
    return YOLO(str(path))


def segment_plate(model, image, food_db, conf_threshold=0.4):
    """Segmenta el plato en CPU. Devuelve (imagen anotada, lista de DetectedFood).

    Solo se conservan las clases que existen en el catálogo nutricional.
    """
    img = np.array(image)
    result = model.predict(img, conf=conf_threshold, device="cpu", verbose=False)[0]

    if result.masks is None:
        return image, []

    detections = []
    keep = []
    for i, (box, mask) in enumerate(zip(result.boxes, result.masks.data)):
        name = result.names[int(box.cls)]
        if name not in food_db:
            continue
        area = int(mask.sum())
        if area > 0:
            keep.append(i)
            detections.append(DetectedFood(name, float(box.conf), area, food_db[name]["category"]))

    if not detections:
        return image, []

    # plot() devuelve BGR, se pasa a RGB para mostrarla en Streamlit
    annotated = cv2.cvtColor(result[keep].plot(), cv2.COLOR_BGR2RGB)
    return annotated, detections
