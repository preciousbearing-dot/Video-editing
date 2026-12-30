#!/bin/bash
# Run once per fresh workspace. Free tools from pip, npm and GitHub only.
set -e
export VE_MODELS=${VE_MODELS:-$HOME/ve-models}; mkdir -p "$VE_MODELS"; cd "$VE_MODELS"
pip install --break-system-packages -q sherpa-onnx onnxruntime opencv-python-headless pillow numpy scipy playwright 2>&1 | grep -i "^error" || true
get(){ [ -s "$1" ] || curl -sSL --retry 3 -o "$1" "$2"; }
[ -d sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 ] || curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar xj
get rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
get face.xml https://raw.githubusercontent.com/opencv/opencv/4.x/data/haarcascades/haarcascade_frontalface_default.xml
get deep-filter https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl; chmod +x deep-filter
# face landmarks are only needed for the advanced repairs in examples/
[ "$1" = "--landmarks" ] && { get b.zip https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip; mkdir -p buf; python3 -c "import zipfile;zipfile.ZipFile('b.zip').extract('2d106det.onnx','buf')"; } || true
echo "ready: VE_MODELS=$VE_MODELS"
