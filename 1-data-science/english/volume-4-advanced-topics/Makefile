# Builds a volume: BOOK (sections/) and WORKBOOK of exercises and applications (workbook/). Usage: make help
# Requires: bash setup-env.sh  (creates .venv and installs R, pandoc, xelatex...)
VENV   ?= .venv
PY     := $(VENV)/bin/python
# bash blocks call python/pytest/jupyter: the venv must come first in PATH.
RUN    := PATH=$(abspath $(VENV))/bin:$$PATH $(PY) build/fill.py
S      := sections
C      := workbook

# Variables needed by some chapters (see the comment at the top of the tools chapter)
export DATA := $(abspath data)
export NO_COLOR := 1
export OMP_NUM_THREADS := 1
# Volume IV: runs OFFLINE (models and weights already downloaded by build/download_models.py) and reproducibly
export HF_HOME := $(abspath models)/hf
export TORCH_HOME := $(abspath models)/torch
export HF_HUB_OFFLINE := 1
export TRANSFORMERS_OFFLINE := 1
export TOKENIZERS_PARALLELISM := false
export PYTHONHASHSEED := 0
export TMPDIR := $(HOME)/pip-tmp

# One group = one chapter: its files run TOGETHER, in order (shared Python namespace).
# The workbook runs separately from the book: each workbook chapter must stand alone (it reloads its data).
N := 00 01 02 03 04 05 06 07 08 09 10
$(foreach n,$(N),$(eval CH$(n)  := $$(sort $$(wildcard $(S)/$(n)-*.md))))
$(foreach n,$(N),$(eval WB$(n) := $$(sort $$(wildcard $(C)/$(n)-*.md))))
GROUPS := $(foreach n,$(N),CH$(n)) $(foreach n,$(N),WB$(n))

.PHONY: help fill check book workbook pdf pdf-book pdf-workbook all fill-ch check-ch
help:
	@echo "make check      : rerun everything (book AND workbook) WITHOUT writing and report differences"
	@echo "make fill       : rerun everything and rewrite the outputs in sections/ and workbook/"
	@echo "make book       : assemble book/*.md ('hide' code removed)"
	@echo "make pdf        : assemble and build both PDFs (book + workbook)"
	@echo "make pdf-book   / make pdf-workbook : a single PDF"

# a single chapter, book THEN workbook:  make fill-ch CH=03   /   make check-ch CH=03
fill-ch:
	$(if $(CH$(CH)),$(RUN) $(CH$(CH)) &&) $(if $(WB$(CH)),$(RUN) $(WB$(CH)) &&) true
check-ch:
	$(if $(CH$(CH)),$(RUN) --check $(CH$(CH)) &&) $(if $(WB$(CH)),$(RUN) --check $(WB$(CH)) &&) true
check:
	$(foreach g,$(GROUPS),$(if $($(g)),$(RUN) --check $($(g)) &&)) true
fill:
	$(foreach g,$(GROUPS),$(if $($(g)),$(RUN) $($(g)) &&)) true
book:
	$(PY) build/assemble.py all
pdf-book: book
	$(PY) build/make_pdf.py book
pdf-workbook: book
	@if [ -d $(C) ]; then $(PY) build/make_pdf.py workbook; fi
pdf: pdf-book pdf-workbook
all: fill pdf
