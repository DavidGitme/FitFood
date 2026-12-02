import io
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

MODEL_PATH = Path(__file__).resolve().parents[2] / "data" / "models" / "fitfood-yoloe-seg.pt"
ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png")
MAX_SIZE_MB = 10

# Objetos que no son comida. Se le enseñan al modelo para que, si aparece
# una persona, una mano o un celular, no lo confunda con un alimento.
NON_FOOD_CLASSES = [
    "person", "hand", "face", "dog", "cat", "car", "building", "tree",
    "cell phone", "laptop", "keyboard", "book", "paper", "chair", "toy",
    "bottle", "fork", "knife", "spoon",
]

# La comida debe ocupar al menos este porcentaje de la foto para considerarla
# un plato. Evita aceptar fotos donde la comida es un detalle pequeño.
MIN_FOOD_AREA = 0.05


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


def segment_plate(model, image, food_db, conf_threshold=0.25):
    """Segmenta el plato en CPU. Devuelve (imagen anotada, lista de DetectedFood).

    Solo se conservan las clases que existen en el catálogo nutricional.
    Si la imagen no parece un plato de comida, la lista sale vacía.
    """
    # Ultralytics espera los arreglos de numpy en BGR (formato de OpenCV)
    img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    # agnostic_nms hace que cada objeto quede con una sola clase (la más probable),
    # así una mano no aparece también como "pollo".
    result = model.predict(img, conf=conf_threshold, device="cpu", verbose=False,
                           agnostic_nms=True)[0]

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

    h, w = result.masks.data[0].shape
    food_area = sum(d.area_px for d in detections) / (h * w)
    if food_area < MIN_FOOD_AREA:
        return image, []

    # plot() devuelve BGR, se pasa a RGB para mostrarla en Streamlit
    annotated = cv2.cvtColor(result[keep].plot(), cv2.COLOR_BGR2RGB)
    return annotated, detections
