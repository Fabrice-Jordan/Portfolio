# OscarInsight : prévoir le nombre d'Oscars d'un film

*Projet de groupe de quatre étudiants · ISSEA, ISE L5 · décembre 2026 · Ma contribution : la modélisation*

Un film nommé aux Oscars en remportera-t-il un, deux, cinq ? Notre groupe a collecté les données d'un site dynamique, comparé plusieurs modèles de comptage et construit une application de prévision. J'ai pris en charge toute la partie modélisation.

## Présentation

OscarInsight est un projet de web scraping et de modélisation. Il part d'un tableau de films primés aux Oscars, qui ne s'affiche qu'après un clic sur chaque année, collecte ces données automatiquement, puis cherche à prévoir le nombre de statuettes d'un film à partir de ses nominations. Le projet a été mené à quatre. J'ai conçu et réalisé la modélisation : choix de la loi, sélection des variables, comparaison des modèles, validation, intervalles de prévision et décomposition de la variance. Le code, le notebook d'analyse et l'application Streamlit sont dans le dépôt.

## Problématique

Combien d'Oscars remportera un film nommé, connaissant son nombre de nominations et l'année de la cérémonie ? La question est un problème de comptage particulier : le site ne liste que des films ayant gagné au moins une statuette, si bien que la variable à expliquer commence à 1 et jamais à 0, et qu'elle ne peut pas dépasser le nombre de nominations.

## Littérature et hypothèses

Le cadre de référence est celui des modèles de comptage (Cameron et Trivedi, 2013) et, pour la troncature, des modèles de Poisson tronqués en zéro. Les hypothèses testées sont les suivantes : le nombre de nominations est le principal déterminant du nombre de prix, avec un effet qui n'est pas linéaire ; l'année de la cérémonie n'a pas d'effet propre ; les caractéristiques du titre (nombre de mots, présence d'un sous-titre, d'un chiffre) n'apportent rien. L'exploration des données conforte la première : la moyenne de récompenses passe de 1,00 pour les films à une nomination à 1,35 pour ceux qui en ont quatre à six, puis à 3,56 à partir de sept.

## Données et méthodologie

### Collecte

La page source est un tableau chargé en AJAX, construit à partir de la liste Wikipédia des films oscarisés. Avec Selenium piloté par Microsoft Edge, le script lit la liste des années, clique sur chacune, attend que l'ancien tableau disparaisse puis que le nouveau apparaisse, et lit le titre, le nombre de nominations, le nombre de récompenses et la présence de l'icône du meilleur film. Chaque ligne conserve l'adresse source et la date de collecte, les doublons sont supprimés et une pause d'une seconde est respectée entre deux années. Le fichier final compte 87 films primés de 2010 à 2015, sans valeur manquante ; 61 d'entre eux, soit 70 %, n'ont remporté qu'un seul prix.

### Analyse exploratoire

Les nominations ont une moyenne de 3,9 et les récompenses de 1,7. La corrélation entre les deux est de 0,75 (Pearson) et de 0,71 (Spearman). Un test de Kruskal-Wallis ne détecte pas d'effet de l'année (p = 0,52). Le prix du meilleur film est très lié au nombre de récompenses, mais il est volontairement écarté des variables explicatives : c'est lui-même une récompense, connue seulement après la cérémonie, et l'utiliser reviendrait à fuir l'information à prédire.

### Les modèles comparés

Le modèle central est un Poisson tronqué en zéro, que j'ai codé à la main : lien logarithmique, vraisemblance de la loi tronquée maximisée par L-BFGS-B, loi calculée sur une grille puis plafonnée au nombre de nominations et renormalisée. Cette construction donne non seulement une moyenne mais aussi une médiane et la loi complète. Je l'ai comparé à une version binomiale négative, à une régression de Poisson pénalisée (paramètre choisi par validation croisée), à une forêt aléatoire volontairement bridée (300 arbres, profondeur 3) et à trois références naïves : toujours prédire 1, prédire la moyenne, ou appliquer le taux global de victoire aux nominations. Le test de surdispersion n'en trouve pas (paramètre proche de 0, p = 0,5) : le Poisson suffit.

### Sélection des variables et validation

Le socle est composé des nominations et de l'année. Sept variables candidates ont été examinées : le carré des nominations, leur interaction avec l'année et cinq caractéristiques du titre. Une variable n'est retenue que si l'intervalle bootstrap de l'écart d'erreur est entièrement négatif pour au moins deux modèles, ou si le test du rapport de vraisemblance, corrigé par la méthode de Holm, est significatif et que l'erreur baisse pour au moins 75 % des modèles. Seul le carré des nominations passe ce filtre (variation de l'erreur de −0,118, intervalle de −0,240 à −0,017, p corrigé de 0,010).

La performance est mesurée par validation croisée répétée à cinq plis et dix répétitions, soit dix prévisions hors échantillon par film, avec une erreur absolue moyenne dont l'intervalle est obtenu par bootstrap des films (2 000 tirages). Le modèle final est choisi par une règle écrite à l'avance : parmi les configurations à moins de 0,01 du minimum d'erreur, on préfère celle qui permet un intervalle de prévision, puis la plus simple. La prévision retenue est la médiane, qui minimise l'erreur absolue. Pour comparer deux modèles, un bootstrap apparié rééchantillonne les 87 films avec remise et applique les mêmes tirages aux deux modèles.

### Intervalles de prévision et décomposition de la variance

L'intervalle à 90 % de l'application combine l'incertitude des paramètres, obtenue par 500 rééchantillonnages bootstrap des films, et le bruit de comptage : on tire un jeu de paramètres au hasard, puis un nombre de prix dans la loi tronquée plafonnée, 2 000 fois, et l'on retient les quantiles 5 % et 95 %. La contribution de chaque variable au pouvoir explicatif est décomposée par les valeurs de Shapley du R², calculées exactement, en échantillon et hors échantillon.

## Résultats

Le modèle final est le Poisson tronqué avec les nominations, l'année et le carré des nominations. Son erreur absolue moyenne en validation croisée dépend de la règle de prévision : 0,44 statuette avec la moyenne de la loi prédite (intervalle à 95 % de 0,31 à 0,57) et 0,39 avec sa médiane (de 0,25 à 0,55), règle retenue parce qu'elle minimise l'erreur absolue. Ce choix s'est fait sur les mêmes données de validation, ce qui peut flatter légèrement le résultat. La meilleure référence naïve, qui applique le taux global de victoire aux nominations, atteint 0,53 : le gain est de 17 % avec la moyenne et de 25 % avec la médiane (calculs sur les valeurs non arrondies). Avec la médiane, l'écart apparié est de −0,135 statuette (intervalle de −0,261 à −0,014) et le modèle fait mieux dans 99 % des tirages bootstrap. Le R² hors échantillon est de 0,62. Les coefficients sont de 0,94 pour les nominations (intervalle bootstrap de 0,50 à 1,64), de −4,23 pour leur carré divisé par cent (de −8,20 à −1,32) et nul pour l'année (de −0,19 à 0,06). Dans la décomposition de la variance, les nominations expliquent 69 % du R² hors échantillon, leur carré 32 %, et l'année rien.

Face à la forêt aléatoire, l'écart de −0,057 n'est pas démontré : son intervalle (de −0,120 à +0,006) contient zéro, même si le modèle gagne dans 96 % des tirages. Le gain face aux références naïves est donc établi, face à la forêt il est seulement probable.

L'application Streamlit compte quatre pages : un accueil avec les chiffres clés et l'erreur de chaque modèle, une exploration filtrable des films, une page de prévision (année, nominations, prévision, intervalle à 90 %, films comparables) et une page sur la qualité des données, avec téléchargement du fichier et relance de la collecte.

![Erreur des modèles OscarInsight avec leur intervalle](../../assets/images/oscarinsight-erreurs.png)

## Limites

L'échantillon ne compte que 87 films, dont 18 avec sept nominations ou plus, et l'intervalle de l'erreur est presque aussi large que l'erreur : la largeur de l'intervalle représente 78 % de l'erreur. Seuls les films primés sont observés, ce qui introduit un biais de sélection : la prévision est conditionnelle à « au moins une statuette ». Les films sont prédits indépendamment les uns des autres, alors que chaque cérémonie distribue un nombre fixe de prix, et l'on extrapole mal au-delà de douze nominations. Les variables disponibles sont pauvres : ni catégories, ni prix des guildes, ni films nommés sans prix. Une collecte de la liste complète de Wikipédia, avec les films nommés non primés, est la suite naturelle. La courbe d'apprentissage baisse encore quand on ajoute des films.

## Références

- Cameron, A. C. et Trivedi, P. K. (2013). Regression Analysis of Count Data (2e éd.). Cambridge University Press.

- Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32.

- Efron, B. et Tibshirani, R. (1993). An Introduction to the Bootstrap. Chapman & Hall.

- Pedregosa, F. et al. (2011). Scikit-learn: machine learning in Python. Journal of Machine Learning Research, 12, 2825-2830.

Code et fichiers : https://github.com/Fabrice-Jordan/Portfolio/tree/main/projects/oscarinsight

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/oscarinsight/
