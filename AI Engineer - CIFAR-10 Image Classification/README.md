# CIFAR-10 Image Classification

A small CNN built from scratch in PyTorch to classify CIFAR-10 images into 10 classes.

## Project structure
```
├── cifar10_cnn.ipynb   # data, training, evaluation, ONNX
├── requirements.txt    # dependencies
└── README.md
```
Running the notebook also creates `data/`, `model.pt` and `model.onnx`.

## Training setup
| Setting | Value |
|---|---|
| Data | 50,000 training and 10,000 test images |
| Preprocessing | Normalization (mean 0.5, std 0.5) |
| Augmentation | Random crop (padding 4), horizontal flip |
| Data loading | DataLoader, batch size 128, 2 workers |
| Loss | Cross-entropy |
| Optimizer | Adam, learning rate 0.001 |
| Scheduler | Cosine annealing |
| Epochs | 20 |
| Seed | 42 |

## Model design decisions
- **Three convolution layers (32, 64, 128 filters):** learn increasingly complex features while staying small.
- **BatchNorm:** makes training faster and more stable.
- **ReLU and max pooling:** add non-linearity and reduce the image size.
- **Residual block (after the 64-filter layer):** the skip connection helps information and gradients flow.
- **Dropout (0.3):** reduces overfitting.
- **Linear head:** outputs one score per class.

## Results: baseline vs improved
| Model | Training accuracy | Test accuracy |
|---|---|---|
| Baseline | ~79.6% | 80.94% |
| With residual block | ~83.5% | 83% |

The residual block improved test accuracy by about 2 points.

## Visual comparison
Left: without residual block. Right: with residual block.

| | Without residual | With residual |
|---|---|---|
| Training loss | ![](./result_without_residual/loss.png) | ![](./result_with_residual/loss.png) |
| Training accuracy | ![](./result_without_residual/accuracy.png) | ![](./result_with_residual/accuracy.png) |
| Confusion matrix | ![](./result_without_residual/confusion_metrics.png) | ![](./result_with_residual/confusion_metrics.png) |
| Misclassified | ![](./result_without_residual/miss_classification.png) | ![](./result_with_residual/misclassification.png) |

## ONNX export
The trained model is exported to `model.onnx` (FP32) and run with ONNX Runtime.

## How to run
**Google Colab:** upload the notebook, select a GPU runtime, then Runtime → Run all.

## Limitations
- There is no separate validation split, and the test set was used to compare the two models.
- Each model was trained once, so results may vary slightly between runs.
