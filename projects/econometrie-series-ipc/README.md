# Modéliser et prévoir l'indice des prix du Sénégal : SARMA puis VECM

*Projet individuel d'économétrie des séries temporelles · ISSEA, ISE 2 · Python et AMJanalyser, logiciel d'analyse que j'ai développé*

Comment se comporte l'indice des prix à la consommation sur vingt-six ans, que peut-on en prévoir à court terme, et les prix de l'alimentation et du transport l'entraînent-ils à long terme ? Ce projet suit la démarche complète, de l'analyse graphique au modèle à correction d'erreur.

## Présentation

Ce projet d'économétrie des séries temporelles modélise l'indice des prix à la consommation (IPC) du Sénégal à partir de 312 observations mensuelles, de janvier 2000 à décembre 2025. Il comporte deux parties : une modélisation univariée de l'IPC général, qui aboutit à des prévisions sur 2024 et 2025 comparées aux valeurs réalisées, puis une modélisation multivariée de trois indices (général, alimentation, transport). Les analyses ont été conduites avec AMJanalyser, un logiciel d'analyse de séries que j'ai développé, et avec Python pour les procédures économétriques plus avancées.

![Tableau de bord du projet d'économétrie des séries temporelles](../../assets/images/econometrie-ipc-dashboard.png)

## Problématique

Une série de prix est rarement docile : elle a une tendance, des ruptures, un choc exceptionnel (la chute de janvier 2023) et une saisonnalité qui n'apparaît qu'après traitement. Comment la rendre modélisable sans la déformer, quel modèle retenir pour prévoir sur deux ans et, une fois la série replacée parmi ses composantes, les indices de l'alimentation et du transport entretiennent-ils avec l'indice général une relation de long terme qui dise par où passe l'inflation ?

## Littérature et hypothèses

Le cadre est celui de l'analyse classique des séries temporelles (Hamilton, 1994 ; Brockwell et Davis, 2002) : tendance, saisonnalité et résidu, stationnarité, modèles ARMA saisonniers. Les ruptures de tendance sont recherchées avec la procédure de Bai et Perron (1998) et confirmées par le test de Chow (1960). Dans la partie multivariée, la cointégration de Johansen (1991) décide entre un VAR sur les différences et un modèle à correction d'erreur. L'hypothèse de départ est que l'IPC est intégré d'ordre un, avec des ruptures de tendance, et que l'indice général est lié à ses composantes alimentation et transport par au moins une relation de long terme.

## Données et méthodologie

### Comprendre la série

La série brute croît sans retour vers une moyenne et les tests de racine unitaire convergent : les trois spécifications de Dickey-Fuller augmenté ne rejettent pas la racine unitaire (probabilités de 0,35 à 0,90), le test KPSS rejette la stationnarité et celui de Zivot-Andrews, qui admet une rupture endogène, confirme. Le test de Bai-Perron, avec un trimming de 15 % et au plus trois ruptures, minimise le critère BIC pour deux ruptures, confirmées par le test de Chow en juin 2007 (F de 33,4) et en avril 2020 (F de 11,1). La série se découpe en trois phases : croissance modérée, accélération, puis perturbation après la crise sanitaire. Le choix entre décomposition additive et multiplicative se fait sur les logarithmes, où la variance résiduelle du modèle multiplicatif (0,0005) est environ 12 000 fois plus faible que celle du modèle additif (5,91). La série de travail est donc le logarithme de l'IPC.

### Tendance, saisonnalité et résidus

Le test de Mann-Kendall confirme une tendance croissante. Parmi les ajustements linéaire, quadratique et cubique de la moyenne mobile, le quadratique est le meilleur (R² ajusté de 0,883, AIC et BIC les plus bas). Les tests de Kruskal-Wallis et de Friedman ne détectent aucune saisonnalité déterministe. Les résidus de la tendance sont stationnaires, mais autocorrélés, non normaux et marqués par des effets ARCH, à cause du creux de janvier 2023. On les différencie, et les valeurs extrêmes, repérées par trois approches (z-score, intervalle interquartile, écart absolu), sont ramenées aux percentiles 1 % et 99 % par winsorisation, ce qui conserve toute la taille de l'échantillon. La série différenciée et traitée est stationnaire, homoscédastique, et révèle cette fois une saisonnalité de période 12, confirmée par les tests de Kruskal-Wallis, de Friedman, d'analyse de variance et de Bartlett.

### Choix du modèle univarié

Les ordres maximaux sont lus sur les corrélogrammes puis limités par la capacité de calcul, et 358 modèles sont estimés. Seuls 13 ont des résidus bruit blanc, et parmi eux les critères d'information désignent le modèle SARMA(1,0,0)(2,0,2)[12], dont les résidus passent les tests de Ljung-Box, de Jarque-Bera et de Shapiro-Wilk (le test ARCH est à la limite, avec une probabilité de 0,050). Le modèle est estimé sur janvier 2000 – décembre 2023, soit 288 observations, puis utilisé pour prévoir 2024 et 2025.

### Modèle multivarié

Trois séries en logarithme sont étudiées : l'IPC général, l'IPC alimentation et l'IPC transport. Elles sont non stationnaires en niveau et stationnaires en différence première, donc intégrées d'ordre un. Le test de Johansen, avec une constante dans la relation de cointégration, conduit à retenir deux relations de long terme, choix reconnu comme prudent. Les critères d'information et le test du rapport de vraisemblance désignent deux retards, soit un VECM d'ordre un. Le vecteur de cointégration est normalisé sur l'IPC général. Le modèle est validé par un test d'autocorrélation des résidus (portemanteau) et un test de moyenne nulle (T² de Hotelling), puis par la stabilité de ses racines. Enfin, les fonctions de réponse impulsionnelle décrivent la propagation d'un choc sur chacun des trois indices.

![Diagnostic des résidus du modèle SARMA](../../assets/images/econometrie-ipc-diagnostic.png)

## Résultats

En univarié, le modèle suit bien l'indice : sur les vingt-quatre mois de prévision, l'erreur relative moyenne en valeur absolue (MAPE) est de 1,08 %, l'erreur quadratique moyenne de 1,23 point d'indice et le R² de 0,31. Le modèle surestime légèrement en moyenne (+0,76 %) : l'erreur relative va de −1,34 % début 2024 à +2,34 % fin 2024. L'intervalle de prévision à 95 % s'élargit nettement avec l'horizon, ce qui rappelle que la prévision est un ordre de grandeur.

En multivarié, la relation de long terme principale s'écrit ECT = log(IPC) − 1,167 log(alimentation) + 0,496 log(transport) + constante. La force de rappel de l'IPC général est de −0,162 et elle est significative : l'indice général revient vers son équilibre, plus vite que l'alimentation (−0,036) et le transport (−0,033). Seule la première relation de cointégration est valide, la seconde ne l'étant pas. À court terme, presque aucun coefficient n'est significatif à 5 % : seul le retard propre du transport l'est (au seuil de 1 %). Les résidus du modèle ne sont pas autocorrélés (probabilités critiques de 0,14 à 0,9999), leur moyenne est nulle et toutes les racines sont de module inférieur à un, la plus grande valant 0,975. Les fonctions de réponse montrent qu'un choc sur l'alimentation se transmet à l'indice général de façon transitoire, alors qu'un choc sur le transport a un effet croissant et persistant sur l'indice général et sur l'alimentation. L'étude en conclut que la maîtrise de l'inflation passe d'abord par la stabilisation des coûts de transport.

![Fonctions de réponse impulsionnelle du VECM](../../assets/images/econometrie-ipc-irf.png)

## Limites

Le R² de 0,31 des prévisions est modeste : sur 2024 et 2025 la série est presque plate, et le modèle reproduit surtout l'ordre de grandeur. Le choc de janvier 2023 est traité par winsorisation, sans être expliqué par une variable. Les ordres maximaux de la grille sont bornés par la capacité de calcul. Dans la partie multivariée, le rang de cointégration retenu est prudent, la seconde relation n'est pas valide, une racine proche de un indique une forte persistance, et le système ne compte que trois indices, sans variables externes comme le prix du pétrole ou le taux de change. L'étude recommande d'ajouter ces variables et d'explorer des modèles qui suivent mieux les changements structurels.

## Références

- Bai, J. et Perron, P. (1998). Estimating and testing linear models with multiple structural changes. Econometrica, 66(1), 47-78.

- Chow, G. C. (1960). Tests of equality between sets of coefficients in two linear regressions. Econometrica, 28(3), 591-605.

- Johansen, S. (1991). Estimation and hypothesis testing of cointegration vectors in Gaussian vector autoregressive models. Econometrica, 59(6), 1551-1580.

- Zivot, E. et Andrews, D. W. K. (1992). Further evidence on the Great Crash, the oil-price shock, and the unit-root hypothesis. Journal of Business & Economic Statistics, 10(3), 251-270.

- Hamilton, J. D. (1994). Time Series Analysis. Princeton University Press.

- Brockwell, P. J. et Davis, R. A. (2002). Introduction to Time Series and Forecasting. Springer.

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/econometrie-series-ipc/
