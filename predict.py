"""Print ranked predictions for one local image."""
import argparse
from pathlib import Path

from inference import ImageInputError, predict

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    try:
        result = predict(args.image)
    except ImageInputError as exc:
        parser.error(str(exc))
    print(result.status)
    for match in result.matches:
        print(f"{match.score:.1%}  {match.monument.name}")
