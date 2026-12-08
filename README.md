# INDIMON

[Try the live demo](https://indimon.vercel.app/).

INDIMON is a computer-vision demo for exploring Indian monuments. Upload a photo or choose an example to see the trained classifier’s top three scores and a short description of the leading monument when the score clears the demo threshold.

## Run locally

Use Python 3.12 on a supported TensorFlow CPU platform. On Windows, a Linux environment such as WSL is also suitable.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe web.py
```

Open http://127.0.0.1:5000. On Linux or macOS, use `python3.12 -m venv .venv` and `.venv/bin/python` for the remaining commands.

```text
python -m unittest -v test
python predict.py sample-taj.jpg
python evaluate.py --data /path/to/independent-test-set
```

## Model and evaluation

Flask handles uploads, TensorFlow runs the bundled MobileNetV2-based H5 classifier on CPU, and HTML, CSS and JavaScript render the interface. There are 24 monument labels and one non-monument label. The [model card](MODEL_CARD.md) describes the artifact, preprocessing, results and limitations. The ordered [monument catalog](monuments.py) has the complete label list and curated descriptions. Heritage references include the [UNESCO India list](https://whc.unesco.org/en/statesparties/in/).

Two attributed landmark examples and synthetic images exercise the release. These examples do not establish accuracy, precision, recall, F1 or reliable rejection on unseen images. For those metrics, provide `evaluate.py` a separate directory containing one subdirectory per ground-truth label, using the exact label strings in the catalog. Use `__unknown__` for unsupported landmarks or other out-of-distribution cases. The report includes the confusion matrix, per-class precision, recall and F1, top-1 accuracy and the unknown rejection rate. Keep photographs, near-duplicates and alternate crops of the same photograph out of both training and evaluation splits.

## Optional training and hosting

`train_monument_model.py --help` documents the separate training and validation directories and seed. Training transforms activate only during training. `build_negative_dataset.py --help` samples from local datasets you already have rights to use. Training writes a separate checkpoint.

Vercel discovers Flask through `app.py` on Python 3.12 and installs the locked Linux dependencies from `uv.lock`. The function bundles the original H5, template, and demo assets. Large Functions on Fluid Compute support the full TensorFlow CPU dependency. The 4 MiB upload cap leaves room for multipart form overhead.

The Dockerfile serves Flask with one Gunicorn worker on the supplied `PORT` or 7860. The server validates still JPEG, PNG and WebP images, limits uploads to 4 MiB and 12 megapixels, and does not save photos. The old static MobileNet page and pickle inference path were retired.

## Credits

INDIMON was created by the original project team. This repository is a fork of [Sandraa16012007/indi-mon](https://github.com/Sandraa16012007/indi-mon). The original trained artifact and label order are preserved. See the upstream repository and commit history for contributor attribution.

- [Front of Taj Mahal](https://commons.wikimedia.org/wiki/File:Front_of_Taj_Mahal.jpg) by Vidhi Grover, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Wikimedia thumbnail, cropped in the sample card.
- [India gate, New Delhi](https://commons.wikimedia.org/wiki/File:India_gate_,new_delhi.jpg) by Keep learning new, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Wikimedia thumbnail, cropped in the sample card.
- Abstract pattern is a synthetic fixture created for this demo.
