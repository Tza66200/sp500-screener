# Corrections de données et huit pistes pour V1+

Données jusqu'au 2026-12-31. Mesure en 3 tranches à partir du 2011-05-16. Protocole fixé le 01/01/2027 avant exécution (en-tête d'analyse_pistes.py). Toute la période a déjà été vue : ces résultats sont des indices, pas des preuves.

## 1. Vérification

- États comptables du site recalculés : 37362 états communs, 0 différents, 0 du site seul, 0 ajoutés
- Facteurs de V1+ reproduits (4 dates) : écart max 0.0e+00, cases différentes : 0
- V1+ au calendrier du site : écart relatif max 0.0e+00 avec backtest.run, 280 ventes contre 280, rendement annualisé 16,85 % depuis le 2011-03-15
- Stratégies simulées : 20
- Durée (s) : 682

## 2. Résultats (3 tranches, nets de frais)

| Stratégie | Rendement/an | 2011-2020 | 2021+ | Volatilité | Sharpe | Perte max | Bêta | Écart S&P | 3 ans battant le S&P | Ventes/an | 10 000 $ deviennent | Après impôt/an | t contre V1+ | t contre la base | Au calendrier du site |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1+ actuelle | 14,8 % | 14,9 % | 14,9 % | 16,2 % | 0,83 | −32,9 % | 0,84 | +1,3 % | 65 % | 18 | 86754 | 11,1 % | – | +1,0 | 16,8 % |
| Correction : sociétés renommées | 15,1 % | 15,2 % | 15,0 % | 16,3 % | 0,85 | −33,2 % | 0,84 | +1,6 % | 70 % | 18 | 89806 | 11,3 % | +0,7 | +1,7 | 16,4 % |
| Correction : comptes manquants | 14,4 % | 14,2 % | 14,9 % | 16,4 % | 0,81 | −34,9 % | 0,84 | +0,9 % | 57 % | 18 | 81754 | 10,8 % | −0,8 | +0,4 | 16,6 % |
| Correction : dettes | 14,9 % | 15,0 % | 14,8 % | 16,3 % | 0,83 | −33,0 % | 0,84 | +1,3 % | 67 % | 18 | 87219 | 11,2 % | +0,3 | +1,1 | 17,1 % |
| Correction : assureurs santé | 14,7 % | 14,7 % | 14,9 % | 16,3 % | 0,83 | −33,4 % | 0,84 | +1,2 % | 64 % | 18 | 85307 | 11,0 % | −0,5 | +0,8 | 16,5 % |
| Correction : facteur manquant neutre | 14,9 % | 15,0 % | 14,7 % | 16,2 % | 0,84 | −32,8 % | 0,84 | +1,3 % | 66 % | 18 | 87148 | 11,1 % | +0,2 | +1,1 | 16,9 % |
| V1+ corrigée des erreurs | 14,2 % | 14,6 % | 13,8 % | 16,3 % | 0,80 | −34,0 % | 0,84 | +0,7 % | 62 % | 19 | 80017 | 10,7 % | −1,0 | – | 16,1 % |
| 1. Rachats élargis aux dividendes et au désendettement | 14,4 % | 13,9 % | 15,3 % | 15,9 % | 0,82 | −31,0 % | 0,81 | +0,8 % | 50 % | 21 | 81470 | 10,7 % | −0,6 | +0,1 | 16,4 % |
| 2. Qualité fondée sur le cash-flow | 14,6 % | 14,3 % | 15,2 % | 16,1 % | 0,83 | −34,3 % | 0,83 | +1,1 % | 51 % | 17 | 84206 | 11,0 % | −0,3 | +0,4 | 15,5 % |
| 3. Financières et immobilier réintégrés | 14,0 % | 13,4 % | 15,3 % | 16,5 % | 0,78 | −34,8 % | 0,85 | +0,5 % | 37 % | 20 | 77726 | 10,5 % | −0,8 | −0,2 | 15,0 % |
| 4. Comparaison par industrie | 14,1 % | 13,8 % | 14,7 % | 16,5 % | 0,78 | −35,4 % | 0,86 | +0,5 % | 48 % | 20 | 78134 | 10,5 % | −0,8 | −0,2 | 14,5 % |
| 5. Momentum réduit après une forte baisse | 14,1 % | 14,2 % | 14,0 % | 16,3 % | 0,79 | −34,7 % | 0,84 | +0,5 % | 59 % | 19 | 78311 | 10,5 % | −1,2 | −0,5 | 15,6 % |
| 6. Pas d'achat des profils à risque | 14,5 % | 14,5 % | 14,5 % | 16,1 % | 0,82 | −34,0 % | 0,83 | +0,9 % | 58 % | 19 | 82441 | 10,9 % | −0,6 | +0,5 | 16,2 % |
| 7. Conservation jusqu'au rang 100 | 13,7 % | 13,6 % | 14,1 % | 16,0 % | 0,78 | −33,7 % | 0,83 | +0,2 % | 42 % | 11 | 74249 | 10,4 % | −1,3 | −0,7 | 15,4 % |
| 7 bis. Conservation jusqu'au rang 150 | 13,6 % | 13,5 % | 14,0 % | 16,1 % | 0,78 | −35,0 % | 0,83 | +0,1 % | 25 % | 7 | 73735 | 10,5 % | −1,0 | −0,5 | 15,2 % |
| 8. Poids selon la taille | 13,5 % | 14,0 % | 12,9 % | 15,9 % | 0,77 | −30,0 % | 0,82 | −0,0 % | 48 % | 19 | 72217 | 10,1 % | −1,6 | −1,1 | 15,4 % |
| V5 (base + pistes retenues) | 14,2 % | 14,6 % | 13,8 % | 16,3 % | 0,80 | −34,0 % | 0,84 | +0,7 % | 62 % | 19 | 80017 | 10,7 % | −1,0 | – | 16,1 % |
| Base + les huit pistes | 11,2 % | 11,6 % | 10,6 % | 15,9 % | 0,64 | −32,4 % | 0,84 | −2,4 % | 14 % | 14 | 52260 | 8,3 % | −2,3 | −2,0 | 12,0 % |
| S&P 500 | 13,5 % | 13,7 % | 13,5 % | 17,3 % | 0,73 | −33,8 % | 1,00 | +0,0 % | 0 % | 0 | 72616 | 11,6 % | – | – | 13,7 % |
| S&P 500 équipondéré | 11,4 % | 11,8 % | 11,0 % | 17,7 % | 0,61 | −39,0 % | 0,97 | −2,1 % | 19 % | 0 | 54082 | 9,6 % | – | – | 11,6 % |

## 3. Pistes : écart de rendement annualisé avec la base corrigée

| Piste | Totale | 2011-2020 | 2021+ | 2011-2014 | 2015-2018 | 2019-2022 | 2023+ | Perte max | Tranches gagnantes | Calendrier du site | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. Rachats élargis aux dividendes et au désendettement | +0,13 % | −0,66 % | +1,44 % | +1,09 % | −1,62 % | +0,13 % | +1,04 % | +3,0 % | 2/3 | +0,25 % | écartée |
| 2. Qualité fondée sur le cash-flow | +0,37 % | −0,27 % | +1,41 % | +1,91 % | −0,44 % | −2,62 % | +2,78 % | −0,3 % | 2/3 | −0,61 % | écartée |
| 3. Financières et immobilier réintégrés | −0,21 % | −1,21 % | +1,46 % | +0,06 % | −1,92 % | −1,66 % | +2,77 % | −0,8 % | 1/3 | −1,10 % | écartée |
| 4. Comparaison par industrie | −0,17 % | −0,80 % | +0,84 % | +1,66 % | −1,20 % | −2,38 % | +1,40 % | −1,3 % | 1/3 | −1,61 % | écartée |
| 5. Momentum réduit après une forte baisse | −0,16 % | −0,36 % | +0,17 % | +0,00 % | +0,00 % | −1,03 % | +0,38 % | −0,7 % | 1/3 | −0,48 % | écartée |
| 6. Pas d'achat des profils à risque | +0,22 % | −0,08 % | +0,70 % | +0,30 % | −0,40 % | −0,60 % | +1,55 % | +0,1 % | 2/3 | +0,10 % | écartée |
| 7. Conservation jusqu'au rang 100 | −0,55 % | −1,03 % | +0,23 % | +0,42 % | −0,29 % | −3,63 % | +1,33 % | +0,3 % | 2/3 | −0,69 % | écartée |
| 7 bis. Conservation jusqu'au rang 150 | −0,60 % | −1,04 % | +0,18 % | +1,21 % | −2,17 % | −5,09 % | +3,81 % | −1,0 % | 1/3 | −0,93 % | écartée |
| 8. Poids selon la taille | −0,75 % | −0,60 % | −0,97 % | −2,06 % | −0,40 % | +1,03 % | −1,63 % | +4,0 % | 1/3 | −0,71 % | écartée |

**V5 =** base corrigée + aucune piste.

## 4. Sélection sur une moitié, mesure sur l'autre

- Pistes choisies sur 2011-2018 : aucune. Mesurées sur l'autre moitié : 15,4 % par an, contre 15,4 % pour la base et 16,3 % pour V1+ actuelle (t –).
- Pistes choisies sur 2019 à aujourd'hui : 1. Rachats élargis aux dividendes et au désendettement. Mesurées sur l'autre moitié : 12,8 % par an, contre 13,2 % pour la base et 13,3 % pour V1+ actuelle (t −0,4).

## 5. Pouvoir prédictif (12 mois)

| Score ou facteur | Corrélation de rang | t | Top 20 battant l'univers (taux de base) |
|---|---|---|---|
| Score V1+ actuelle | +0,031 | +1,1 | 48,8 % (46,3 %) |
| Score V1+ corrigée des erreurs | +0,032 | +1,1 | 48,6 % (46,3 %) |
| Score 1. Rachats élargis aux dividendes et au désendettement | +0,030 | +1,0 | 47,4 % (46,3 %) |
| Score 2. Qualité fondée sur le cash-flow | +0,036 | +1,2 | 47,9 % (46,3 %) |
| Score 3. Financières et immobilier réintégrés | +0,026 | +0,9 | 48,5 % (46,8 %) |
| Score 4. Comparaison par industrie | +0,030 | +1,1 | 47,4 % (46,3 %) |
| Score 5. Momentum réduit après une forte baisse | +0,034 | +1,2 | 48,5 % (46,3 %) |
| Score 6. Pas d'achat des profils à risque | +0,032 | +1,1 | 48,6 % (46,3 %) |
| Score 7. Conservation jusqu'au rang 100 | +0,032 | +1,1 | 48,6 % (46,3 %) |
| Score 7 bis. Conservation jusqu'au rang 150 | +0,032 | +1,1 | 48,6 % (46,3 %) |
| Score 8. Poids selon la taille | +0,032 | +1,1 | 48,6 % (46,3 %) |
| Score V5 (base + pistes retenues) | +0,032 | +1,1 | 48,6 % (46,3 %) |
| Score Base + les huit pistes | +0,027 | +0,9 | 45,5 % (46,8 %) |
| Rachats (base) | +0,037 | +2,2 | 49,5 % (46,3 %) |
| Rachats élargis | +0,039 | +1,9 | 45,6 % (46,3 %) |
| Qualité (base) | +0,006 | +0,3 | 48,3 % (46,2 %) |
| Qualité fondée sur le cash-flow | +0,014 | +0,5 | 46,6 % (46,5 %) |
| Momentum | +0,009 | +0,2 | 47,5 % (46,2 %) |
| Valorisation | +0,003 | +0,1 | 46,3 % (46,3 %) |
| Risque au sein du secteur | +0,020 | +0,5 | 45,4 % (46,2 %) |

## 6. Secteurs (poids moyen aux revues)

| Stratégie | Health Care | Information Technology | Consumer Discretionary | Industrials | Materials | Energy | Consumer Staples | Utilities | Communication Services | Financials | Real Estate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1+ actuelle | 13 % | 14 % | 14 % | 14 % | 12 % | 10 % | 10 % | 9 % | 4 % | – | – |
| V1+ corrigée des erreurs | 14 % | 13 % | 14 % | 13 % | 12 % | 10 % | 10 % | 9 % | 4 % | – | – |
| 1. Rachats élargis aux dividendes et au désendettement | 14 % | 14 % | 14 % | 14 % | 11 % | 10 % | 11 % | 9 % | 4 % | – | – |
| 2. Qualité fondée sur le cash-flow | 13 % | 13 % | 14 % | 14 % | 12 % | 10 % | 8 % | 9 % | 6 % | – | – |
| 3. Financières et immobilier réintégrés | 11 % | 12 % | 13 % | 11 % | 10 % | 8 % | 7 % | 7 % | 2 % | 11 % | 7 % |
| 4. Comparaison par industrie | 13 % | 13 % | 13 % | 15 % | 12 % | 10 % | 11 % | 9 % | 4 % | – | – |
| 5. Momentum réduit après une forte baisse | 14 % | 13 % | 14 % | 14 % | 12 % | 10 % | 10 % | 9 % | 4 % | – | – |
| 6. Pas d'achat des profils à risque | 14 % | 14 % | 14 % | 14 % | 12 % | 10 % | 10 % | 9 % | 4 % | – | – |
| 7. Conservation jusqu'au rang 100 | 13 % | 13 % | 14 % | 14 % | 12 % | 10 % | 10 % | 9 % | 4 % | – | – |
| 7 bis. Conservation jusqu'au rang 150 | 13 % | 13 % | 14 % | 13 % | 13 % | 10 % | 11 % | 10 % | 4 % | – | – |
| 8. Poids selon la taille | 15 % | 13 % | 12 % | 11 % | 9 % | 13 % | 13 % | 7 % | 5 % | – | – |
| V5 (base + pistes retenues) | 14 % | 13 % | 14 % | 13 % | 12 % | 10 % | 10 % | 9 % | 4 % | – | – |
| Base + les huit pistes | 14 % | 15 % | 10 % | 12 % | 7 % | 8 % | 8 % | 5 % | 5 % | 10 % | 5 % |

## 7. Données

- Symboles reliés avec des cours : 32 sur 32
- Comptes SEC téléchargés : 637 sur 637, 0 introuvables, 0 erreurs
- Comptes complets ajoutés : APACHE CORP (6769), Avago Technologies LTD (1441634), BLACKROCK FINANCE, INC. (1364742), BREAD FINANCIAL HOLDINGS, INC. (1101215), BUNGELTD (1144519), Baker Hughes Co (808362), Broadcom Ltd (1649338), CIGNA CORP (701221), COMPUTER SCIENCES CORP (23082), DOW CHEMICAL CO /DE/ (29915), EATON CORP (31277), FMC TECHNOLOGIES INC (1135152), Fortune Brands Innovations, Inc. (1519751), GAP INC (39911), Google Inc. (1288776), HF SINCLAIR CORPORATION (1915657), HOLLYFRONTIER CORP (48039), INTERCONTINENTALEXCHANGE INC (1174746), MEDTRONIC INC (64670), MYLAN II B.V. (1623613), MYLAN INC. (69499), PERRIGO CO (820096), PRAXAIR INC (884905), Travel & Leisure Co. (1361658), WALT DISNEY CO/ (1001039), XEROX CORPORATION (108772)
- Erreurs de calcul des états : 0
- Revues où le momentum est réduit (piste 5) : 2020-03-16, 2020-04-15, 2020-05-15, 2022-05-16, 2022-06-15, 2022-07-15, 2022-09-15, 2022-10-17, 2022-11-15, 2022-12-15
- Couverture des mesures ajoutées (titres éligibles) : net_iss 97 %, rendement_verse 97 %, hausse_dette 96 %, marge_fcf_5a 90 %, roic_fcf_5a 90 %
- Dette à long terme introuvable (titres éligibles, mois concernés) : 16 titres, 200 mois-titres : DE (47), ORCL (27), KMB (22), ULTA (20), BAX (14), BDX (12), TMUS (11), APD (10), NOW (7), CVS (6), RHI (6), FFIV (6), ED (5), GAP (3), DVA (3), TER (1)
- Titres-mois éligibles ajoutés par les corrections : 3352 sur 64304 : AES (186), COR (149), RVTY (146), GEN (138), ELV (135), BALL (134), GAP (131), BBWI (125), APA (122), VTRS (116), LUMN (114), RTX (109), TT (108), J (105), XRX (104), BKR (103), META (102), DD (99), LHX (99), DIS (98), CI (96), LIN (91), TNL (86), FBIN (78), FTI (70), TECH (61), DXC (57), GOOGL (55), AVGO (49), MDT (48), MOH (48), DINO (36), HWM (29), KVUE (28), CPRI (26), PRGO (23), ETN (20), OGN (17), BG (11)
- Titres éligibles en moyenne : site 321, base corrigée 338, avec financières et immobilier 429
- Part des titres éligibles écartés à l'achat par la piste 6 : 18 %
- Groupes d'industries : 20 groupes ; titres éligibles sans groupe : aucun
