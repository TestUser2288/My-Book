#!/usr/bin/env bash
# Sets up the build environment of Volume V (Debian/Ubuntu). Everything is simulated: no data or model to download.
#   bash setup-env.sh   -> creates .venv, installs the Python packages, then the system packages (sudo), then regenerates data/
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
sudo apt-get update
sudo apt-get install -y r-base-core r-recommended pandoc sqlite3 texlive-xetex texlive-latex-extra texlive-fonts-recommended fonts-dejavu lmodern
.venv/bin/python build/risk_data5.py        # regenerates data/*.csv (about 10 s); credit_default.csv (UCI, CC0) is versioned
echo "OK. Next: make check / make pdf   (a single chapter: make fill-ch CH=03)"
