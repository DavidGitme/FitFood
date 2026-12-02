import io

import numpy as np
import pytest
from PIL import Image

from nutrition.calculator import calculate_nutrition, estimate_grams, load_food_db
from vision.segmenter import segment_plate, validate_image

DB = load_food_db()


# Modelo falso para probar el flujo sin descargar pesos
class FakeBox:
    def __init__(self, cls, conf):
        self.cls = cls
        self.conf = conf


class FakeMasks:
    def __init__(self, data):
        self.data = data


class FakeResult:
    def __init__(self, names, boxes, masks):
        self.names = names
        self.boxes = boxes
        self.masks = masks

    def __getitem__(self, idx):
        return self

    def plot(self):
        return np.zeros((10, 10, 3), dtype=np.uint8)


class FakeModel:
    def __init__(self, result):
        self.result = result

    def predict(self, img, **kwargs):
        return [self.result]


def image_bytes(fmt="PNG"):
    buffer = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buffer, format=fmt)
    return buffer.getvalue()


def test_zero_detections_does_not_fail():
    model = FakeModel(FakeResult({}, [], None))
    image = validate_image("mesa.png", image_bytes())
    annotated, detections = segment_plate(model, image, DB)

    assert detections == []
    assert estimate_grams(detections) == []
    items, _ = calculate_nutrition([], DB)
    assert items == []


def test_detections_with_area_and_non_food_filtered():
    masks = [np.ones((10, 10)), np.ones((10, 5)), np.ones((4, 4))]
    boxes = [FakeBox(0, 0.9), FakeBox(1, 0.8), FakeBox(2, 0.7)]
    model = FakeModel(FakeResult({0: "rice", 1: "chicken", 2: "fork"}, boxes, FakeMasks(masks)))

    annotated, detections = segment_plate(model, Image.new("RGB", (10, 10)), DB)

    assert [d.name for d in detections] == ["rice", "chicken"]
    assert all(d.area_px > 0 for d in detections)
    assert detections[1].category == "proteinas"
    assert annotated.shape == (10, 10, 3)


def test_only_non_food_is_rejected():
    boxes = [FakeBox(0, 0.9), FakeBox(1, 0.8)]
    masks = [np.ones((10, 10)), np.ones((10, 10))]
    model = FakeModel(FakeResult({0: "person", 1: "cell phone"}, boxes, FakeMasks(masks)))

    annotated, detections = segment_plate(model, Image.new("RGB", (10, 10)), DB)

    assert detections == []


def test_small_food_in_big_photo_is_rejected():
    small = np.zeros((100, 100))
    small[:2, :2] = 1  # la comida ocupa menos del 1 % de la foto
    model = FakeModel(FakeResult({0: "pizza"}, [FakeBox(0, 0.9)], FakeMasks([small])))

    annotated, detections = segment_plate(model, Image.new("RGB", (100, 100)), DB)

    assert detections == []


def test_valid_jpg():
    assert validate_image("plato.jpg", image_bytes("JPEG")).size == (20, 20)


def test_invalid_extension():
    with pytest.raises(ValueError):
        validate_image("plato.gif", image_bytes())


def test_corrupt_file():
    with pytest.raises(ValueError):
        validate_image("plato.png", b"esto no es una imagen")


def test_file_over_10mb():
    with pytest.raises(ValueError):
        validate_image("plato.png", b"0" * (10 * 1024 * 1024 + 1))
