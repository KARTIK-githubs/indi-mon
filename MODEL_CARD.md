# INDIMON model card

**Intended use** · A portfolio and educational demo for exploring 24 supported Indian monuments from photos.

**Artifact** · Keras 2.15 H5, SHA-256 `affb76ceb2678f0d99ea3e8994d938d18a6b46b674addc89b32e6ca374dafba3`. Functional MobileNetV2 backbone with global average pooling, batch normalization, a 256-unit ReLU layer, dropout and a 25-way softmax. It has 2,597,465 parameters and accepts 224 × 224 RGB images. The 25 labels in `monuments.py` match the serialized label list examined without loading the legacy pickle. Class labels are not embedded in the H5.

**Serving** · RGB decoding and bicubic resizing follow the original inference path. Pixels are converted to float32 and divided by 255. For TensorFlow CPU 2.18.1, the loader drops the redundant `groups=1` field from depthwise convolutions on a temporary copy. A comparison with legacy Keras showed a maximum absolute score difference below 5 × 10⁻¹³ over three seeded synthetic inputs.

**Interpretation** · A top score below 50% produces Unknown. At 50% or higher, the leading non-monument label is shown as such. For supported monuments, scores below 75% are labelled Possible match. Scores are uncalibrated, and high confidence can still be wrong. The output is limited to the model’s known classes.

**Verification and limits** · The two attributed landmark demos matched their expected labels. The shipped abstract pattern fell below the abstention threshold, and a black synthetic image was classified as a non-monument. A separate simple geometric image still received a 73.7% score for Iron Pillar of Delhi, illustrating that unknown-image rejection can fail. No independent labelled test set or reproducible original split was supplied. Accuracy, aggregate precision, recall, F1, confusion matrix and rejection rates have therefore not been measured. Use `evaluate.py` with independently sourced images and report sampling, duplicates and coverage with any future metrics.
