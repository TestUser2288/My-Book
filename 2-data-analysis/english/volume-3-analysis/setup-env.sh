#!/usr/bin/env bash
# Sets up the build environment of the volume (Debian/Ubuntu). Everything is simulated: no data to download.
#   bash setup-env.sh   -> creates .venv, installs the Python packages (and Chromium for the screenshots), the system packages (sudo) including LibreOffice Calc (it checks the Excel formulas), then regenerates data/
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
.venv/bin/playwright install chromium            # optional: screenshots of tools run locally
sudo apt-get update
sudo apt-get install -y r-base-core r-recommended r-cran-tidyverse r-cran-readxl r-cran-openxlsx \
  pandoc sqlite3 poppler-utils texlive-xetex texlive-latex-extra texlive-fonts-recommended fonts-dejavu lmodern
sudo apt-get install -y --no-install-recommends libreoffice-calc
.venv/bin/python build/analysis_data_a3.py       # regenerates data/ (about 10 s)
echo "OK. Next: make check / make pdf   (a single chapter: make fill-ch CH=03)"
