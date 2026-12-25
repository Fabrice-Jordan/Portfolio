# Crédit, inflation et croissance au Burkina Faso : une étude SVAR (1962-2025)

*Projet d'économétrie avancée, travail de groupe de cinq élèves · ISSEA, ISE L5 · 2026-2027*

Un choc de crédit au secteur privé fait-il bouger l'inflation et la croissance au Burkina Faso ? Ce projet d'économétrie avancée va de la théorie des modèles à équations simultanées à une application sur soixante-quatre ans de données.

## Présentation

Ce projet de groupe d'économétrie avancée comprend une partie théorique sur les modèles à équations simultanées et une application empirique à l'économie du Burkina Faso, avec un modèle vectoriel autorégressif structurel (SVAR). Les programmes sont écrits en Python et en R, mais ils ne figurent pas encore dans le dépôt public ; le rapport complet de 46 pages n'y figure pas non plus, parce que sa page de garde est nominative. Programmes et rapport sont disponibles sur demande.

## Problématique

Un choc de crédit au secteur privé a-t-il un effet sur l'inflation et sur la croissance au Burkina Faso, et par quel canal ? La question suppose d'identifier des chocs structurels à partir de données annuelles, ce qui demande des hypothèses d'identification explicites.

## Littérature et hypothèses

La question prolonge la littérature sur le lien entre développement financier et croissance (King et Levine, 1993) et celle sur les canaux monétaires et du crédit dans les économies de l'union monétaire ouest-africaine. Les modèles vectoriels autorégressifs (Sims, 1980) et leurs versions structurelles fournissent le cadre d'analyse. Les hypothèses testées sont qu'un choc positif de crédit relève la production, qu'il relève les prix, que la monnaie est le canal nominal de l'inflation et que ces relations ont changé avec les réformes financières.

## Données et méthodologie

### Les données

Quatre séries annuelles de la Banque mondiale couvrent 1962-2025 : le PIB réel, l'indice des prix, le crédit au secteur privé en pourcentage du PIB et la masse monétaire M2, soit 62 observations utiles. Il a fallu construire les variables avant de les modéliser : le PIB réel est exprimé en FCFA constants de 2015 au taux de change fixe de 2015, et M2, fournie en ratio, est reconstruite en niveau, sa rupture de 2003, due à un changement de couverture statistique, étant raccordée.

### La partie théorique

Nous démontrons que les moindres carrés indirects, dans le cas juste identifié, et les doubles moindres carrés sont deux méthodes à variables instrumentales, dont les instruments sont les variables exogènes. Nous étudions ensuite l'identification d'un système dynamique à trois équations par les conditions d'ordre et de rang : les équations 1 et 2 sont juste identifiées, sous réserve que deux paramètres soient non nuls, alors que l'équation 3 est sous-identifiée, ce qui rend le système entier sous-identifié. Nous proposons des corrections fondées sur des exclusions justifiées économiquement.

### Diagnostic des séries

Les statistiques descriptives sont suivies d'une détection des valeurs atypiques (LOWESS) et d'une recherche de ruptures (tests de Chow et sup-F), qui conduit à retenir des indicatrices pour 1976, 1977, 1994 et à partir de 1995. Quatre tests de stationnarité (Dickey-Fuller augmenté, Phillips-Perron, KPSS et Zivot-Andrews, qui admet une rupture) classent les quatre séries en I(1). Le test de cointégration de Johansen ne trouve pas de relation de long terme, ce qui justifie un VAR en différences.

### Estimation et identification

Le VAR(1) est estimé par les moindres carrés ordinaires. Il est stable, avec un module maximal des racines de 0,372, ses résidus ne sont pas autocorrélés et la normalité multivariée n'est pas rejetée. Les chocs sont identifiés de façon récursive, dans l'ordre PIB, prix, crédit, monnaie, ce qui impose six restrictions et donne un modèle juste identifié, estimé par maximum de vraisemblance. Une variante sur-identifiée n'est pas rejetée par le test du rapport de vraisemblance (statistique de 3,37, p = 0,186). Cet ordre est une hypothèse d'identification : il suppose que le crédit réagit dans l'année aux chocs de production et de prix, mais pas l'inverse.

### Inférence et analyses dérivées

Les fonctions de réponse impulsionnelle sont assorties d'intervalles de confiance à 95 % obtenus par bootstrap (2 000 réplications). L'analyse comprend aussi la décomposition de la variance de l'erreur de prévision, la décomposition historique des chocs et un test de causalité de Granger.

### Vérifications de robustesse

Treize variantes testent la sensibilité des conclusions : crédit mesuré en volume plutôt qu'en ratio, projections locales de Jordà (2005), restrictions de signe à la manière d'Uhlig (2005), fenêtres glissantes de 35 ans, autre ordre des variables, VAR(2), sous-périodes, M2 en termes réels et restrictions de long terme de Blanchard et Quah (1989).

## Résultats

Ces résultats sont conditionnels aux hypothèses d'identification retenues et ne constituent pas une preuve de causalité. Sous ces hypothèses, un choc de crédit d'un écart-type, soit 1,49 point de PIB, n'a aucun effet significatif : ni sur le PIB (−0,03 % à dix ans, intervalle à 95 % de −0,66 à +0,61), ni sur les prix (−0,01 %, intervalle de −1,93 à +1,96), et il explique moins de 1 % de leur variance. Le test de Granger indique que le crédit semble suivre l'activité plus qu'il ne la précède.

Le seul canal nominal significatif est monétaire : un choc de +6,8 % sur la masse monétaire relève les prix de 2,4 % à long terme et explique environ 10 % de la variance de l'inflation. La décomposition historique attribue près de 90 % de l'inflation de 2022 à des chocs de prix, c'est-à-dire à l'offre alimentaire et importée. Le faible effet du crédit sur les prix, visible avant 2005, a disparu depuis. Les treize variantes de robustesse ne remettent pas en cause cette lecture.

## Limites

Les données sont annuelles, ce qui écrase les effets de moins d'un an. Le ratio crédit sur PIB est sensible à son dénominateur, d'où la variante en volume. Le taux directeur de la BCEAO et le taux de change sont absents du système à quatre variables, et la puissance des tests reste faible avec 62 observations. Surtout, l'identification récursive est une hypothèse : un autre ordre ou d'autres restrictions pourraient modifier l'interprétation structurelle, même si les variantes de robustesse vont dans le même sens.

## Références

- Sims, C. A. (1980). Macroeconomics and reality. Econometrica, 48(1), 1-48.

- Blanchard, O. J. et Quah, D. (1989). The dynamic effects of aggregate demand and supply disturbances. American Economic Review, 79(4), 655-673.

- Johansen, S. (1991). Estimation and hypothesis testing of cointegration vectors in Gaussian vector autoregressive models. Econometrica, 59(6), 1551-1580.

- Jordà, Ò. (2005). Estimation and inference of impulse responses by local projections. American Economic Review, 95(1), 161-182.

- Uhlig, H. (2005). What are the effects of monetary policy on output? Journal of Monetary Economics, 52(2), 381-419.

- Zivot, E. et Andrews, D. W. K. (1992). Further evidence on the Great Crash, the oil-price shock, and the unit-root hypothesis. Journal of Business & Economic Statistics, 10(3), 251-270.

- King, R. G. et Levine, R. (1993). Finance and growth: Schumpeter might be right. Quarterly Journal of Economics, 108(3), 717-737.

Code et fichiers : https://github.com/Fabrice-Jordan/Portfolio/tree/main/projects/econometrie-svar-burkina

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/econometrie-svar-burkina/
