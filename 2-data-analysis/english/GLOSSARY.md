# Glossary of Series 2 (Data Analyst): French to English

Binding for the five volumes of the series. For general words (book vocabulary, statistics, writing rules) the glossary of Series 1, `1-data-science/english/GLOSSARY.md`, applies; where the two differ, this one wins for Series 2.

## Setting
| French | English |
|---|---|
| la boutique, la gérante | the shop, the owner |
| vous êtes l'analyste récemment embauchée | you are the newly hired analyst |
| canaux : Boutique, Site, Réseaux | channels: `Shop`, `Website`, `Social` (in prose: the shop, the website, social media) |
| catégories : Cuisine, Maison, Décoration, Papeterie, Jardin, Bien-être | `Cookware`, `Home`, `Décor`, `Stationery`, `Garden`, `Bath` |
| Ville A to Ville T ; Fournisseur A to H | City A to City T; Supplier A to H |
| mode_livraison : Domicile, Point relais, Retrait magasin | `Home delivery`, `Pickup point`, `Store pickup` |
| code_promo : SOLDES, BIENVENUE, FIDELITE | `SALE`, `HELLO`, `LOYALTY` |
| motif : Défaut, Mauvais choix, Livraison tardive, Changement d'avis, Autre | `Defect`, `Wrong item`, `Late delivery`, `Changed mind`, `Another reason` |
| tranche_age : moins de 25 ans, 25-34 ans ..., 65 ans et plus | `under 25`, `25-34` ..., `65 and over` |

Every label above keeps the French alphabetical order, so sorted outputs and group orders stay the same. `Décor` keeps its accent: the lessons on text encoding need it. Product names do not keep the order (see below).

## Datasets of Volume I (`build/shop_data_a1.py`; files in `data/`)
| French | English |
|---|---|
| `donnees_a1.py` | `shop_data_a1.py` |
| `clients.csv`: id_client, date_inscription, annee_naissance, ville, canal_acquisition, fidelite, email_valide, consentement_marketing | `customers.csv`: customer_id, signup_date, birth_year, city, acquisition_channel, loyalty_card, valid_email, marketing_consent |
| `produits.csv`: id_produit, nom_produit, categorie, prix_vente, cout_achat, fournisseur, date_lancement | `products.csv`: product_id, product_name, category, selling_price, purchase_cost, supplier, launch_date |
| `commandes.csv`: id_commande, date_commande, heure, id_client, canal, mode_livraison, code_promo | `orders.csv`: order_id, order_date, order_time, customer_id, channel, delivery_mode, promo_code |
| `lignes_commande.csv`: id_ligne, id_commande, id_produit, quantite, prix_unitaire, remise_pct, montant | `order_lines.csv`: line_id, order_id, product_id, quantity, unit_price, discount_pct, amount |
| `retours.csv`: id_retour, id_ligne, date_retour, motif, montant_rembourse | `returns.csv`: return_id, line_id, return_date, reason, refund_amount |
| `jours_exploitation.csv`: date, jour_semaine, nb_commandes, chiffre_affaires, temperature_moy, pluie_mm, promo_active, depense_pub | `daily_activity.csv`: date, weekday, order_count, revenue, avg_temp, rain_mm, promo_active, ad_spend |
| `enquete_satisfaction.csv`: id_reponse, date_reponse, id_client, canal, tranche_age, satisfaction_globale, satisfaction_livraison, satisfaction_prix, satisfaction_conseil, recommandation_0_10, commentaire, duree_reponse_s | `satisfaction_survey.csv`: response_id, response_date, customer_id, channel, age_band, overall_satisfaction, delivery_satisfaction, price_satisfaction, advice_satisfaction, recommend_0_10, comment, response_time_s |
| `export_caisse_brut.csv`: N° ticket, Date, Heure, Article, Catégorie, Qté, Prix unitaire, Montant | `register_export_raw.csv`: Ticket no., Date, Time, Item, Category, Qty, Unit price, Amount |
| `ventes_2025.xlsx`: Lignes, Produits, Clients | `sales_2025.xlsx`: Lines, Products, Customers |
| `boutique.db`; index idx_cmd_client, idx_cmd_date, idx_lig_cmd, idx_lig_prod | `shop.db`; indexes idx_ord_customer, idx_ord_date, idx_line_order, idx_line_product |

The raw register export keeps its semicolons, decimal commas and dd/mm/yyyy dates: in the English edition, **the cash register was set up with European settings**. It is an everyday trap for an American reader, and the lesson is the same.

### Product names
"Product, then range", as in the shop's catalog: `Candle nordic`, `Box rustic`. Only the first letter is a capital. 120 products share 60 names on purpose (two products, two prices, one name): never "fix" it.

| Category | Products, in the order of the French list |
|---|---|
| Cuisine | Casserole Saucepan, Poêle Skillet, Bol Bowl, Planche Cutting board, Théière Teapot, Couteau Knife, Moule Cake pan, Carafe Carafe, Tablier Apron, Set de table Placemat |
| Maison | Plaid Throw, Coussin Cushion, Lampe Lamp, Étagère Étagère, Miroir Mirror, Tapis Rug, Panier Basket, Rideau Curtain, Cintre Hanger, Boîte Box |
| Décoration | Bougie Candle, Vase Vase, Cadre Frame, Guirlande Garland, Statuette Figurine, Horloge Clock, Photophore Tealight holder, Affiche Poster, Suspension Pendant lamp, Bougeoir Taper holder |
| Papeterie | Cahier Notebook, Carnet Notepad, Stylo Pen, Agenda Planner, Classeur Binder, Marque-page Bookmark, Trousse Pencil case, Calendrier Calendar, Pochette Folder, Autocollants Stickers |
| Jardin | Arrosoir Watering can, Pot Flowerpot, Jardinière Planter, Sécateur Pruning shears, Parasol Parasol, Transat Deck chair, Lanterne Lantern, Gants Gloves, Bac Tub, Hamac Hammock |
| Bien-être | Savon Soap, Huile Bath oil, Diffuseur Diffuser, Encens Incense, Gommage Scrub, Tisane Herbal tea, Masque Face mask, Peignoir Bathrobe, Bougie parfumée Candle scented, Brume Room mist |

Ranges: classique classic, nordique nordic, naturel natural, compact compact, XL XL, mat matte, brillant glossy, rustique rustic, pastel pastel, design modern.

### Survey comments
See `survey()` in `shop_data_a1.py`: "Limited choice in my city.", "Customer service hard to reach.", and so on.

## Recurring code names
| French | English |
|---|---|
| ca, ca_2025, ca_par_mois | revenue, revenue_2025, revenue_by_month |
| panier, panier_moyen | order_value, average_order |
| mois, annee, trimestre, semaine, jour | month, year, quarter, week, day |
| marge, cout, remise, retournee | margin, cost, discount, returned |
| nb_commandes, nb_clients, nb_lignes | order_count, customer_count, line_count (`orders`, `customers` when it is a printed column that stays clear) |
| `charger()`, `charger_2025()`, `evaluer()`, `montrer()`, `resume()` | `load()`, `load_2025()`, `evaluate()`, `display()`, `summary()` |
| `outils_xl`: classeur, recalculer, valeurs, maquette, en_fr | `tools_xl`: workbook, recalculate, values, mockup, show |
| `outils_ch0N.py`, `fig_ch04.py` | `tools_ch0N.py`, `fig_ch04.py` |

## Terms
| French | English |
|---|---|
| chiffre d'affaires (CA) | revenue |
| panier, panier moyen | order value, average order value |
| ligne de commande, ticket de caisse | order line, receipt (the code `T33133` is a ticket number) |
| caisse, export de caisse | cash register, register export |
| HT, TTC, TVA | before tax, with tax, sales tax (the 20% rate is an example rate) |
| taux de marque (marge / prix de vente) | **margin rate** |
| taux de marge (marge / coût d'achat) | **markup rate** |
| points (de pourcentage) | percentage points |
| gérer les ex æquo | handle ties |
| EIQ, boîte à moustaches, valeur aberrante | IQR, box plot, outlier |
| erreur type, marge d'erreur, plan de sondage | standard error, margin of error, sampling design |
| sondage stratifié, en grappes, systématique, par quotas | stratified, cluster, systematic, quota sampling |
| non-réponse, redressement, ligne droite | nonresponse, weighting adjustment, straight-lining |
| désirabilité sociale, question orientée, question double | social desirability, leading question, double-barreled question |
| tableau croisé dynamique (TCD), graphique croisé dynamique | pivot table, pivot chart |
| segment, chronologie, champ calculé | slicer, timeline, calculated field |
| classeur, feuille, cellule, plage, barre de formule, poignée de recopie | workbook, sheet, cell, range, formula bar, fill handle |
| tableau structuré, plage nommée, plage dynamique (propagation) | Excel table, named range, dynamic array (spill) |
| référence relative, absolue, mixte | relative, absolute, mixed reference |
| mise en forme conditionnelle, validation des données | conditional formatting, data validation |
| dépivoter, scinder, fusionner des requêtes, ajouter des requêtes, étapes appliquées | unpivot, split, merge queries, append queries, applied steps |
| paramètres régionaux | regional settings (locale) |
| requête, jointure, sous-requête, vue, déclencheur, procédure stockée | query, join, subquery, view, trigger, stored procedure |
| fonction fenêtre, cadre, cumul, moyenne mobile | window function, frame, running total, moving average |
| multiplication des lignes | row multiplication (fan-out) |
| grain (d'une table) | grain |
| format large, format long, tableau propre | wide format, long format, tidy table |
| le tableau du lundi | the Monday table |
| tube (`%>%`, `|>`) | pipe |
| données ouvertes, extraction web | open data, web scraping |
| vérité programmée | built-in truth |
| maquette (de tableur) | mock-up |
| recoupement, vérification croisée | cross-check |
| parcours essentiel, ➕ pour aller plus loin | core path, ➕ Going further |
| temps 1, 2, 3, 4 (de l'analyse) | step 1, 2, 3, 4 |
| champions, dormants (segments de clients) | champions, dormant |

## Callout titles
Pour s'entraîner: **Practice.** Workbook, chapter N. / À retenir: **Key takeaways.** / Intuition: **Intuition.** / En pratique: **In practice.** / Piège: **Pitfall.** / Section complémentaire: **Supplementary section.** / Section optionnelle: **Optional section.** / Les données: **The data.** / Données simulées: **Simulated data.** / Ce qui est vérifié, et ce qui ne l'est pas: **What is checked, and what is not.** / Lecture: **Reading the result.** / Liste de contrôle: **Checklist.**

## Chapter titles of Volume I
Volume title: Foundations. Introduction to the Series and How to Use It. The Volume's Map, Data, and Environment. 1 Statistics Essentials. 2 Excel. 3 SQL. 4 Python and R for Analysis. 5 Data Types, Data Collection, and Survey Design. Key Points. Workbook: How to use this workbook; Volume project and self-assessment.

Series: I Foundations, II Data Preparation, III Analysis, IV Visualization and Communication, V Advanced Analytics and Automation.


# Volume II: Data Preparation

Volume title: **Data Preparation** (Cleaning, transforming, and making your data reliable). Introduction: Why Most of the Work Happens Before the Analysis. The Volume's Map, Data, and Environment. 1 Data Cleaning. 2 Transforming and Merging Data. 3 Data Quality and Reconciliation. 4 Documentation and Data Dictionaries. 5 ➕ Data Privacy and Anonymization. Key Points. Workbook: How to use this workbook; Volume project and self-assessment (titles end in "— exercises and applications", as in Volume I).

## Messy datasets (`build/messy_data_a2.py`; files in `data/`)
| French | English |
|---|---|
| `crm_clients.csv`: id_crm, prenom, nom, email, telephone, ville, code_postal, date_naissance, date_inscription, consentement_marketing, source_saisie | `crm_customers.csv`: crm_id, first_name, last_name, email, phone, city, postal_code, birth_date, signup_date, marketing_consent, entry_source |
| source_saisie: caisse, site, import | `checkout`, `website`, `import` |
| consentement: oui, Oui, OUI, O, 1, TRUE, (vide), non | `yes`, `Yes`, `YES`, `Y`, `1`, `TRUE`, (empty), `no` |
| « Vile A » (faute), « 12 mars 1985 » | `Cty A` (typo), `12 March 1985` |
| `verite_crm.csv`: id_crm, id_client, est_doublon, defauts | `truth_crm.csv`: crm_id, customer_id, is_duplicate, defects |
| défauts: casse, nom_identique, faute, initiale, inversion, espaces, email_absent, email_majuscules, email_invalide, cp_absent, cp_zero_perdu, ville_variante, naissance_impossible, naissance_format_americain, mojibake, test | case, same_name, typo, initial, swapped, spaces, email_missing, email_uppercase, email_invalid, postal_missing, postal_zero_lost, city_variant, birth_impossible, birth_us_format, mojibake, test |
| `site_commandes.csv`, `site_lignes.csv` (columns already in English) | `site_orders.csv`, `site_lines.csv` |
| `verite_site.csv`: order_ref, id_commande, id_client, total_vrai, defaut (annulee, doublon_export, test) | `truth_site.csv`: order_ref, order_id, customer_id, true_total, defect (cancelled, export_duplicate, test) |
| `caisse/caisse_2025-MM.csv`; `verite_caisse.csv`: fichier, numero_ligne_fichier, id_ligne, est_doublon | `register/register_2025-MM.csv`; `truth_register.csv`: file, file_line_number, line_id, is_duplicate |
| en-têtes: N° ticket (Ticket), Date, Heure, Article, Catégorie, Qté (Quantité), Prix unitaire, Remise (%), Montant | Ticket no. (Ticket), Date, Time, Item, Category, Qty (Quantity), Unit price, Discount (%), Amount |
| `catalogue_fournisseur.csv`: code_fournisseur, designation, famille, prix_achat_ht, fournisseur | `supplier_catalog.csv`: supplier_code, description, family, purchase_price_before_tax, supplier |
| quelques désignations en anglais (Bowl, Throw) | some descriptions in **French** (Bol, Plaid): the supplier is foreign |
| `verite_produits.csv`: code_fournisseur, id_produit | `truth_products.csv`: supplier_code, product_id |
| `stocks_tableur.xlsx` (feuille Stock 2025; Réf., Désignation, Janv. ...; ND, —, rupture, Sous-total); `verite_stocks.csv`: id_produit, mois, stock | `stock_spreadsheet.xlsx` (sheet Stock 2025; Ref., Description, Jan. ...; `ND` for "no data", `—`, `out`, Subtotal); `truth_stock.csv`: product_id, month, stock |
| `profil_clients.csv` (and `_verite`): age, canal_acquisition, revenu_annuel, nb_commandes_2025, depense_2025, satisfaction_moy, minutes_site | `customer_profiles.csv` (and `customer_profiles_truth.csv`): age, acquisition_channel, annual_income, orders_2025, spend_2025, avg_satisfaction, site_minutes |
| `montants_saisis.csv`; `verite_montants.csv`: id_ligne, anomalie, montant_vrai (decimale_x10, decimale_x100, signe_inverse, zero, placeholder_9999) | `entered_amounts.csv`; `truth_amounts.csv`: line_id, anomaly, true_amount (decimal_x10, decimal_x100, sign_flipped, zero, placeholder_9999) |
| `verite_identites.csv` | `truth_identities.csv`: customer_id, first_name, last_name, email |
| e-mails @exemple.org, @courrier.test, @mail.example | @example.org, @courier.test, @mail.example |

**European settings.** As in Volume I, the cash register, the CRM and the website's export were set up with European settings: days first (dd/mm/yyyy), decimal commas and the dollar sign after the amount (`34,92 $`, `1 245,00`) in part of the files. The data are therefore the same as in the French edition; the prose itself writes \$1,245.00.

## Terms of Volume II
| French | English |
|---|---|
| nettoyage, préparation, fiabiliser | cleaning, preparation, make reliable |
| la vérité, fichiers de vérité | the truth, truth files |
| doublon, doublon flou / approché, double scan, copie d'export | duplicate, fuzzy duplicate, double scan, export duplicate |
| valeur manquante, imputation (par la moyenne, multiple) | missing value, (mean, multiple) imputation |
| mécanisme MCAR, MAR, MNAR | MCAR, MAR, MNAR mechanism |
| plafonner (au 99e centile) | cap (winsorize) at the 99th percentile |
| règle métier | business rule |
| lignes de test, commandes annulées | test rows, canceled orders (the status value stays `cancelled`) |
| dérive de schéma | schema drift |
| en centimes | in cents |
| clé, clé naturelle, clé technique, clé de comparaison | key, natural key, surrogate key, comparison key |
| empiler, fusionner, joindre, anti-jointure | stack, merge, join, anti-join |
| cardinalité, effectifs | cardinality, row counts |
| table de faits, dimension, schéma en étoile | fact table, dimension, star schema |
| pivot, dépivot | pivot, unpivot (melt) |
| appariement approximatif, rapprochement d'enregistrements, blocage | fuzzy matching, record linkage, blocking |
| précision, rappel | precision, recall |
| exactitude, complétude, cohérence, actualité, validité, unicité | accuracy, completeness, consistency, timeliness, validity, uniqueness |
| contrôle, total de contrôle, rapport de contrôles, rupture (d'une série) | check, control total, check report, break (in a series) |
| réconciliation, écart, cascade, équation de conservation | reconciliation, gap, waterfall, conservation equation |
| seuil de tolérance, rapport d'exceptions, au dollar près | tolerance threshold, exception report, to the dollar |
| cadre de validation, attente, suite d'attentes | validation framework, expectation, expectation suite |
| fiche de jeu de données, journal des décisions, dictionnaire de données, glossaire métier | dataset sheet, decision log, data dictionary, business glossary |
| lignage, piste d'audit, empreinte | lineage, audit trail, fingerprint (hash) |
| donnée personnelle, sensible; quasi-identifiant | personal data, sensitive data; quasi-identifier |
| pseudonymisation, anonymisation, hachage à clé, sel, table de correspondance | pseudonymization, anonymization, keyed hash, salt, lookup table |
| réidentification, k-anonymat, l-diversité, confidentialité différentielle, généraliser, supprimer | re-identification, k-anonymity, l-diversity, differential privacy, generalize, suppress |
| petits effectifs, prestataire, personne chargée de la protection des données | small counts, service provider, data protection officer |


# Volume III: Analysis

Volume title: **Analysis** (Finding answers in the data). Introduction: (translate the French subtitle). The Volume's Map, Data, and Environment. 1 Exploratory Data Analysis. 2 Hypothesis Tests, A/B Tests, and Correlation. 3 Regression for Business Questions. 4 Segmentation and Cohort Analysis. 5 Time Series and Trend Analysis. 6 KPI Design and Metric Frameworks. 7 ➕ Variance and Root-Cause Analysis. 8 ➕ Pareto, ABC Analysis, and Benchmarking. 9 ➕ Financial Analysis. 10 ➕ Marketing and Web Analytics. 11 ➕ Operations and Supply Chain Analytics. 12 ➕ HR Analytics. 13 ➕ Sensitivity Analysis, Simulation, and Scenarios. Key Points. Workbook: How to use this workbook; chapter titles end in "— exercises and applications"; Volume project and self-assessment. The closing files keep the prefix `99`.

File slugs (sections): 00-a-introduction, 00-b-data-and-environment; NN-0-intro, NN-x-summary; 01-1-univariate, 01-2-bivariate-multivariate, 01-3-patterns-anomalies, 01-4-eda-checklist; 02-1-essential-tests, 02-2-ab-tests, 02-3-correlation, 02-4-test-catalog, 02-5-power-sample-size; 03-1-linear-regression, 03-2-interpreting-coefficients, 03-3-logistic-regression; 04-1-segmentation, 04-2-cohorts, 04-3-rfm-clv-churn, 04-4-funnels-retention; 05-1-trend-seasonality, 05-2-moving-averages-forecasts, 05-3-seasonality-planning; 06-1-good-kpi, 06-2-trees-frameworks, 06-3-targets-baselines-thresholds; 07-1-budget-actual, 07-2-price-volume-mix, 07-3-root-causes; 08-1-pareto-abc, 08-2-benchmarking; 09-1-statements, 09-2-profitability-ratios, 09-3-costs-break-even; 10-1-sessions-sources-funnel, 10-2-cac-roi-attribution, 10-3-reading-web-analytics; 11-1-deliveries, 11-2-inventory, 11-3-suppliers; 12-1-headcount-turnover, 12-2-pay-equity, 12-3-departures-ethics; 13-1-sensitivity, 13-2-monte-carlo, 13-3-scenarios; 99-1-key-points. Workbook: 00-how-to-use, NN-exercises, 99-project-self-assessment.

## Datasets (`build/analysis_data_a3.py`; files in `data/`; copies of Volume I keep their names)
| French | English |
|---|---|
| `jours_incidents.csv` (columns of `jours_exploitation`) | `daily_incidents.csv` (columns of `daily_activity`) |
| `verite_incidents.csv`; panne_site, commande_b2b, erreur_saisie, fermeture_boutique, doublon_journee | `truth_incidents.csv`: date, type, description; site_outage, b2b_order, entry_error, shop_closure, duplicate_day |
| `ab_email.csv`: id_contact, groupe, heure_envoi, est_client, ouvert, clique, achat_7j, montant_7j | `ab_email.csv`: contact_id, group, send_hour, is_customer, opened, clicked, purchase_7d, amount_7d |
| `ab_site.csv`: id_session, date, groupe, appareil, nouveau_visiteur, commande, montant | `ab_site.csv`: session_id, date, group, device, new_visitor, ordered, amount |
| `sessions_web.csv`: id_session, date, source, appareil, nouveau_visiteur, pages_vues, duree_s, ajout_panier, debut_paiement, commande, id_commande | `web_sessions.csv`: session_id, date, source, device, new_visitor, page_views, duration_s, add_to_cart, checkout_started, ordered, order_id |
| appareil: mobile, ordinateur, tablette | device: `mobile`, `desktop`, `tablet` (sorted tables start with desktop: the order differs from the French) |
| source: direct, organique, payant, email, reseaux, referent | `direct`, `organic`, `paid`, `email`, `social`, `referral` |
| `campagnes.csv`: mois, source, depense, impressions, clics | `campaigns.csv`: month, source, spend, impressions, clicks |
| `budget_reel_2025.csv`: mois, categorie, canal, ca_budget, ca_reel, quantite_*, prix_moyen_*, marge_budget, marge_reelle | `budget_actual_2025.csv`: month, category, channel, revenue_budget, revenue_actual, quantity_budget/_actual, avg_price_budget/_actual, margin_budget, margin_actual |
| `benchmark_secteur.csv`: indicateur, unite, mediane_secteur, quartile_1, quartile_3 | `industry_benchmark.csv`: indicator, unit, industry_median, quartile_1, quartile_3 |
| les 12 indicateurs | Gross margin rate (before tax), Return rate (lines), Average order value, Website conversion rate, Website share of revenue, Inventory turnover (per year), Stockout rate, On-time deliveries, Customer acquisition cost, Customers active at 12 months, Staff costs as a share of revenue, Annual email unsubscribe rate |
| `compte_resultat_mensuel.csv`: mois, ca_ht, achats, variation_stock, marge_brute, frais_personnel, loyers_charges, marketing, livraison, frais_bancaires, amortissements, autres_charges, resultat_exploitation | `monthly_income_statement.csv`: month, revenue_before_tax, purchases, stock_change, gross_margin, staff_costs, rent_utilities, marketing, delivery, bank_fees, depreciation, other_costs, operating_income |
| `bilan_annuel.csv`: annee, immobilisations_nettes, stock, creances_clients, tresorerie, dettes_fournisseurs, autres_dettes, capitaux_propres, emprunt, ca_ht, resultat_exploitation | `annual_balance_sheet.csv`: year, net_fixed_assets, inventory, receivables, cash, payables, other_liabilities, equity, loan, revenue_before_tax, operating_income |
| `livraisons.csv`: id_commande, date_commande, canal, mode_livraison, transporteur, date_expedition, date_livraison, delai_promis_j, colis_abime, retard | `deliveries.csv`: order_id, order_date, channel, delivery_mode, carrier (Carrier A/B/C), ship_date, delivery_date, promised_days, damaged, late |
| `reappro_fournisseur.csv`: id_achat, fournisseur, id_produit, date_commande, delai_promis_j, delai_reel_j, quantite_commandee, quantite_recue | `purchase_orders.csv`: purchase_id, supplier, product_id, order_date, promised_days, actual_days, ordered_quantity, received_quantity |
| `stock_quotidien.csv`: id_produit, date, stock_fin_jour, demande, rupture, point_de_commande | `daily_stock.csv`: product_id, date, closing_stock, demand, stockout, reorder_point |
| `employes.csv`, `employes_annees.csv`: id_employe, annee, poste, site, genre, anciennete, salaire_brut_mensuel, heures_sup_mensuelles, jours_absence, evaluation, promotion, depart_dans_l_annee | `employees.csv`, `employee_years.csv`: employee_id, year, job, site, gender, tenure, monthly_gross_salary, monthly_overtime_hours, absence_days, rating, promotion, left_during_year |
| `departs.csv`: id_employe, date_depart, motif (démission, fin de contrat, licenciement, retraite) | `departures.csv`: employee_id, departure_date, reason (resignation, end of contract, dismissal, retirement) |
| postes: Administratif, Caissier, Logistique, Responsable, Service client, Vendeur | jobs: Administrative, Cashier, Logistics, Manager, Service agent, Shop assistant (same order) |
| site: Boutique, Entrepôt, Siège; genre F, H | site: Shop, Warehouse, Head office (sorted tables start with Head office); gender F, M |
| `outils_chNN.py`, `fig_ch05.py`; import ... as O, as FG, `donnees_a3 as G` | `tools_chNN.py`, `fig_ch05.py`; same aliases; `analysis_data_a3 as G` |

## Terms of Volume III
| French | English |
|---|---|
| analyse exploratoire, univariée, bivariée, multivariée | exploratory data analysis (EDA), univariate, bivariate, multivariate |
| asymétrique (à droite), échelle logarithmique, écart médian absolu | (right-)skewed, log scale, median absolute deviation (MAD) |
| motif, anomalie, incident, signaler, fausse alerte | pattern, anomaly, incident, flag, false alarm |
| paradoxe de Simpson, effet de composition (mix) | Simpson's paradox, mix effect |
| hypothèse nulle, p-valeur, seuil, bilatéral | null hypothesis, p-value, significance level, two-sided |
| puissance, taille d'échantillon, effet minimal détectable | power, sample size, minimum detectable effect |
| défaut de répartition (SRM), effet de nouveauté, regarder avant la fin | sample ratio mismatch (SRM), novelty effect, peeking |
| khi-deux, test exact, test de rangs, permutation, comparaisons multiples | chi-square, exact test, rank test, permutation, multiple comparisons |
| pente, ordonnée à l'origine, résidu, variable de contrôle, colinéarité | slope, intercept, residual, control variable, collinearity |
| rapport de cotes, cote | odds ratio, odds |
| tout le reste étant égal par ailleurs | all else being equal |
| segmentation, k-moyennes, stabilité, portefeuille | segmentation, k-means, stability, portfolio (or customer base) |
| cohorte, rétention, réachat, censure | cohort, retention, repurchase, censoring |
| valeur vie client, actualisation, client actif, churn | customer lifetime value (CLV), discounting, active customer, churn |
| entonnoir, étape, abandon de panier | funnel, step, cart abandonment |
| tendance, saisonnalité, indice saisonnier, désaisonnaliser, calendrier | trend, seasonality, seasonal index, deseasonalize, calendar |
| moyenne mobile, lissage exponentiel, prévision naïve (saisonnière), erreur absolue moyenne | moving average, exponential smoothing, (seasonal) naive forecast, mean absolute error (MAE) |
| KPI, indicateur, arbre d'indicateurs, garde-fou, indicateur avancé / retardé | KPI, metric (indicator when it is a listed measure), metric tree, guardrail metric, leading / lagging indicator |
| cible, référence, seuil d'alerte, carte de contrôle | target, baseline, alert threshold, control chart |
| écart (budget contre réalisé), prix-volume-mix, cascade | variance (budget versus actual), price-volume-mix, waterfall (bridge) |
| cause racine, cinq pourquoi, diagramme en arêtes de poisson; établie, probable, à examiner | root cause, five whys, fishbone diagram; established, likely, to be examined |
| analyse ABC, courbe de concentration, étalonnage (benchmarking), quartile | ABC analysis, concentration curve, benchmarking, quartile |
| compte de résultat, bilan, actif, passif, capitaux propres, emprunt | income statement, balance sheet, assets, liabilities and equity, equity, loan |
| résultat d'exploitation, résultat net, marge brute, taux de marge brute, amortissements | operating income, net income, gross margin, gross margin rate, depreciation |
| besoin en fonds de roulement (BFR), créances clients, dettes fournisseurs, trésorerie, liquidité générale / réduite | working capital requirement (WCR: operating working capital), receivables, payables, cash, current ratio / quick ratio |
| coûts fixes, variables, seuil de rentabilité, point mort, marge sur coûts variables, marge de sécurité, levier opérationnel | fixed, variable costs, break-even point, break-even date, contribution margin, margin of safety, operating leverage |
| coût d'acquisition (CAC), ROAS, ROI, attribution (dernier clic), incrémental | customer acquisition cost (CAC), ROAS, ROI, attribution (last click), incremental |
| session, visite, rebond, référent, trafic organique / payant | session, visit, bounce, referral, organic / paid traffic |
| niveau de service, à l'heure, colis abîmé, transporteur, délai | service level, on time, damaged parcel, carrier, lead time |
| rupture de stock, stock de sécurité, point de commande, quantité économique (Wilson), couverture, rotation | stockout, safety stock, reorder point, economic order quantity (EOQ), days of cover, turnover |
| effectif, turnover, absentéisme, départ, personnes-années, compa-ratio | headcount, turnover, absenteeism, departure, person-years, compa-ratio |
| écart brut, écart ajusté (de salaire) | raw gap, adjusted gap |
| analyse de sensibilité, tornade, seuil de bascule, loi triangulaire, graine, tirage | sensitivity analysis, tornado chart, tipping point, triangular distribution, seed, draw |
| scénario prudent / central / favorable, coût du regret | cautious / central / favorable scenario, regret |
| Lecture. / Rappel d'honnêteté. / La question de la gérante. / Chapitre complémentaire. / Remarque. | **Reading the result.** / **An honest reminder.** / **The owner's question.** / **Supplementary chapter.** / **Remark.** |


# Volume IV: Visualization and Communication

Volume title: **Visualization and Communication** (Making findings understood and used). Introduction: A Finding That Nobody Understands Has No Value. The Volume's Map, Data, and Environment. 1 Visualization Principles. 2 Dashboards. 3 Visualization with Python. 4 Storytelling and Report Writing. 5 Presenting to Nontechnical Audiences. Key Points. Workbook: How to use this workbook; chapter titles end in "— exercises and applications"; Volume project and self-assessment.

File slugs (sections): 00-a-introduction, 00-b-data-and-environment; NN-0-intro, NN-x-summary; 01-1-choosing-a-chart, 01-2-clarity-layout, 01-3-color-accessibility-design, 01-4-misleading-charts; 02-1-power-bi, 02-2-tableau, 02-3-dashboard-design, 02-4-advanced-power-bi, 02-5-other-bi-tools; 03-1-matplotlib-seaborn, 03-2-plotly, 03-3-dash-streamlit-shiny, 03-4-maps; 04-1-data-stories, 04-2-writing-reports, 04-3-summaries-one-pagers-presentations, 04-4-automated-reports; 05-1-know-your-audience, 05-2-presenting-results-recommendations, 05-3-gathering-requirements, 05-4-cross-cutting-skills; 10-1-key-points. Workbook: 00-how-to-use, NN-exercises, 10-project-self-assessment.

Data: everything of Volume III under the same names (`analysis_data_a3.py`, `tools_chNN.py`), plus `villes.csv` (ville, x_km, y_km, region, habitants; Région 1 to 4) → `cities.csv` (city, x_km, y_km, region, population; Region 1 to 4), generated by `visual_data_a4.py`. `REGENERER_CAPTURES` → `REGENERATE_SCREENSHOTS`. Apps: `app_streamlit.py`, `app_dash.py`, `app_shiny.R`; autonome.html, barres.html, serie.html, rapport.html, lundi.html → standalone.html, bars.html, series.html, report.html, monday.html.

| French | English |
|---|---|
| enseignement (d'une analyse) | finding, insight |
| graphique en barres, barres groupées / empilées, courbe, nuage de points, camembert, histogramme | bar chart, grouped / stacked bars, line chart, scatter plot, pie chart, histogram |
| carte thermique, carte choroplèthe, à cercles, cascade, petits multiples, entonnoir, aire empilée | heatmap, choropleth map, proportional-circle map, waterfall, small multiples, funnel, stacked area |
| encodage visuel, longueur, position, teinte, intensité | visual encoding, length, position, hue, intensity |
| encre, bruit visuel, étiquetage direct, légende, titre qui conclut | ink, clutter, direct labeling, legend, headline title (a title that states the conclusion) |
| palette qualitative, séquentielle, divergente; contraste; daltonisme | qualitative, sequential, diverging palette; contrast; color blindness |
| système de design, grille, gouttière, composant | design system, grid, gutter, component |
| axe tronqué, double axe, cueillette de cerises, graphique trompeur | truncated axis, dual axis, cherry-picking, misleading chart |
| tableau de bord, page de la gérante, carte (d'indicateur), segment, filtre, infobulle, exploration | dashboard, the owner's page, KPI card, slicer, filter, tooltip, drill-down |
| mesure (DAX), colonne calculée, contexte de filtre, relation, modèle en étoile, sécurité par lignes | measure, calculated column, filter context, relationship, star schema, row-level security (RLS) |
| actualisation, espace de travail, passerelle, licence, publier | refresh, workspace, gateway, license, publish |
| étagère, pilule, champ calculé, niveau de détail (Tableau) | shelf, pill, calculated field, level of detail (LOD) expression |
| maquette, maquette filaire | mock-up, wireframe |
| récit de données, arc, fil conducteur, storyboard, chute | data story, arc, common thread, storyboard, punch line |
| synthèse de direction, note d'une page, diapositive, annexe | executive summary, one-pager, slide, appendix |
| rapport récurrent, planifier, notebook paramétré, contrôle avant envoi | recurring report, schedule, parameterized notebook, pre-send check |
| public, interlocuteur, partie prenante, décideur, non technique | audience, contact, stakeholder, decision maker, nontechnical |
| recueil des besoins, question métier, fiche de cadrage, objection | requirements gathering, business question, scoping sheet, objection |
| compétences transversales | cross-cutting skills (soft skills) |


# Volume V: Advanced Analytics and Automation

Volume title: **Advanced Analytics and Automation** (From one-off analyses to reproducible systems). Introduction: From One-Off Analyses to Reproducible Systems. The Volume's Map, Data, and Environment. 1 Data Warehouses and Modeling. 2 ETL and Workflow Automation. 3 Introduction to Predictive Analytics. 4 Risk and Insurance Analytics. 5 Using LLMs for Analysis (➕). Key Points. Workbook: How to use this workbook; chapter titles end in "— exercises and applications"; Volume project and self-assessment.

File slugs (sections): 00-a-introduction, 00-b-data-and-environment; NN-0-intro, NN-x-summary (01-6, 02-7, 03-5, 04-7, 05-6); 01-1-warehouse-concepts, 01-2-star-schema, 01-3-facts-dimensions-grain, 01-4-dimensional-modeling, 01-5-cloud-warehouses; 02-1-etl-principles, 02-2-scheduled-scripts, 02-3-errors-logging, 02-4-orchestration-tools, 02-5-rpa, 02-6-api-email; 03-1-what-it-brings, 03-2-predicting-orders (= 03-2-modeles-simples), 03-2-repurchase-90-days, 03-3-handing-over, 03-4-automl; 04-1-claims, 04-2-portfolio, 04-3-reporting, 04-4-frequency-severity, 04-5-early-warnings, 04-6-bank-insurer-reporting; 05-1-what-is-an-llm, 05-2-text-to-sql, 05-3-synthetic-data, 05-4-writing-reports, 05-5-good-practices; 10-1-key-points. Workbook: 00-how-to-use, NN-exercises, 10-project-self-assessment.

Data: everything of Volume III under the same names (`analysis_data_a3.py`), plus the insurer and the bank (`build/risk_data_a5.py`), same rows and numbers as the French:

| French | English |
|---|---|
| `polices.csv`: id_police, annee_debut, age_conducteur, classe_age (< 25 ans, 25-39 ans, 40-59 ans, 60 ans et +), zone, puissance, usage (Privé, Professionnel), bonus, canal (Agence, Courtier, Web) | `policies.csv`: policy_id, start_year, driver_age, age_class (< 25, 25-39, 40-59, 60+), zone, power, use (Personal, Professional), bonus_malus, channel (Agency, Broker, Web) |
| `expositions.csv`: id_police, annee, exposition, prime_annuelle, prime_acquise | `exposures.csv`: policy_id, year, exposure, annual_premium, earned_premium |
| `sinistres.csv`: id_sinistre (S…), id_police, date_survenance, date_declaration, nature (Corporel, Matériel), statut (Clos, Ouvert), montant_paye, reserve_dossier | `claims.csv`: claim_id (C…), policy_id, accident_date, report_date, type (Bodily injury, Property damage), status (Closed, Open), paid_amount, case_reserve |
| `paiements.csv`: id_sinistre, date_paiement, montant | `payments.csv`: claim_id, payment_date, amount |
| `verite_sinistres.csv`: id_sinistre, cout_ultime, declare_au_31_12_2025 | `truth_claims.csv`: claim_id, ultimate_cost, reported_by_2025_12_31 |
| `prets.csv`: id_pret, date_octroi, montant, duree_mois, taux, segment (Particulier, Professionnel), secteur (Bâtiment, Commerce, Industrie, Restauration, Services), region, score_origine | `loans.csv`: loan_id, origination_date, amount, term_months, rate, segment (Individual, Professional), sector (Building, Commerce, Industry, Restaurants, Services), region, origination_score |
| `suivi_mensuel.csv`: id_pret, mois, age_mois, encours, jours_retard, incidents_3m, utilisation_decouvert | `monthly_tracking.csv`: loan_id, month, age_months, balance, days_past_due, incidents_3m, overdraft_use |
| `verite_prets.csv`: id_pret, age_defaut, defaut_brutal | `truth_loans.csv`: loan_id, default_age, sudden_default |
| `ch01-historique-clients.csv`: id_client, ville, date_debut, date_fin, courant; `ch01-historique-produits.csv`: id_produit, categorie, … | `ch01-customer-history.csv`: customer_id, city, start_date, end_date, current; `ch01-product-history.csv`: product_id, category, … |
| dépôt de fichiers `ch02-depot/`: commandes_2025-MM(_v2).csv, manifeste.csv (fichier, date_livraison, lignes_annoncees), verite.json | landing folder `ch02-landing/`: orders_2025-MM(_v2).csv, manifest.csv (file, delivery_date, announced_rows), truth.json |
| id_ligne, id_commande, date_commande, id_client, canal, id_produit, quantite, montant; alias total_ligne | line_id, order_id, order_date, customer_id, channel, product_id, quantity, amount; alias line_total |
| `ch04-compta-primes.csv`: annee, prime_comptabilisee; `ch04-regularisations.csv`: reference, annee_gestion, date_comptable, motif, montant | `ch04-premium-ledger.csv`: year, booked_premium; `ch04-adjustments.csv`: reference, management_year, accounting_date, reason, amount |
| `ch05-questions-or.csv`: id, question, ordre, piege, sql_reference; `ch05-propositions.json`; `ch05-sorties-modele.json` | `ch05-gold-questions.csv`: id, question, ordered, trap, reference_sql; `ch05-proposals.json`; `ch05-model-outputs.json` |

Environment variables: `REGENERER_CAPTURES` → `REGENERATE_SCREENSHOTS`; `REGENERER_SORTIES` → `REGENERATE_OUTPUTS`; `API_COLIS_CLE` → `PARCEL_API_KEY`; `SMTP_UTILISATEUR` / `SMTP_MOT_DE_PASSE` → `SMTP_USER` / `SMTP_PASSWORD`. Tools: `tools_chNN.py`, `ch02_api.py`, `figs_chNN.py` (= `fig_chNN.py`). Email addresses: `owner@shop.example`, `reports@shop.example`.

Names shared by several chapters (Chapter 2's tools are reused by the project, Chapter 5's by the project):

| French | English |
|---|---|
| schémas `src`, `dwh`; fait_ligne, fait_…, dim_client, dim_produit, dim_date, dim_canal | `src`, `dwh`; fact_line, fact_…, dim_customer, dim_product, dim_date, dim_channel |
| rejets (fichier, ligne, motif, contenu); executions (id_execution, mois, fichier, debut, fin, statut, lignes_lues, lignes_chargees, lignes_rejetees, message) | rejects (file, row_number, reason, content); runs (run_id, month, file, started_at, ended_at, status, rows_read, rows_loaded, rows_rejected, message) |
| statuts SUCCES / ECHEC | SUCCESS / FAILED |
| ContratViole, SourceVide, ControleEchoue | ContractViolated, EmptySource, CheckFailed |
| extraire, transformer, charger, charger_dimensions, controler, executer, rattraper, nouvel_entrepot, manifeste, verite, journal, Horloge, fr() | extract, transform, load, load_dimensions, check, run, catch_up, new_warehouse, manifest, truth, make_log, Clock, fmt() (1,234.5; minus sign "-") |
| doublon exact, valeur illisible ou manquante, canal inconnu, montant négatif, client inconnu | exact duplicate, unreadable or missing value, unknown channel, negative amount, unknown customer |
| faits_mensuels, verifier_nombres, extraire_nombres, valider, questions_or, construire_entrepot, ouvrir_lecture | monthly_facts, check_numbers, extract_numbers, validate, gold_questions, build_warehouse, open_read_only |
| ca, panier_moyen, ca_vs_mois_precedent_pct, ca_vs_annee_precedente_pct, commandes_vs_annee_precedente_pct, categorie_leader, part_categorie_leader_pct, livraisons_en_retard_pct | revenue, average_order_value, revenue_vs_previous_month_pct, revenue_vs_previous_year_pct, orders_vs_previous_year_pct, top_category, top_category_share_pct, late_deliveries_pct |
| confirmé / introuvable / unité douteuse | confirmed / not found / doubtful unit |

| French | English |
|---|---|
| entrepôt de données, base opérationnelle, couches (brute, nettoyée, présentation), lac de données | data warehouse, operational database, layers (raw, cleaned, presentation), data lake |
| schéma en étoile, flocon, table de faits, grain / granularité, mesure additive / semi-additive / non additive | star schema, snowflake schema, fact table, grain, additive / semi-additive / non-additive measure |
| clé de substitution, clé naturelle, membre inconnu, dimension conforme, dimension jouant des rôles, dimension dégénérée | surrogate key, natural key, unknown member, conformed dimension, role-playing dimension, degenerate dimension |
| dimension à évolution lente (type 1, 2, 3), matrice des processus (bus), data mart | slowly changing dimension (SCD; type 1, 2, 3), bus matrix, data mart |
| fan-out, rapprochement, entrepôt infonuagique, élagage de partitions | fan-out, reconciliation, cloud data warehouse, partition pruning |
| frais de port (facturés), hors taxe / toutes taxes | shipping fees (charged), before tax / with tax |
| ETL, chargement complet / incrémental, idempotence, fusion (upsert), empreinte, filigrane | ETL, full / incremental load, idempotence, merge (upsert), fingerprint (hash), watermark |
| contrat de données, quarantaine, rejet, orphelin, fichier tronqué, renvoi | data contract, quarantine, reject, orphan row, truncated file, resend |
| planificateur, rattrapage, verrou, journal / journalisation, reprise (réessai), recul exponentiel | scheduler, catch-up (backfill), lock, log / logging, retry, exponential backoff |
| échouer bruyamment, garde-fou, jouet pédagogique | fail loudly, guardrail, teaching toy |
| orchestration, graphe de tâches (DAG), lignage, bas code, automatisation robotisée (RPA) | orchestration, task graph (DAG), lineage, low-code, robotic process automation (RPA) |
| référence naïve (saisonnière), origine glissante, fourchette, horizon | naive (seasonal) baseline, rolling origin, prediction range (interval), horizon |
| fuite d'information, calibration, courbe de gain, seuil, dérive, passer la main, dossier de passation | data leakage, calibration, gain curve, threshold, drift, hand over, handover file |
| risque de modèle, mini-AutoML, piège du classement | model risk, mini-AutoML, the leaderboard trap |
| sinistre, survenance, déclaration, exposition, fréquence, coût moyen, prime pure, prime acquise | claim, accident (date), reporting, exposure, frequency, average cost (severity), pure premium, earned premium |
| ratio S/P, ratio combiné, frais, résultat technique | loss ratio, combined ratio, expenses, underwriting result |
| provision dossier par dossier, tardifs (IBNR), triangle de développement, chain ladder, coût ultime, boni/mali | case reserve, incurred but not reported (IBNR), development triangle, chain ladder, ultimate cost, favorable/adverse development |
| gros sinistre, plafonner, zone, tarif, sous-tarifé, année de survenance | large claim, cap, zone, rate (tariff), underpriced, accident year |
| encours, octroi, cohorte (millésime), à âge égal, matrice de transition, créances douteuses, concentration, provisions | outstanding balance, origination, cohort (vintage), at equal age, transition matrix, nonperforming loans, concentration, loan loss provisions |
| alerte précoce, défaut brutal, comité de crédit, direction des risques | early warning, sudden default, credit committee, risk department |
| état (de reporting), régularisation, avenant, piste d'audit | report (return), adjustment, endorsement, audit trail |
| LLM, jeton, température, fenêtre de contexte, amorce, décodage glouton, hallucination | LLM, token, temperature, context window, prompt start, greedy decoding, hallucination |
| harnais, jeu de questions de référence, réponse illustrative, injection (de prompt) | harness, gold question set, illustrative answer, (prompt) injection |
| donnée synthétique, réidentification | synthetic data, re-identification |
| Le modèle propose, le harnais décide, l'analyste signe. | The model proposes, the harness decides, the analyst signs. |
