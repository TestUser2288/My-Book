*[Version française](README.fr.md)*

# Data Science and Data Analyst: a book series

A series of books for learning the trade step by step, with one fictional shop as the running example. The examples are checked by machine: the code behind the numbers in the books is rerun at every check (`make check`), even when it is not shown.

**English is the main version.** The books were first written in French and are being translated volume by volume. The French version stays available.

Each volume comes as **two books**: the **book** (explanations, proofs, examples) and its **workbook** (solved exercises, guided applications, a project and a self-assessment).

## Series 1: Data Science

| Volume | English | French |
|---|---|---|
| **I. Foundations** | [book](1-data-science/english/volume-1-foundations/book/volume-1-foundations.pdf) (256 p.) · [workbook](1-data-science/english/volume-1-foundations/book/workbook-volume-1.pdf) (150 p.) | [livre](1-data-science/french/volume-1-fondations/livre/volume-1-fondations.pdf) (263 p.) · [cahier](1-data-science/french/volume-1-fondations/livre/cahier-volume-1.pdf) (150 p.) |
| **II. Statistical modeling** | [book](1-data-science/english/volume-2-statistical-modeling/book/volume-2-statistical-modeling.pdf) (365 p.) · [workbook](1-data-science/english/volume-2-statistical-modeling/book/workbook-volume-2.pdf) (276 p.) | [livre](1-data-science/french/volume-2-modelisation-statistique/livre/volume-2-modelisation-statistique.pdf) (372 p.) · [cahier](1-data-science/french/volume-2-modelisation-statistique/livre/cahier-volume-2.pdf) (275 p.) |
| **III. Machine learning** | [book](1-data-science/english/volume-3-machine-learning/book/volume-3-machine-learning.pdf) (275 p.) · [workbook](1-data-science/english/volume-3-machine-learning/book/workbook-volume-3.pdf) (184 p.) | [livre](1-data-science/french/volume-3-apprentissage-automatique/livre/volume-3-apprentissage-automatique.pdf) (284 p.) · [cahier](1-data-science/french/volume-3-apprentissage-automatique/livre/cahier-volume-3.pdf) (186 p.) |
| **IV. Advanced and modern topics** | [book](1-data-science/english/volume-4-advanced-topics/book/volume-4-advanced-topics.pdf) (216 p.) · [workbook](1-data-science/english/volume-4-advanced-topics/book/workbook-volume-4.pdf) (145 p.) | [livre](1-data-science/french/volume-4-sujets-avances/livre/volume-4-sujets-avances.pdf) (219 p.) · [cahier](1-data-science/french/volume-4-sujets-avances/livre/cahier-volume-4.pdf) (145 p.) |
| **V. Risk and insurance** | [book](1-data-science/english/volume-5-risk-insurance/book/volume-5-risk-insurance.pdf) (216 p.) · [workbook](1-data-science/english/volume-5-risk-insurance/book/workbook-volume-5.pdf) (137 p.) | [livre](1-data-science/french/volume-5-risque-assurance/livre/volume-5-risque-assurance.pdf) (221 p.) · [cahier](1-data-science/french/volume-5-risque-assurance/livre/cahier-volume-5.pdf) (134 p.) |

## Series 2: Data Analyst

| Volume | English | French |
|---|---|---|
| **I. Foundations** | [book](2-data-analysis/english/volume-1-foundations/book/volume-1-foundations.pdf) (210 p.) · [workbook](2-data-analysis/english/volume-1-foundations/book/workbook-volume-1.pdf) (106 p.) | [livre](2-data-analysis/french/volume-1-fondations/livre/volume-1-fondations.pdf) (215 p.) · [cahier](2-data-analysis/french/volume-1-fondations/livre/cahier-volume-1.pdf) (108 p.) |
| **II. Data preparation** | [book](2-data-analysis/english/volume-2-data-preparation/book/volume-2-data-preparation.pdf) (188 p.) · [workbook](2-data-analysis/english/volume-2-data-preparation/book/workbook-volume-2.pdf) (113 p.) | [livre](2-data-analysis/french/volume-2-preparation-donnees/livre/volume-2-preparation-donnees.pdf) (193 p.) · [cahier](2-data-analysis/french/volume-2-preparation-donnees/livre/cahier-volume-2.pdf) (114 p.) |
| **III. Analysis** | [book](2-data-analysis/english/volume-3-analysis/book/volume-3-analysis.pdf) (299 p.) · [workbook](2-data-analysis/english/volume-3-analysis/book/workbook-volume-3.pdf) (165 p.) | [livre](2-data-analysis/french/volume-3-analyse/livre/volume-3-analyse.pdf) (305 p.) · [cahier](2-data-analysis/french/volume-3-analyse/livre/cahier-volume-3.pdf) (164 p.) |
| **IV. Visualization and communication** | in preparation | [livre](2-data-analysis/french/volume-4-visualisation-communication/livre/volume-4-visualisation-communication.pdf) (168 p.) · [cahier](2-data-analysis/french/volume-4-visualisation-communication/livre/cahier-volume-4.pdf) (103 p.) |
| **V. Advanced analytics and automation** | in preparation | [livre](2-data-analysis/french/volume-5-analytique-avancee/livre/volume-5-analytique-avancee.pdf) (188 p.) · [cahier](2-data-analysis/french/volume-5-analytique-avancee/livre/cahier-volume-5.pdf) (96 p.) |

The shop, its owner and its customers are fictional, and its datasets are **simulated** with fixed seeds. Money is in dollars everywhere except in the French volume V of series 2, which will switch when it is translated.

## Layout

```
├── README.md / README.fr.md   this page, in English and French
├── CONVENTIONS.md             editorial rules (in French)
├── HANDOFF.md                 guide for the next author: status, pipeline, pitfalls (in French)
├── 1-data-science/
│   ├── english/               main version; GLOSSARY.md sets the terms and names for every volume
│   │   └── volume-1-foundations/   sections/, workbook/, book/ (generated), figures/, data/, build/, Makefile
│   ├── french/                volumes 1 to 5
│   └── plan/                  tables of contents
└── 2-data-analysis/
    ├── english/               main version; GLOSSARY.md sets the terms and names; volumes 1 to 3 so far
    ├── french/                volumes 1 to 5
    └── plan/
```

## Rebuild a volume

```bash
cd 1-data-science/english/volume-1-foundations
bash setup-env.sh     # once: Python environment, R, pandoc, xelatex
make check            # reruns all the code without writing anything (0 errors expected)
make pdf              # assembles the chapters and builds both PDFs
```
