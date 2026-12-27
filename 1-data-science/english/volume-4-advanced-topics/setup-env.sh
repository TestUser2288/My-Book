#!/usr/bin/env bash
# Sets up the build environment of Volume IV (Debian/Ubuntu).
#   bash setup-env.sh   -> creates .venv, installs the Python packages (CPU version of PyTorch) and system packages (sudo), then downloads models and data.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
# PyTorch CPU: the default PyPI wheel pulls in several GB of GPU libraries. The numpy/pandas/scipy/scikit-learn versions are pinned.
.venv/bin/pip install -q -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
sudo apt-get update
sudo apt-get install -y r-base-core r-recommended r-cran-ggplot2 r-cran-dplyr r-cran-shiny pandoc sqlite3 \
  texlive-xetex texlive-latex-extra texlive-fonts-recommended fonts-dejavu lmodern \
  default-jre-headless tesseract-ocr tesseract-ocr-eng
.venv/bin/python build/download_models.py     # about 820 MB, once; after that everything runs offline
.venv/bin/python build/download_mnist.py      # optional: data/mnist_subset.npz is already versioned
echo "OK. Next: make check / make pdf   (a single chapter: make fill-ch CH=03)"
