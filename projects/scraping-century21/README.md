# Prédiction des prix immobiliers par quartier (web scraping Century 21)

Travaux pratiques n° 2 de web scraping, ISSEA, ISE 3, 2026.

## Question
Peut-on estimer le prix d'un bien à partir de ses caractéristiques et de son quartier, à partir d'annonces collectées automatiquement ?

## Collecte
Scraping avec **Selenium** de la liste à défilement infini de century21.com pour cinq villes de la Silicon Valley (Fremont, Santa Clara, Sunnyvale, San Jose, Mountain View). Les champs sont lus dans le texte des annonces (expressions régulières) car les classes CSS changent. La collecte est conçue pour une connexion instable : délais dépassés tolérés, trois tentatives par ville, relance automatique du navigateur et sauvegarde ville par ville pour reprendre après une coupure.

## Nettoyage et analyse
1 074 annonces collectées, **1 064 retenues** (doublons adresse et prix, logements non ordinaires, prix au pi² aberrants). Les prix extrêmes sont conservés et marqués, car ils sont réels. Analyse descriptive, corrélations de Spearman, tests de Mann-Whitney et de Kruskal-Wallis, rapport de corrélation η² par variable. Détail du nettoyage dans `resultats/bilan_nettoyage.csv`.

## Modélisation
Cible : logarithme du prix au pi². Quartier encodé par code postal avec un encodage cible lissé (calculé sans fuite). Comparaison d'une référence (prix médian au pi² de la ville), de Ridge, Random Forest, Extra Trees et Gradient Boosting, par validation croisée à 5 plis sur 80 % des données, puis test final sur 20 %.

| Modèle | MAE (en dollars) | MAPE | R² (log-prix) |
|---|---|---|---|
| **Extra Trees (retenu)** | 296 665 | 27,7 % | 0,69 |
| Random Forest | 306 537 | 28,9 % | 0,68 |
| Gradient Boosting | 307 274 | 30,1 % | 0,67 |
| Ridge | 357 242 | 31,8 % | 0,66 |

## Application
Tableau de bord Streamlit (`app.py`) : choix du modèle, estimation avec fourchette, annonces comparables, quartiers de la ville, et comparaison louer ou acheter.

## Limites
Les prix sont des prix demandés d'annonces actives, pas des prix de vente. Environ 6 annonces par code postal : l'erreur reste importante (MAPE d'environ 28 %), et les estimations sont indicatives.

## Reproduire
Installer `requirements.txt`, ouvrir le notebook, exécuter toutes les cellules (le dossier `sorties_c21/` est créé), puis `streamlit run app.py`.

## Précautions éthiques
Les annonces collectées et les pages HTML ne sont pas publiées dans ce dépôt, par respect des conditions d'utilisation du site. Vérifiez `robots.txt` avant toute collecte et ne contournez aucun blocage.
