"""Evaluate the released classifier on an independent, directory-labelled image set."""
import argparse
import json
from pathlib import Path

import numpy as np

from inference import ImageInputError, predict
from monuments import CLASSES

UNKNOWN = "__unknown__"
LABELS = [item.label for item in CLASSES] + [UNKNOWN]


def ratio(numerator, denominator):
    return float(numerator / denominator) if denominator else None


def evaluate(root):
    matrix = np.zeros((len(LABELS), len(LABELS)), dtype=int)
    raw_correct = raw_count = 0
    index = {label: position for position, label in enumerate(LABELS)}
    skipped = []
    for folder in sorted(root.iterdir()):
        if not folder.is_dir():
            continue
        if folder.name not in index:
            raise ValueError(f"Unrecognized label directory: {folder.name}")
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                continue
            try:
                result = predict(path)
            except ImageInputError:
                skipped.append(str(path.relative_to(root)))
                continue
            top = result.matches[0].monument.label
            predicted = UNKNOWN if result.status == "unknown" else top
            matrix[index[folder.name], index[predicted]] += 1
            if folder.name != UNKNOWN:
                raw_count += 1
                raw_correct += folder.name == top
    total = matrix.sum()
    if not total:
        raise ValueError("No supported, decodable evaluation images were found.")
    per_class = {}
    for i, label in enumerate(LABELS):
        tp = int(matrix[i, i])
        expected, predicted = int(matrix[i].sum()), int(matrix[:, i].sum())
        per_class[label] = {
            "support": expected, "precision": ratio(tp, predicted), "recall": ratio(tp, expected),
            "f1": ratio(2 * tp, expected + predicted),
        }
    known_monuments = matrix[[i for i, label in enumerate(LABELS) if label not in {UNKNOWN, "not_monument"}]]
    out = matrix[-1]
    return {
        "evaluated_images": int(total),
        "raw_top1_accuracy_on_supported_labels": ratio(raw_correct, raw_count),
        "accuracy_with_abstention": ratio(matrix.trace(), total),
        "macro_f1_present_labels": float(np.mean([v["f1"] for v in per_class.values() if v["support"] > 0])),
        "per_class": per_class,
        "unknown_abstention_rate": ratio(out[-1], out.sum()),
        "unknown_or_non_monument_rejection_rate": ratio(out[-1] + out[index["not_monument"]], out.sum()),
        "known_monument_rejected_as_unknown_or_non_monument_rate": ratio(
            known_monuments[:, -1].sum() + known_monuments[:, index["not_monument"]].sum(), known_monuments.sum()
        ),
        "confusion_matrix_labels": LABELS,
        "confusion_matrix_rows_expected_columns_predicted": matrix.tolist(),
        "skipped_images": skipped,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(evaluate(args.data), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
