from io import BytesIO
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

from inference import IMAGE_BYTES, ImageInputError, load_model, predict, preprocess, summarize
from monuments import CLASSES
from web import app

ROOT = Path(__file__).resolve().parent


class InferenceTests(unittest.TestCase):
    def test_model_shape_and_order(self):
        model = load_model()
        self.assertIs(model, load_model())
        self.assertEqual(model.input_shape, (None, 224, 224, 3))
        self.assertEqual(model.output_shape, (None, 25))
        self.assertEqual(model.count_params(), 2_597_465)
        self.assertEqual(len({monument.label for monument in CLASSES}), 25)
        self.assertEqual(CLASSES[7].label, "India gate pics")
        self.assertEqual(CLASSES[20].label, "not_monument")
        self.assertEqual(CLASSES[22].label, "tajmahal")

    def test_real_monument_inference(self):
        for name, label in [("sample-taj.jpg", "tajmahal"), ("sample-india-gate.jpg", "India gate pics")]:
            with self.subTest(name=name):
                result = predict(ROOT / name)
                self.assertEqual(result.status, "match")
                self.assertEqual(result.matches[0].monument.label, label)
                self.assertEqual(len(result.matches), 3)
                self.assertGreaterEqual(result.matches[0].score, result.matches[1].score)

    def test_real_abstention_and_negative(self):
        self.assertEqual(predict(ROOT / "sample-unknown.png").status, "unknown")
        image = BytesIO()
        Image.new("RGB", (224, 224)).save(image, format="PNG")
        image.seek(0)
        self.assertEqual(predict(image).status, "non_monument")

    def test_thresholds(self):
        for confidence, status in [(0.499, "unknown"), (0.50, "possible"), (0.75, "match")]:
            scores = np.zeros(25)
            scores[22] = confidence
            self.assertEqual(summarize(scores).status, status)
        scores = np.zeros(25)
        scores[20] = 0.5
        self.assertEqual(summarize(scores).status, "non_monument")

    def test_preprocessing_validates_decodable_still_image(self):
        with self.assertRaises(ImageInputError):
            preprocess(BytesIO(b"not an image"))
        for size, output in [((4000, 3001), "PNG"), ((24, 24), "GIF")]:
            payload = BytesIO()
            Image.new("RGB", size, "red").save(payload, format=output)
            payload.seek(0)
            with self.assertRaises(ImageInputError):
                preprocess(payload)
        processed = preprocess(ROOT / "sample-india-gate.jpg")
        self.assertEqual(processed.shape, (1, 224, 224, 3))
        self.assertEqual(processed.dtype, np.float32)


class WebTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_sample_and_upload(self):
        self.assertIn(b"Identify a monument", self.client.get("/").data)
        sample = self.client.post("/", data={"sample": "taj"})
        self.assertEqual(sample.status_code, 200)
        self.assertIn(b"Top three model scores", sample.data)
        self.assertIn(b"Agra, Uttar Pradesh", sample.data)
        data = {"photo": (BytesIO((ROOT / "sample-india-gate.jpg").read_bytes()), "photo.jpg")}
        uploaded = self.client.post("/", data=data)
        self.assertEqual(uploaded.status_code, 200)
        self.assertIn(b"New Delhi", uploaded.data)
        self.assertEqual(uploaded.headers["Cache-Control"], "no-store")
        self.assertIn(b"Unknown image", self.client.post("/", data={"sample": "shapes"}).data)

    def test_invalid_and_oversized_uploads(self):
        invalid = self.client.post("/", data={"photo": (BytesIO(b"hello"), "fake.jpg")})
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(self.client.post("/", data={}).status_code, 400)
        large = self.client.post("/", data={"photo": (BytesIO(bytes(IMAGE_BYTES + 1)), "large.jpg")})
        self.assertEqual(large.status_code, 413)

    def test_assets_are_allowlisted(self):
        self.assertEqual(self.client.get("/assets/indimon_monument_model.h5").status_code, 404)
        with self.client.get("/assets/demo.css") as asset:
            self.assertEqual(asset.status_code, 200)
