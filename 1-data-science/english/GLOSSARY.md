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
| SCR, SCT, SCE | RSS, TSS, ESS |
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

## Volume III: datasets (`build/shop_data3.py`, `build/download_credit.py`; the data files already exist in `data/`)
| French | English |
|---|---|
| `clients_ml.csv`: id_client, age, ville, canal_acquisition, appareil | `customers_ml.csv`: customer_id, age, city, acquisition_channel, device |
| anciennete_mois, nb_commandes_12m, panier_moyen, montant_12m, recence_jours | tenure_months, orders_12m, average_order, spend_12m, recency_days |
| nb_retours_12m, satisfaction_moy, nb_tickets_support_12m, programme_fidelite | returns_12m, average_satisfaction, support_tickets_12m, loyalty_program |
| nb_promos_recues_12m, part_achats_promo, taux_ouverture_email | promos_received_12m, promo_share, email_open_rate |
| delai_livraison_moy, categorie_preferee, revenu_zone | average_delivery_days, preferred_category, area_income |
| churn_90j, depense_6m, segment_vrai, commandes_apres_cible | churn_90d, spend_6m, true_segment, orders_after_target |
| appareil: mobile, ordinateur, tablette | device: mobile, pc, tablet (this spelling keeps the French alphabetical order; "computer" in prose) |
| segments: occasionnels, fidèles, chasseurs de promotions, grands paniers | occasional customers, loyal customers, bargain hunters, big spenders |
| `transactions.csv`: id_commande, montant, heure, jour_semaine, canal, appareil_connu | same file name: order_id, amount, hour, weekday, channel, known_device |
| distance_facturation_livraison_km, nb_commandes_24h, age_compte_jours, ip_pays_different | billing_shipping_distance_km, orders_24h, account_age_days, foreign_ip |
| mode_paiement: carte, portefeuille, virement | payment_method: card, e-wallet, transfer (same alphabetical order) |
| delai_depuis_derniere_cmd_h, nb_articles, fraude, type_fraude (compte neuf, prise de contrôle) | hours_since_last_order, items, fraud, fraud_type (new account, account takeover) |
| `interactions.csv`: id_client, id_produit, nb_achats, note | same file name: customer_id, product_id, purchases, rating |
| `produits_ml.csv`: id_produit, categorie, prix, nouveaute | `products_ml.csv`: product_id, category, price, is_new |
| `credit_defaut.csv` (columns already in English) | `credit_default.csv` (amounts are in NT dollars) |

### Scripts
| French | English |
|---|---|
| `donnees3.py`: clients_ml, transactions, interactions, generer | `shop_data3.py`: customers_ml, transactions, interactions, generate |
| `telecharger_credit.py` | `download_credit.py` |
| `outils_ch07.py`: charger, decouper, evaluer, resume, ic_bootstrap | `tools_ch07.py`: load, split, evaluate, summary, bootstrap_ci |
| cosinus_colonnes, scores_popularite, scores_aleatoire, scores_voisins_articles, scores_voisins_clients | cosine_columns, popularity_scores, random_scores, item_neighbor_scores, user_neighbor_scores |
| scores_contenu, als_implicite, scores_als, scores_svd, vecteur_client | content_scores, implicit_als, als_scores, svd_scores, customer_vector |
| monde_en_derive(n_bouge), boucle_retroaction(epsilon, taux, n_tours, vitrine) | drifting_world(n_moving), feedback_loop(epsilon, rate, n_rounds, display) |
| evaluer columns: precision, rappel, ap, ndcg, succes, recommandes | precision, recall, ap, ndcg, hit, recommended |
| boucle_retroaction columns: tour, part_top5, produits_achetes, correlation_vrai, bons_en_vitrine | round, top5_share, products_bought, true_correlation, best_displayed |
| `outils_ch08.py`: charger_digits, charger_churn, tirer_etiquettes(stratifie, min_positifs), proba_complete | `tools_ch08.py`: load_digits_split, load_churn, draw_labels(stratified, min_positives), full_proba |
| score_incertitude, score_marge, score_entropie, score_comite, densite, init_medoides | uncertainty_score, margin_score, entropy_score, committee_score, density, init_medoids |
| boucle_active(strategie, lot, budget, graine, metrique, nb_comite, renvoyer_etiq) | active_loop(strategy, batch, budget, seed, metric, n_committee, return_labeled) |
| strategies: aleatoire, incertitude, marge, entropie, densite, comite | random, uncertainty, margin, entropy, density, committee |
| courbe_semi(graines, seuil): supervise, auto, propagation | semi_curve(seeds, threshold): supervised, self_training, spreading |

### Terms
| French | English |
|---|---|
| apprentissage automatique, la démarche | machine learning, the (machine learning) workflow |
| (non) supervisé, étiquette, cible | (un)supervised, label, target |
| variable (d'entrée), ingénierie des variables | feature, feature engineering |
| jeu d'entraînement / de validation / de test | training / validation / test set |
| départ, partant, clients qui partent (churn) | churn, churner, customers who leave |
| fuite d'information | data leakage |
| validation croisée à k plis, pli, hors pli (oof) | k-fold cross-validation, fold, out-of-fold (oof) |
| surapprentissage, sous-apprentissage | overfitting, underfitting |
| compromis biais-variance, courbe d'apprentissage | bias-variance tradeoff, learning curve |
| modèle de référence | baseline (model) |
| hyperparamètre, arrêt précoce, recherche par grille / aléatoire | hyperparameter, early stopping, grid / random search |
| arbre de décision, élagage, impureté, feuille, nœud | decision tree, pruning, impurity, leaf, node |
| forêt aléatoire, hors sac | random forest, out-of-bag |
| k plus proches voisins, Bayes naïf | k-nearest neighbors, naive Bayes |
| regroupement, groupe, indice de silhouette, coude | clustering, cluster, silhouette score, elbow |
| réduction de dimension, malédiction de la dimension | dimensionality reduction, curse of dimensionality |
| mélange gaussien | Gaussian mixture |
| encodage one-hot / ordinal / par la cible, mise à l'échelle, standardisation | one-hot / ordinal / target encoding, scaling, standardization |
| données manquantes, imputation, indicatrice | missing data, imputation, dummy (indicator) variable |
| classes déséquilibrées, pondération, sur-/sous-échantillonnage | imbalanced classes, weighting, over-/undersampling |
| filtre, enveloppe, méthode intégrée | filter, wrapper, embedded method |
| matrice de confusion, exactitude, précision, rappel, spécificité | confusion matrix, accuracy, precision, recall, specificity |
| score de Brier, diagramme de fiabilité, calibration isotonique | Brier score, reliability diagram, isotonic calibration |
| importance par permutation, dépendance partielle (PDP), ICE | permutation importance, partial dependence (PDP), ICE |
| équité, parité démographique, égalité des chances, impact disproportionné | fairness, demographic parity, equal opportunity, disparate impact |
| prédiction conforme, couverture | conformal prediction, coverage |
| anomalie, forêt d'isolement, facteur local d'anomalie, autoencodeur, goulot | anomaly, isolation forest, local outlier factor, autoencoder, bottleneck |
| alerte, fausse alerte, budget d'alertes | alert, false alarm, alert budget |
| système de recommandation, filtrage collaboratif, factorisation matricielle | recommender system, collaborative filtering, matrix factorization |
| démarrage à froid, longue traîne, boucle de rétroaction, retours implicites | cold start, long tail, feedback loop, implicit feedback |
| semi-supervisé, auto-apprentissage, propagation d'étiquettes | semi-supervised, self-training, label propagation / label spreading |
| apprentissage actif, stratégie d'acquisition, étiqueter | active learning, acquisition strategy, to label |
| apprentissage par renforcement, politique, récompense, état, fonction de valeur | reinforcement learning, policy, reward, state, value function |
| facteur d'actualisation, équation de Bellman, programmation dynamique | discount factor, Bellman equation, dynamic programming |
| bandit manchot, regret, bannière | multi-armed bandit, regret, banner |
| problème de stock, frais fixes, rupture | inventory problem, fixed fee, stockout |
| couloir d'entrepôt | warehouse corridor |

### Chapter titles of Volume III
Introduction: Statistics or Machine Learning?. 1 The Machine Learning Workflow. 2 Supervised Learning. 3 Unsupervised Learning and Dimensionality Reduction. 4 Feature Engineering and Imbalanced Data. 5 Evaluation, Calibration, and Interpretability. 6 Anomaly and Fraud Detection. 7 Recommender Systems. 8 Semi-Supervised and Active Learning. 9 Foundations of Reinforcement Learning. Key Points.

## Volume IV: datasets (`build/shop_data4.py`; the data files already exist in `data/`)
| French | English |
|---|---|
| `avis_clients.csv`: id_avis, categorie, canal, note, sujet, texte | `reviews.csv`: review_id, category, channel, rating, topic, text. The English reviews are written in **English**, with ~6% in French (the French corpus is in French with ~6% in English) |
| sujet: livraison, qualite, prix, service, emballage | topic: delivery, quality, price, service, packaging |
| `ventes_quotidiennes.csv`: date, ventes, promo, jour_semaine, mois | `daily_sales.csv`: date, sales, promo, weekday, month |
| `clients_ml.csv` | `customers_ml.csv` (Volume III names) |
| `mnist_sous_ensemble.npz` | `mnist_subset.npz` |
| `sources/commandes_export.csv`: id_commande, date, id_client, id_produit, quantite, prix_unitaire | `sources/orders_export.csv`: order_id, date, customer_id, product_id, quantity, unit_price |
| `sources/clients_crm.csv`: id_crm, prenom, nom, ville, email, date_inscription | `sources/customers_crm.csv`: crm_id, first_name, last_name, city, email, signup_date |
| `sources/produits_catalogue.csv`: id_produit, categorie, libelle, prix_catalogue | `sources/product_catalog.csv`: product_id, category, label, list_price |
| `sources/produits_fournisseur.csv`: ref_fournisseur, designation, prix_achat | `sources/product_supplier.csv`: supplier_ref, description, cost_price |
| `sources/verite_produits.csv`, `verite_clients.csv` (id_crm, id_vrai) | `sources/truth_products.csv`, `truth_customers.csv` (crm_id, true_id) |
| labels "Plat en céramique", "PLAT coton", "Plat cér.", "Plat  coton (lot)" | "Dish in ceramic", "DISH cotton", "Dish cer.", "Dish  cotton (lot)" |
| `gros_volume(n, fichiers, dossier)`: id_transaction, date, id_client, id_produit, magasin, canal, montant | `large_volume(n, files, folder)`: transaction_id, date, customer_id, product_id, store, channel, amount |
| folders `donnees/volumineux`, `modeles/` | `data/large`, `models/` |

### Scripts
| French | English |
|---|---|
| `donnees4.py`: PHRASES, NIE, ANGLAIS, SUJETS, avis, ventes_quotidiennes, sources, generer | `shop_data4.py`: SENTENCES, NEGATED, FRENCH, TOPICS, reviews, daily_sales, sources, generate |
| `telecharger_mnist.py`, `telecharger_modeles.py` | `download_mnist.py`, `download_models.py` |
| `outils_ch01.py`: graine, charger_mnist(n_train, plat), nb_parametres, exactitude, entrainer(epoques, lot, optimiseur, graine_lot, patience) | `tools_ch01.py`: set_seed, load_mnist(n_train, flat), n_parameters, accuracy, train_model(epochs, batch, optimizer, batch_seed, patience) |
| history keys: perte, acc_train, acc_val, meilleure_epoque | loss, acc_train, acc_val, best_epoch |
| `outils_ch02.py`: charger_avis, etiqueter_tranches (niee, anglais, mixte, court, inedite), polarite | `tools_ch02.py`: load_reviews, label_slices (negated, french, mixed, short, unseen), polarity |
| tokeniser, tokeniser_fin, Vocabulaire.encoder, entrainer_word2vec, voisins, cosinus | tokenize, tokenize_fine, Vocabulary.encode, train_word2vec, neighbors, cosine |
| encodage_sinusoidal, Attention.poids, Bloc, MiniTransformer(tache="classe"/"langage", tetes, couches, longueur) | sinusoidal_encoding, Attention.weights, Block, MiniTransformer(task="classify"/"language", heads, layers, length) |
| entrainer_classifieur, predire_classe, entrainer_langage, generer(amorce), decoder_probas, entropie, fusions_bpe, precision_au_rang | train_classifier, predict_class, train_language, generate(prompt), decoding_probs, entropy, bpe_merges, precision_at_k |
| SONDES, SONDES_POS, SONDES_NEG, Y_SONDES, REQUETES, PHRASES_RESERVEES | PROBES, PROBES_POS, PROBES_NEG, Y_PROBES, QUERIES, HELD_OUT_SENTENCES |
| `fig_ch03.py`: mapreduce, ligne_colonne, spark_architecture, fenetres, amdahl, asymetrie | same file: mapreduce, row_column, spark_architecture, windows, amdahl, skew |
| figures `ch03-ligne-colonne`, `ch03-fenetres`, `ch03-asymetrie` | `ch03-row-column`, `ch03-windows`, `ch03-skew` |
| `outils_ch04.py`: donnees, modele_v1, modele_v2, hash_fichier, psi, semaine("covariable"/"concept"), creer_app, ligne_json | `tools_ch04.py`: load_data, model_v1, model_v2, hash_file, psi, week("covariate"/"concept"), create_app, row_json |
| API: probabilite, probabilites | probability, probabilities |
| MiniOrchestrateur(reprises): tache(depend_de), lancer, journal; ignorée, échec | MiniOrchestrator(retries): task(depends_on), run, log; skipped, failed |
| `outils_ch05.py`: lire, parser_date, typer_commandes, motif_rejet, etl_commandes | `tools_ch05.py`: read_source, parse_date, type_orders, reject_reason, etl_orders |
| reasons: quantité manquante, quantité négative ou nulle, prix invalide, produit inconnu, client inconnu, date illisible | missing quantity, zero or negative quantity, invalid price, unknown product, unknown customer, unreadable date |
| stats: lignes_brutes, apres_doublons_exacts, apres_cle_unique, rejets, propres | raw_rows, after_exact_duplicates, after_unique_key, rejects, clean |
| sans_accents, normaliser(expand, trier), ABREVIATIONS, MOTS_VIDES | strip_accents, normalize(expand, sort), ABBREVIATIONS, STOP_WORDS |
| serveur_local, `/catalogue`, `/catalogue-v2`, `/api/avis?page=&taille=`, `/prive/` ; classes produit, nom, prix ; suivante, resultats | local_server, `/catalog`, `/catalog-v2`, `/api/reviews?page=&size=`, `/private/`; classes product, name, price; next, results |
| Journal.enregistrer, crm_avec_fautes, paires_candidates | LineageLog.record, crm_with_typos, candidate_pairs |
| `modele_churn.py`, `service_scoring.py`, `comptes.py` | `churn_model.py`, `scoring_service.py`, `counters.py` |

### Terms
| French | English |
|---|---|
| réseau de neurones, neurone, couche, poids, biais | neural network, neuron, layer, weight, bias |
| passe avant / arrière, rétropropagation, évanouissement du gradient | forward / backward pass, backpropagation, vanishing gradient |
| époque, (mini-)lot, perte, pas d'apprentissage, abandon (dropout) | epoch, (mini-)batch, loss, learning rate, dropout |
| réseau convolutif, filtre / noyau, carte de caractéristiques, rembourrage, pas (stride) | convolutional network, filter / kernel, feature map, padding, stride |
| réseau récurrent, porte, état de cellule | recurrent network, gate, cell state |
| apprentissage par transfert, vision par ordinateur | transfer learning, computer vision |
| plongement, jeton, sac de mots, mots vides, racinisation, lemmatisation | embedding, token, bag of words, stop words, stemming, lemmatization |
| tête d'attention, masque causal, encodage positionnel | attention head, causal mask, positional encoding |
| grand modèle de langage, amorce / invite, décodage, hallucination, agent | large language model (LLM), prompt, decoding, hallucination, agent |
| phrases sondes / hors gabarit | probe sentences / outside the templates |
| calcul distribué, mélange, asymétrie, salage, jointure par diffusion, nœud | distributed computing, shuffle, skew, salting, broadcast join, node |
| flux, filigrane, fenêtre fixe / glissante / de session, décalage (Kafka), rejeu | stream, watermark, tumbling / sliding / session window, offset, replay |
| mise en production, service, supervision, dérive (des données / du concept) | putting into production, serving, monitoring, (data / concept) drift |
| résiliation (modèle de) | churn (model) |
| registre de modèles, suivi d'expériences, conteneur, déploiement canari / bleu-vert, retour arrière | model registry, experiment tracking, container, canary / blue-green deployment, rollback |
| orchestration, tâche, reprise, idempotent | orchestration, task, retry, idempotent |
| ingénierie des données, entrepôt, couches bronze / argent / or, rejets | data engineering, warehouse, bronze / silver / gold layers, rejects |
| réconciliation, blocage, clé de rapprochement, lignage, gouvernance, pseudonymisation | reconciliation (record linkage), blocking, matching key, lineage, governance, pseudonymization |
| sur site, à la demande, réservé, spot, élasticité, mise à l'échelle automatique, sortie (de données) | on premises, on demand, reserved, spot, elasticity, autoscaling, egress |
| responsabilité partagée, moindre privilège, verrouillage fournisseur | shared responsibility, least privilege, vendor lock-in |
| To, Go, Mo, Ko | TB, GB, MB, KB |
| application de démonstration, état de session, cache, graphe réactif | demo application, session state, cache, reactive graph |

### Chapter titles of Volume IV
Volume title: Advanced and Modern Topics. Introduction: From Models to Systems. The Volume's Data, Models, and Environment. 1 Deep Learning. 2 NLP and Language Models. 3 Big Data and Distributed Computing. 4 MLOps. 5 Data Engineering. 6 ➕ Cloud Platforms. 7 ➕ Demo Applications. Key Points. Workbook: How to use this workbook; Volume project and self-assessment.

## Writing rules
- American English, addressed to "you". Decimal point, comma for thousands.
- A dollar amount in prose is written `\$45`, because a bare `$` opens a formula.
- Natural, simple, warm English; short sentences. Translate the meaning, not the word order.
- Same chapters, section numbers, exercises, formulas, seeds and results as the French. Only names, words and number format change.
- Code is translated in full: variables, functions, comments, strings, column names. `<!--sortie-->` becomes `<!--output-->`; outputs come from `build/fill.py`, never typed by hand.
- A matplotlib string that holds two or more dollar signs writes each as `\\$`.
- Dates in tables and data stay ISO (2025-03-14); in prose, "March 14, 2025". Quotation marks are straight `"` in the source.
- If sorting by an English name changes the order of an output, the sentence around it follows the English output.
