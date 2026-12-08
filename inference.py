"""Image decoding and inference for the bundled H5 classifier."""
from dataclasses import dataclass
from functools import cache
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from threading import Lock

import h5py
import numpy as np
from PIL import Image
import tensorflow as tf

from monuments import CLASSES, Monument

MODEL_PATH = Path(__file__).with_name("indimon_monument_model.h5")
IMAGE_SIZE = (224, 224)
IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
IMAGE_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 12_000_000
UNKNOWN_THRESHOLD = 0.50
STRONG_THRESHOLD = 0.75
INFERENCE_LOCK = Lock()


@dataclass(frozen=True)
class Match:
    monument: Monument
    score: float


@dataclass(frozen=True)
class Prediction:
    status: str
    matches: tuple[Match, ...]


class ImageInputError(ValueError):
    pass


def preprocess(source):
    try:
        with Image.open(source) as image:
            if image.format not in IMAGE_FORMATS:
                raise ImageInputError("Choose a JPEG, PNG or WebP image.")
            if image.width * image.height > MAX_PIXELS:
                raise ImageInputError("Choose an image of 12 megapixels or smaller.")
            if getattr(image, "is_animated", False):
                raise ImageInputError("Choose a still image.")
            # Preserve the original RGB, resize and divide-by-255 inference contract.
            pixels = image.convert("RGB").resize(IMAGE_SIZE, Image.Resampling.BICUBIC)
            return np.asarray(pixels, dtype=np.float32)[None, ...] / np.float32(255)
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ImageInputError("This file could not be decoded as a supported image.") from exc


@cache
def load_model():
    # Keras 2 wrote groups=1 for depthwise convolutions. Keras 3 uses the same
    # operation without that argument. Normalize only that field on a temporary copy.
    with TemporaryDirectory(prefix="indimon-") as directory:
        compatible = Path(directory) / MODEL_PATH.name
        copyfile(MODEL_PATH, compatible)
        with h5py.File(compatible, "r+") as artifact:
            config = json.loads(artifact.attrs["model_config"])
            for layer in config["config"]["layers"]:
                if layer["class_name"] == "DepthwiseConv2D" and layer["config"].get("groups") == 1:
                    del layer["config"]["groups"]
            artifact.attrs.modify("model_config", json.dumps(config))
        model = tf.keras.models.load_model(compatible, compile=False)
    if model.input_shape != (None, 224, 224, 3) or model.output_shape != (None, len(CLASSES)):
        raise RuntimeError("The saved model does not match the input and class manifest.")
    return model


def summarize(scores):
    order = np.argsort(-np.asarray(scores), kind="stable")[:3]
    matches = tuple(Match(CLASSES[index], float(scores[index])) for index in order)
    leader = matches[0]
    if leader.score < UNKNOWN_THRESHOLD:
        status = "unknown"
    elif leader.monument.label == "not_monument":
        status = "non_monument"
    elif leader.score < STRONG_THRESHOLD:
        status = "possible"
    else:
        status = "match"
    return Prediction(status, matches)


def predict(source):
    batch = preprocess(source)
    with INFERENCE_LOCK:
        scores = np.asarray(load_model()([batch], training=False))[0]
    if not np.isfinite(scores).all():
        raise RuntimeError("The model returned invalid scores.")
    return summarize(scores)
