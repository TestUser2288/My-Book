#!/usr/bin/env bash
# Sets up the build environment of the volume (Debian/Ubuntu). Everything is simulated: no data to download.
#   bash setup-env.sh   -> creates .venv, installs the Python packages, the system packages (sudo) including LibreOffice Calc (it checks the Excel formulas), then regenerates data/
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
sudo apt-get update
sudo apt-get install -y r-base-core r-recommended r-cran-tidyverse r-cran-readxl r-cran-openxlsx r-cran-shiny r-cran-scales r-cran-lubridate \
  pandoc sqlite3 poppler-utils texlive-xetex texlive-latex-extra texlive-fonts-recommended fonts-dejavu lmodern
sudo apt-get install -y --no-install-recommends libreoffice-calc
.venv/bin/python build/shop_data_a1.py        # regenerates data/ (about 5 s)
echo "OK. Next: make check / make pdf   (a single chapter: make fill-ch CH=03)"
