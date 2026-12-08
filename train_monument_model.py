"""Optional CPU training recipe. It does not overwrite the released H5."""
import argparse
from pathlib import Path

import tensorflow as tf

from inference import IMAGE_SIZE
from monuments import CLASSES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--validation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="A new .keras checkpoint")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--imagenet", action="store_true", help="Explicitly download MobileNetV2 weights if absent")
    args = parser.parse_args()
    train, validation = args.train.resolve(), args.validation.resolve()
    if train == validation or train in validation.parents or validation in train.parents:
        parser.error("Supply separate training and validation directories with no shared images.")
    if args.epochs < 1 or args.output.suffix != ".keras" or args.output.exists():
        parser.error("Use at least one epoch and a new .keras output path.")
    tf.keras.utils.set_random_seed(args.seed)
    tf.config.experimental.enable_op_determinism()
    names = [item.label for item in CLASSES]

    def dataset(path, shuffle):
        return tf.keras.utils.image_dataset_from_directory(
            path, class_names=names, image_size=IMAGE_SIZE, interpolation="bicubic",
            batch_size=32, shuffle=shuffle, seed=args.seed,
        ).map(lambda pixels, label: (tf.clip_by_value(pixels, 0.0, 255.0) / 255.0, label))

    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(*IMAGE_SIZE, 3), include_top=False, weights="imagenet" if args.imagenet else None,
    )
    backbone.trainable = not args.imagenet
    model = tf.keras.Sequential([
        tf.keras.Input(shape=(*IMAGE_SIZE, 3)),
        tf.keras.layers.RandomRotation(0.055, seed=args.seed),
        tf.keras.layers.RandomZoom(0.20, seed=args.seed),
        tf.keras.layers.RandomFlip("horizontal", seed=args.seed),
        backbone,
        tf.keras.layers.GlobalAveragePooling2D(),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.Dense(256, activation="relu"),
        tf.keras.layers.Dropout(0.5, seed=args.seed),
        tf.keras.layers.Dense(len(names), activation="softmax"),
    ])
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(dataset(train, True), validation_data=dataset(validation, False), epochs=args.epochs)
    model.save(args.output)


if __name__ == "__main__":
    main()
