#!/usr/bin/env bash
# Sets up the volume's build environment (Debian/Ubuntu).
#   bash setup-env.sh            -> creates .venv and installs the system packages (sudo)
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
sudo apt-get update
sudo apt-get install -y r-base-core r-recommended r-cran-ggplot2 r-cran-dplyr r-cran-tidyr \
  r-cran-readr r-cran-purrr r-cran-mass r-cran-lme4 r-cran-mgcv r-cran-forecast r-cran-survival r-cran-cmprsk pandoc sqlite3 texlive-xetex \
  texlive-latex-extra texlive-fonts-recommended fonts-dejavu lmodern
echo "OK. Next: make fill / make book / make pdf"
