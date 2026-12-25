# Glossary: French to English

Binding for every translated volume, so that terms and names never drift. English is the main version of the series.

## Setting
| French | English |
|---|---|
| la boutique | the shop |
| la gérante | the owner |
| Ville A, Ville B | City A, City B |
| € | $ (symbol only, amounts are not converted) |
| canal : Réseaux, Site, Boutique | channel: Social, Website, Shop |
| HT / TTC | price before tax / price with tax |
| poterie, écharpe, bijoux, textiles | pottery (a piece of pottery), scarf, jewelry, textiles |
| bol, tapis, lampe, plateau, coussin, bougie | bowl, rug, lamp, tray, cushion, candle |

## People
| French | English |
|---|---|
| Alix, Basile, Camille, Dominique, Eden | Alice, Ben, Carla, Diana, Eden |

## Book vocabulary
| French | English |
|---|---|
| livre / cahier | book / workbook |
| Pour s'entraîner. Cahier, chapitre N | Practice. Workbook, chapter N |
| À retenir | Key takeaways |
| Bilan du chapitre N | Chapter N summary |
| Piège | Pitfall |
| Démonstration | Proof |
| Exemple à la main | Worked by hand |
| Pour aller plus loin | Going further |
| corrigé | solution |

## Technical terms
| French | English |
|---|---|
| produit scalaire | dot product |
| valeur propre / vecteur propre | eigenvalue / eigenvector |
| ACP | PCA (principal component analysis) |
| écart-type | standard deviation |
| descente de gradient, pas d'apprentissage | gradient descent, learning rate |
| ordonnée à l'origine | intercept |
| recettes / chiffre d'affaires / bénéfice | revenue / revenue / profit |
| prix de l'ombre | shadow price |
| dichotomie | bisection |
| conditionnement | condition number |
| loi exponentielle, loi normale | exponential distribution, normal distribution |
| fonction de répartition | cumulative distribution function |

## Code names
| French | English |
|---|---|
| commandes: canal, montant, livraison, satisfaction | orders: channel, amount, delivery_days, satisfaction |
| produits, clients, lignes_commande | products, customers, order_lines |
| folders: donnees, cahier, livre | data, workbook, book |

### Dataset and database (`build/shop_data.py`, `build/shop_db.py`, `data/orders.csv`, `data/shop.db`)
| French | English |
|---|---|
| `donnees.py` : `commandes()` / `base_sql.py` : `construire()` | `shop_data.py`: `orders()` / `shop_db.py`: `build_shop()` |
| `id_client, prenom, nom, ville, date_inscription, telephone, id_parrain` | `customer_id, first_name, last_name, city, signup_date, phone, referrer_id` |
| `id_produit, nom, id_categorie, prix_catalogue` | `product_id, name, category_id, list_price` |
| `id_commande, date_commande, delai_livraison, montant` | `order_id, order_date, delivery_days, amount` |
| `quantite, prix_unitaire` | `quantity, unit_price` |
| Poterie, Textile, Bijoux, Cosmétiques | Pottery, Textiles, Jewelry, Cosmetics |
| Ville A to Ville H | City A to City H |
| parrain, parrainage | referrer, referral |
| ca (chiffre d'affaires) | revenue |
| panier moyen | average order value |
| products, first and last names | exactly as in `build/shop_db.py` |
| prefix `ex_` (example tables), view `v_ventes` | `ex_` , `v_sales` |

### Functions, classes and files used in several places (chapters 4, 6, 7 and the workbook)
| French | English |
|---|---|
| `Article`, `Panier`, `Commande`, `CommandeSite` | `Item`, `Cart`, `Order`, `WebsiteOrder` |
| `total_ht`, `total_ttc`, `total_a_payer`, `sous_total` | `total_before_tax`, `total_with_tax`, `amount_due`, `subtotal` |
| `prix_ttc`, `ttc`, `prix_apres_remise`, `remise` | `price_with_tax`, `with_tax`, `discounted_price`, `discount` |
| `ajouter`, `frais_livraison`, `panier_moyen_par_canal` | `add`, `shipping_fee`, `average_order_by_channel` |
| `nettoyer`, `moyenne`, `resume`, `rapport`, `tableau_de_bord` | `clean`, `mean`, `summary`, `report`, `dashboard` |
| `recherche_lineaire`, `recherche_dichotomique`/`recherche_binaire`, `tri_fusion` | `linear_search`, `binary_search`, `merge_sort` |
| `factorielle`, `fib_naif`, `fib_memo`, `duree`, `temps` | `factorial`, `fib_naive`, `fib_memo`, `duration`, `timing` |
| `SEUIL` | `THRESHOLD` |
| `analyse.py`, `resume.py`, `faire_rapport.py`, `rapport.py`, `boutique.py`, `test_boutique.py` | `analysis.py`, `summary.py`, `make_report.py`, `report.py`, `shop.py`, `test_shop.py` |
| `remises.py`, `livraison_frais.py`, `outils.py`, `mon_programme.py` | `discounts.py`, `shipping_fees.py`, `tools.py`, `my_program.py` |
| `ventes.md`, `rapport-ventes.md`, `rapport.sh`, `compte.sh`, `pipeline-imprudent.sh` | `sales.md`, `sales-report.md`, `report.sh`, `count.sh`, `pipeline-careless.sh` |
| `etude-ventes/`, `rapports/`, `boutique/`, `EMPREINTES.sha256` | `sales-study/`, `reports/`, `shop/`, `CHECKSUMS.sha256` |
| `$DONNEES` | `$DATA` |

## More vocabulary
| French | English |
|---|---|
| délai de livraison | delivery time |
| loi (de probabilité) | distribution |
| espérance | expected value |
| loi des grands nombres / théorème central limite | law of large numbers / central limit theorem |
| erreur-type | standard error |
| puissance | power |
| sondage | survey |
| fonctions fenêtres / CTE | window functions / CTEs |
| dépendance fonctionnelle, clé candidate, fermeture | functional dependency, candidate key, closure |
| forme normale | normal form |
| boîte à moustaches | box plot |
| nuage de points | scatter plot |
| ligne de commande | command line |
| recherche reproductible | reproducible research |
| Mode d'emploi (cahier) | How to use this workbook |
| Avant-propos / Rappel express / Points clés | Foreword / Quick refresher / Key points |
| Auto-évaluation / Projet du volume | Self-assessment / Volume project |
| Faites le point | Check yourself |

## Chapter titles
1 Mathematics for Data Science. 2 Probability. 3 Statistics. 4 Programming. 5 Databases and SQL. 6 Working Tools.

## Volume II: datasets (`build/shop_data2.py`; the data files already exist in `data/`)
| French | English |
|---|---|
| `clients.csv`: id_client, age, ville, canal_acquisition, date_inscription, offre_bienvenue, nb_commandes_an, panier_moyen, depense_annuelle, rachat_12m, duree_mois, churn | `customers.csv`: customer_id, age, city, acquisition_channel, signup_date, welcome_offer, orders_per_year, average_order, annual_spend, repurchase_12m, tenure_months, churn |
| `enquete_satisfaction.csv` | `satisfaction_survey.csv` |
| `ventes_mensuelles.csv`: mois, ca, nb_commandes, promo, covid | `monthly_sales.csv`: month, revenue, orders, promo, covid |
| ville "Autre" | "Another city" (sorts before "City A", like the French) |
| `ch01-relais.csv`: relais (R01...), urbain, delai, note | `ch01-pickup-points.csv`: pickup_point (P01...), urban, delivery_days, rating |
| `ch02-sessions.csv`: duree_min, achat | duration_min, purchase |
| `ch05-risques-concurrents.csv`: duree, cause, offre, reseaux | `ch05-competing-risks.csv`: duration, cause, offer, social |
| `ch07-observationnel.csv`, `-verite.csv` | `ch07-observational.csv` (customer_id, age, channel, engagement, offer, spend), `ch07-observational-truth.csv` |
| `ch07-panel-villes.csv` | `ch07-city-panel.csv`: city, month, t, treated_group, campaign, orders |
| `ch07-iv.csv`: rappel, suit_compte, depense | reminder, follows_account, spend |
| `ch08-vitrines.csv`, `-blocs.csv`: agencement Classique, Par couleur, Par thème, Vedette | `ch08-displays.csv`, `ch08-displays-blocks.csv`: layout Classic, Color, Theme, Top product (same alphabetical order) |
| `ch08-emballage-canal.csv`: emballage Kraft, Tissu, Coffret; panier | `ch08-packaging-channel.csv`: packaging Kraft, Textile, Gift box; order_value |
| `ch08-factoriel-2p3.csv`, `-2p4.csv`: ordre, commandes, replicat | `ch08-factorial-2p3.csv`, `-2p4.csv`: run_order, orders, replicate |
| `ch08-ccd-cuisson.csv`: ordre, duree_h, reussite | `ch08-ccd-firing.csv`: run_order, duration_h, success (firing of the pottery) |
| `ch09-livraisons.csv`: delai_jours, pli / `ch09-zones.csv`: lig, col, ventes_hab, ventes_bruit | `ch09-deliveries.csv`: delivery_days, fold / `ch09-zones.csv`: row, col, sales_per_capita, sales_noise |

### Scripts
| French | English |
|---|---|
| `donnees2.py`, `donnees_ch01.py`, `donnees_ch02.py`, `donnees_ch08.py`, `donnees_ch09.py` | `shop_data2.py`, `data_ch01.py`, `data_ch02.py`, `data_ch08.py`, `data_ch09.py` |
| `outils_ch05.py`, `sim_ch07.py` | `tools_ch05.py`, `sim_ch07.py` |

### Terms
| French | English |
|---|---|
| panier (moyen), log_panier | (average) order value, `log_order` |
| rachat, offre de bienvenue, durée (de la relation) | repurchase, welcome offer, tenure |
| point relais | pickup point |
| score produit, score service | product score, service score |
| moindres carrés, résidu, levier, distance de Cook | least squares, residual, leverage, Cook's distance |
| erreur-type robuste, bande de prédiction | robust standard error, prediction band |
| validation croisée, régularisation, rétrécissement | cross-validation, regularization, shrinkage |
| effets mixtes, mise en commun partielle | mixed effects, partial pooling |
| lien, vraisemblance, déviance, surdispersion | link, likelihood, deviance, overdispersion |
| rapport de cotes, cote | odds ratio, odds |
| éboulis, rotation, charge, contribution | scree plot, rotation, loading, contribution |
| classification (non supervisée), classification hiérarchique | clustering, hierarchical clustering |
| analyse factorielle / AC / ACM / analyse discriminante | factor analysis / CA / MCA / discriminant analysis |
| bruit blanc, marche aléatoire, saisonnalité, lissage | white noise, random walk, seasonality, smoothing |
| prévision, origine glissante | forecast, rolling origin |
| espace d'états, vraisemblance | state space, likelihood |
| censure, ensemble à risque, risque instantané, risques concurrents | censoring, risk set, hazard, competing risks |
| rapport de risques, incidence cumulée | hazard ratio, cumulative incidence |
| loi a priori / a posteriori, vraisemblance marginale | prior / posterior, marginal likelihood |
| intervalle de crédibilité, chaînes, rodage | credible interval, chains, burn-in |
| niveau de retour, dépassement de seuil | return level, peaks over threshold |
| score de propension, appariement, chevauchement, facteur de confusion | propensity score, matching, overlap, confounder |
| différences de différences, variable instrumentale | difference-in-differences, instrumental variable |
| plan d'expériences, plan factoriel (fractionnaire), bloc, essai | design of experiments, (fractional) factorial design, block, run |
| surface de réponse, plan composite centré | response surface, central composite design |
| voisinage, contiguïté reine / tour | neighborhood, queen / rook contiguity |
| variogramme, pépite, palier, portée, krigeage | variogram, nugget, sill, range, kriging |
| processus ponctuel, semis de points | point process, point pattern |

### Chapter titles of Volume II
Introduction. 1 Linear Regression. 2 Generalized Linear Models. 3 Multivariate Analysis. 4 Time Series. 5 Survival Analysis. 6 Bayesian Statistics and Simulation. 7 Causal Inference. 8 Design of Experiments. 9 Spatial Statistics. Key Points.

## Writing rules
- American English, addressed to "you". Decimal point, comma for thousands.
- A dollar amount in prose is written `\$45`, because a bare `$` opens a formula.
- Natural, simple, warm English; short sentences. Translate the meaning, not the word order.
- Same chapters, section numbers, exercises, formulas, seeds and results as the French. Only names, words and number format change.
- Code is translated in full: variables, functions, comments, strings, column names. `<!--sortie-->` becomes `<!--output-->`; outputs come from `build/fill.py`, never typed by hand.
- A matplotlib string that holds two or more dollar signs writes each as `\\$`.
- Dates in tables and data stay ISO (2025-03-14); in prose, "March 14, 2025". Quotation marks are straight `"` in the source.
- If sorting by an English name changes the order of an output, the sentence around it follows the English output.
