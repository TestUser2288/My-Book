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
