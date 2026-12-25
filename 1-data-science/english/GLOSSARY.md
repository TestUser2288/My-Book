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

## Writing rules
- American English, addressed to "you". Decimal point, comma for thousands.
- A dollar amount in prose is written `\$45`, because a bare `$` opens a formula.
- Natural, simple, warm English; short sentences. Translate the meaning, not the word order.
- Same chapters, section numbers, exercises, formulas, seeds and results as the French. Only names, words and number format change.
- Code is translated in full: variables, functions, comments, strings, column names. `<!--sortie-->` becomes `<!--output-->`; outputs come from `build/fill.py`, never typed by hand.
- A matplotlib string that holds two or more dollar signs writes each as `\\$`.
- Dates in tables and data stay ISO (2025-03-14); in prose, "March 14, 2025". Quotation marks are straight `"` in the source.
- If sorting by an English name changes the order of an output, the sentence around it follows the English output.
