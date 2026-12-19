# Effet du crédit au secteur privé sur l'inflation et la croissance au Burkina Faso

Projet d'économétrie avancée (modèles à équations simultanées), travail de groupe, ISSEA, ISE 3, année 2026-2027.

## Partie I : exercices théoriques
1. **MCI et DMC sont des méthodes à variables instrumentales.** Démonstration que les moindres carrés indirects (cas juste identifié) correspondent à l'estimateur à variables instrumentales avec comme instruments toutes les exogènes, et que les doubles moindres carrés coïncident avec l'estimateur à variables instrumentales dont les instruments sont les exogènes.
2. **Identification d'un système dynamique à trois équations**, par les conditions d'ordre et de rang. Les équations 1 et 2 sont juste identifiées (sous réserve de b ≠ 0 et a ≠ 0), l'équation 3 est sous-identifiée : le système l'est donc aussi. Des pistes de correction sont proposées (exclusions justifiées économiquement).

## Partie II : application empirique (SVAR)
**Question.** Quel est l'effet d'un choc de crédit au secteur privé sur l'inflation et la croissance ?

**Données.** Quatre séries annuelles de la Banque mondiale, 1962-2025 (64 années, 62 observations utiles) : PIB réel, indice des prix, crédit au secteur privé (en % du PIB) et masse monétaire M2. Le PIB réel est converti en FCFA constants de 2015 au taux fixe de 2015. M2, fournie en ratio, est reconstruite en niveau, et sa rupture de 2003, due à un changement de couverture statistique, est raccordée.

**Démarche.**
1. Statistiques descriptives, graphiques, valeurs atypiques (LOWESS) et ruptures (Chow, sup-F) ; indicatrices retenues pour 1976, 1977, 1994 et à partir de 1995.
2. Stationnarité (ADF, Phillips-Perron, KPSS, Zivot-Andrews) : les quatre séries sont I(1).
3. Cointégration de Johansen : pas de relation de long terme, donc un VAR en différences.
4. VAR(1) estimé par MCO, validé : stable (module maximal des racines 0,372), résidus sans autocorrélation, normalité multivariée non rejetée.
5. Identification structurelle récursive (PIB, prix, crédit, monnaie), 6 restrictions, modèle juste identifié, estimé par maximum de vraisemblance. Variante sur-identifiée : test du rapport de vraisemblance non rejeté (LR = 3,37, p = 0,186).
6. Causalité de Granger, fonctions de réponse impulsionnelle (bootstrap à 2 000 réplications) et décomposition de la variance.
7. Approfondissements : décomposition historique (inflation de 2022), crédit en volume, projections locales de Jordà, restrictions de signe (Uhlig), fenêtres glissantes de 35 ans.
8. Robustesse : 13 variantes (ordre des variables, VAR(2), sous-périodes, M2 réel, long terme de Blanchard-Quah...).

## Résultats
- Un choc de crédit d'un écart-type (+1,49 point de PIB) n'a **aucun effet significatif** sur le PIB (−0,03 % à 10 ans, intervalle à 95 % de −0,66 à +0,61) ni sur les prix (−0,01 %, intervalle de −1,93 à +1,96), et explique **moins de 1 %** de leur variance.
- Le crédit suit l'activité plus qu'il ne la précède.
- Un choc monétaire de +6,8 % relève les prix de 2,4 % à long terme : c'est le seul canal nominal significatif (environ 10 % de la variance de l'inflation).
- L'inflation de 2022 s'explique à près de 90 % par des chocs de prix (offre alimentaire et importée).
- Le faible effet du crédit sur les prix observé avant 2005 a disparu depuis.

## Limites
Données annuelles, qui écrasent les effets de moins d'un an ; ratio crédit/PIB sensible au dénominateur (d'où la variante en volume) ; taux directeur de la BCEAO et taux de change absents du système à quatre variables ; faible puissance des tests avec 62 observations.

## Rapport complet
Le rapport (46 pages) n'est pas publié ici car sa page de garde est nominative. Il est disponible sur demande.
