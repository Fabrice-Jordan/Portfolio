# Prédire les prix immobiliers par quartier : le scraping de Century 21

*Travaux pratiques n° 2 de web scraping · ISSEA, ISE L5 · 2026*

Peut-on estimer le prix d'un bien immobilier à partir de ses caractéristiques et de son quartier, en s'appuyant sur des annonces obtenues par scraping ? Ce travail va du scraping Selenium à une application d'estimation.

## Présentation

Ce travail pratique de web scraping enchaîne toutes les étapes d'un projet de données : scraper les annonces de vente du site century21.com pour cinq villes de la Silicon Valley (Santa Clara, San Jose, Sunnyvale, Mountain View et Fremont), les nettoyer, les analyser, modéliser le prix, puis restituer le tout dans une application Streamlit.

## Problématique

Quelle part du prix d'un bien s'explique par sa surface, ses pièces, son type et son quartier, et avec quelle précision peut-on l'estimer ? La difficulté tient à la qualité des données : des prix d'annonces et non de vente, des codes postaux très nombreux pour peu d'annonces, des valeurs extrêmes qui ne sont pas des erreurs.

## Littérature et hypothèses

Le prix immobilier est classiquement expliqué par la surface, le nombre de pièces et la localisation. L'hypothèse de départ est que la localisation, mesurée ici par le code postal et la ville, est le principal déterminant du prix au pied carré, devant le type de bien et le nombre de chambres, et que le prix au pied carré, très asymétrique, se modélise mieux en logarithme.

## Données et méthodologie

### Scraping

Le site affiche les annonces par défilement infini et ses classes CSS changent. Le scraper ne s'appuie donc sur aucun sélecteur : pour chaque texte contenant « sq. ft. », il remonte dans la page jusqu'au plus grand bloc ne contenant qu'un prix, puis lit les champs avec des expressions régulières (prix, chambres, salles de bain, surface, numéro MLS, code postal, adresse). Un script JavaScript fait défiler le conteneur jusqu'à trois défilements sans nouvelle annonce. Le scraper est tolérant aux pannes : les délais dépassés sont ignorés, chaque ville est retentée trois fois avec relance du navigateur, et chaque ville terminée est enregistrée dans son fichier pour reprendre après une coupure. Les 1 074 annonces scrapées se répartissent en 163 à Santa Clara, 293 à San Jose, 216 à Sunnyvale, 128 à Mountain View et 274 à Fremont.

### Nettoyage

Le nettoyage suit sept règles dont l'effet est consigné dans un fichier de bilan : suppression des doublons de numéro MLS puis d'adresse et de prix (3 annonces), des valeurs impossibles, des annonces sans prix, surface ou code postal, des surfaces hors de 200 à 10 000 pieds carrés ou de plus de quinze chambres (4 annonces), puis des prix au pied carré aberrants selon la règle de Tukey appliquée au logarithme (3 annonces). Les valeurs extrêmes qui ne sont pas aberrantes sont conservées et marquées (103 annonces) : elles sont réelles. Il reste 1 064 annonces, soit 99,1 %. Les chambres et salles de bain manquantes (2 % et 4 %) sont imputées par la médiane dans le pipeline, calculée sur l'entraînement seul.

### Analyse statistique

Le prix au pied carré (médiane de 821 dollars, asymétrie de 4,2) est analysé par des tests non paramétriques : Mann-Whitney entre maisons et appartements, Kruskal-Wallis entre villes. Un rapport de corrélation η² mesure le pouvoir explicatif de chaque variable catégorielle sur le logarithme du prix au pied carré : 0,45 pour le code postal (0,35 ajusté), 0,26 pour la ville, 0,12 pour le type de bien, 0,09 pour les chambres et 0,03 pour la tranche de surface.

### Modélisation

La cible est le logarithme du prix au pied carré, le prix estimé étant la surface multipliée par l'exponentielle de la prédiction. Les variables sont le logarithme de la surface, les chambres, les salles de bain, une indicatrice d'appartement, la ville et le code postal. Le quartier est encodé par un encodage cible lissé avec validation croisée interne à cinq plis : chaque annonce est encodée sans utiliser sa propre cible, ce qui évite la fuite d'information. Tout le pipeline (imputation, encodeur, normalisation, modèle) est réajusté dans chaque pli. Le jeu est coupé en 80 % de développement (851 annonces) et 20 % de test (213 annonces), le test n'étant utilisé qu'une fois. Quatre modèles sont comparés à une référence qui applique le prix médian au pied carré de la ville : Ridge, forêt aléatoire, Extra Trees et gradient boosting, avec des hyperparamètres fixes et une graine unique.

## Résultats

Sur les 213 annonces de test, Extra Trees obtient une erreur absolue moyenne de 296 665 dollars, une erreur relative moyenne de 27,7 % et un R² de 0,69 sur le logarithme du prix. Il devance la forêt aléatoire (306 537 dollars, 28,9 %, 0,68), le gradient boosting (307 274 dollars, 30,1 %, 0,67) et Ridge (357 242 dollars, 31,8 %, 0,66). La référence par ville fait 412 134 dollars et 45,9 %, de sorte que le gain d'Extra Trees est de 28 % sur l'erreur absolue. En validation croisée, Extra Trees et la forêt aléatoire sont presque à égalité (318 050 et 319 493 dollars) : le choix entre les deux est peu discriminant. L'erreur relative médiane est de 15 % pour les maisons contre 24 % pour les appartements, et de 14 % pour le quartile de prix le plus élevé contre 29 % pour le plus bas.

L'application permet de choisir le modèle, d'obtenir une estimation avec une fourchette, de voir douze annonces comparables, de comparer les quartiers de la ville et de simuler le coût d'un achat par rapport à une location, avec des hypothèses de taux, d'apport et de charges modifiables.

![Tableau de bord du projet Century 21](../../assets/images/century-dashboard.png)

## Limites

Les prix scrapés sont des prix demandés d'annonces actives et non des prix de vente. Le code postal est très fin pour l'échantillon : la médiane est d'une seule annonce par code et 79 % des codes ont moins de cinq annonces, ce qui limite l'encodage du quartier. Certaines annonces portent des libellés de ville ou des codes postaux erronés, issus de l'extraction par motif. Des variables essentielles manquent (année de construction, terrain, état, coordonnées) et l'erreur est plus forte sur les biens bon marché. La fourchette de l'application, égale au prix estimé multiplié par un plus ou moins l'erreur relative du modèle, n'est pas un intervalle de confiance statistique. Les estimations sont donc des ordres de grandeur.

Les annonces et les pages scrapées ne sont pas publiées ici, par respect des conditions d'utilisation du site : il faut consulter le fichier `robots.txt` avant tout scraping et ne contourner aucun blocage.

## Références

- Micci-Barreca, D. (2001). A preprocessing scheme for high-cardinality categorical attributes in classification and prediction problems. SIGKDD Explorations, 3(1), 27-32.

- Hoerl, A. E. et Kennard, R. W. (1970). Ridge regression: biased estimation for nonorthogonal problems. Technometrics, 12(1), 55-67.

- Geurts, P., Ernst, D. et Wehenkel, L. (2006). Extremely randomized trees. Machine Learning, 63(1), 3-42.

- Friedman, J. H. (2001). Greedy function approximation: a gradient boosting machine. Annals of Statistics, 29(5), 1189-1232.

Code et fichiers : https://github.com/Fabrice-Jordan/Portfolio/tree/main/projects/scraping-century21

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/scraping-century21/
