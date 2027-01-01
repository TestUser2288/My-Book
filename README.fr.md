*[English version (main)](README.md)*

# Projet : série de livres Data Science / Data Analyst (version française)

Une série de livres pour apprendre le métier pas à pas, avec une boutique fictive pour fil rouge. Les exemples sont vérifiés par machine : le code qui produit chaque nombre du livre est exécuté à chaque contrôle (`make check`), même quand il n'est pas affiché.

## État d'avancement

Chaque volume est publié en **deux ouvrages** : le **livre** (explications, démonstrations, exemples) et son **cahier d'exercices et d'applications** (exercices corrigés, applications guidées, projet de fin de volume, auto-évaluation), auquel le livre renvoie.

| Série | Volume | Livre | Cahier |
|---|---|---|---|
| 1 · Data Science | **I. Fondations** (maths, probabilités, statistique, programmation, SQL, outils) | **écrit** · 263 p. | **écrit** · 150 p. |
| 1 · Data Science | **II. Modélisation statistique** (régression, GLM, multivarié, séries temporelles, survie, bayésien ; ➕ causal, plans d'expériences, spatial) | **écrit** · 374 p. | **écrit** · 278 p. |
| 1 · Data Science | **III. Apprentissage automatique** (démarche et validation, modèles supervisés, non supervisé, variables et déséquilibre, évaluation et interprétabilité ; ➕ anomalies, recommandation, semi-supervisé, renforcement) | **écrit** · 282 p. | **écrit** · 186 p. |
| 1 · Data Science | **IV. Sujets avancés et modernes** (deep learning, NLP et modèles de langage, big data, MLOps, ingénierie des données ; ➕ cloud, applications de démonstration) | **écrit** · 219 p. | **écrit** · 145 p. |
| 1 · Data Science | **V. Risque et assurance** (scoring et PD/LGD/EAD, actuariat, VaR et stress tests, Bâle, Solvabilité, Takaful ; ➕ vie, réassurance, actif-passif) | **écrit** · 221 p. | **écrit** · 134 p. |
| 2 · Data Analyst | **I. Fondations** (statistique, Excel, SQL, Python et R, collecte de données) | **écrit** · 213 p. | **écrit** · 108 p. |
| 2 · Data Analyst | **II. Préparation des données** (nettoyage, transformation et fusion, qualité et réconciliation, documentation ; ➕ confidentialité) | **écrit** · 194 p. | **écrit** · 114 p. |
| 2 · Data Analyst | **III. Analyse** (exploration, tests et A/B, régression, segmentation et cohortes, séries temporelles, KPI ; ➕ écarts, Pareto, finance, marketing web, opérations, RH, scénarios) | **écrit** · 297 p. | **écrit** · 162 p. |
| 2 · Data Analyst | **IV. Visualisation et communication** (principes, tableaux de bord, Python, storytelling, présenter à des non-techniciens) | **écrit** · 168 p. | **écrit** · 103 p. |
| 2 · Data Analyst | **V. Analytique avancée et automatisation** (entrepôts de données, ETL et automatisation, analytique prédictive, risque et assurance ; ➕ LLM pour l'analyse) | **écrit** · 188 p. | **écrit** · 96 p. |

**Lire** (PDF) : volume I [livre](1-data-science/french/volume-1-fondations/livre/volume-1-fondations.pdf) · [cahier](1-data-science/french/volume-1-fondations/livre/cahier-volume-1.pdf) ; volume II [livre](1-data-science/french/volume-2-modelisation-statistique/livre/volume-2-modelisation-statistique.pdf) · [cahier](1-data-science/french/volume-2-modelisation-statistique/livre/cahier-volume-2.pdf) ; volume III [livre](1-data-science/french/volume-3-apprentissage-automatique/livre/volume-3-apprentissage-automatique.pdf) · [cahier](1-data-science/french/volume-3-apprentissage-automatique/livre/cahier-volume-3.pdf) ; volume IV [livre](1-data-science/french/volume-4-sujets-avances/livre/volume-4-sujets-avances.pdf) · [cahier](1-data-science/french/volume-4-sujets-avances/livre/cahier-volume-4.pdf) ; volume V [livre](1-data-science/french/volume-5-risque-assurance/livre/volume-5-risque-assurance.pdf) · [cahier](1-data-science/french/volume-5-risque-assurance/livre/cahier-volume-5.pdf). Série 2 : volume I [livre](2-data-analysis/french/volume-1-fondations/livre/volume-1-fondations.pdf) · [cahier](2-data-analysis/french/volume-1-fondations/livre/cahier-volume-1.pdf) ; volume II [livre](2-data-analysis/french/volume-2-preparation-donnees/livre/volume-2-preparation-donnees.pdf) · [cahier](2-data-analysis/french/volume-2-preparation-donnees/livre/cahier-volume-2.pdf) ; volume III [livre](2-data-analysis/french/volume-3-analyse/livre/volume-3-analyse.pdf) · [cahier](2-data-analysis/french/volume-3-analyse/livre/cahier-volume-3.pdf) ; volume IV [livre](2-data-analysis/french/volume-4-visualisation-communication/livre/volume-4-visualisation-communication.pdf) · [cahier](2-data-analysis/french/volume-4-visualisation-communication/livre/cahier-volume-4.pdf) ; volume V [livre](2-data-analysis/french/volume-5-analytique-avancee/livre/volume-5-analytique-avancee.pdf) · [cahier](2-data-analysis/french/volume-5-analytique-avancee/livre/cahier-volume-5.pdf). Les versions Markdown (un fichier par chapitre, et le volume complet) sont dans le dossier `livre/` de chaque volume.

Le fil rouge est **une boutique fictive** (aucun nom, lieu ou produit réel) ; tous les jeux de données sont **simulés** avec des graines fixes, et chaque nombre du livre est reproductible (`make check`). Les règles d'écriture (code minimal, anonymisation, structure) sont dans [`CONVENTIONS.md`](CONVENTIONS.md).

## Organisation

```
projet-livres/
├── HANDOFF.md                 guide pour le prochain agent / auteur : état, pipeline, pièges
├── CONVENTIONS.md             règles éditoriales à suivre pour tout volume (livre + cahier, code, anonymisation)
├── README.md                  présentation en anglais (version principale)
├── README.fr.md               ce fichier
├── commun/                    plans communs aux deux séries (roadmap finale + options étendues)
├── 1-data-science/
│   ├── plan/                  tables des matières de la série 1 (EN + FR)
│   └── french/                version française (la version anglaise, english/, devient la version principale)
│       ├── volume-1-fondations/   sections/ (livre), cahier/, livre/ (généré), figures/, donnees/, build/, Makefile
│       ├── volume-2-modelisation-statistique/   idem (+ build/donnees2.py : l'univers simulé de la boutique, 2016-2025)
│       ├── volume-3-apprentissage-automatique/   idem (+ build/donnees3.py ; jeu réel de crédit)
│       ├── volume-4-sujets-avances/   idem (+ build/donnees4.py ; modèles Hugging Face hors dépôt, voir son README)
│       └── volume-5-risque-assurance/   idem (+ build/donnees5.py : crédit, assurance, marchés, vie ; tout simulé)
└── 2-data-analysis/
    ├── plan/                  tables des matières de la série 2 (EN + FR)
    ├── english/               version anglaise (version principale) ; volumes I et II pour l'instant
    └── french/                version française
        ├── volume-1-fondations/   sections/ (livre), cahier/, livre/ (généré), figures/, donnees/, build/ (+ donnees_a1.py, outils_xl.py)
        ├── volume-2-preparation-donnees/   idem (+ build/donnees_a2.py : sources désordonnées et leur vérité ; outils_capture.py)
        ├── volume-3-analyse/   idem (+ build/donnees_a3.py ; chapitres 7 à 13 complémentaires ; clôture en préfixe 99)
        ├── volume-4-visualisation-communication/   idem (+ build/donnees_a4.py ; vraies captures d'outils libres via outils_capture.py)
        └── volume-5-analytique-avancee/   idem (+ build/donnees_a5.py : assureur et banque fictifs ; outils_ch02.py, serveurs locaux de test)
```

## Reconstruire un volume

```bash
cd 1-data-science/french/volume-1-fondations     # ou volume-2-… / … / volume-5-risque-assurance ; série 2 : cd 2-data-analysis/french/volume-1-fondations
bash setup-env.sh     # une fois : environnement Python + R, pandoc, xelatex
make check            # réexécute tout le code sans rien écrire (0 erreur attendu)
make pdf              # assemble les chapitres et construit le PDF
```
Les détails (chaîne de fabrication, conventions d'écriture, pièges) sont dans [`HANDOFF.md`](HANDOFF.md).
