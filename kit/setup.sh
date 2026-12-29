#!/bin/bash
# Run once per fresh cloud session. Everything comes from pip and GitHub, no paid keys.
set -e
D=$(cd "$(dirname "$0")" && pwd); export MODELS=${MODELS:-$D/models}; mkdir -p "$MODELS"; cd "$MODELS"
pip install --break-system-packages -q sherpa-onnx onnxruntime opencv-python-headless pillow numpy
[ -d sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 ] || curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar xj
[ -f rvm.onnx ] || curl -sSLo rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
[ -f face.xml ] || curl -sSLo face.xml https://raw.githubusercontent.com/opencv/opencv/4.x/data/haarcascades/haarcascade_frontalface_default.xml
echo "ready. export MODELS=$MODELS"
