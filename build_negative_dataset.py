"""Sample unique local images for the non-monument training category."""
import argparse
import hashlib
from pathlib import Path
import random
import shutil

from PIL import Image

FORMATS = {".jpg", ".jpeg", ".png"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    sources = [source.resolve() for source in args.sources]
    output = args.output.resolve()
    if args.count < 1 or not all(source.is_dir() for source in sources):
        parser.error("Provide existing source directories and a positive sample count.")
    if any(output == source or source in output.parents or output in source.parents for source in sources):
        parser.error("The output and source directories must be separate.")
    paths = sorted({path for source in sources for path in source.rglob("*")
                    if path.is_file() and path.suffix.lower() in FORMATS})
    random.Random(args.seed).shuffle(paths)
    output.mkdir(parents=True, exist_ok=True)
    written = 0
    for path in paths:
        try:
            with Image.open(path) as image:
                if image.format not in {"JPEG", "PNG"} or image.width * image.height > 12_000_000:
                    continue
                extension = ".jpg" if image.format == "JPEG" else ".png"
                image.verify()
        except (OSError, Image.DecompressionBombError):
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        target = output / (digest + extension)
        if target.exists():
            continue
        shutil.copyfile(path, target)
        written += 1
        if written >= args.count:
            break
    if not written:
        parser.error("No eligible new images were copied.")
    print(f"Copied {written} unique files to {output}.")


if __name__ == "__main__":
    main()
