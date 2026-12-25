# Cartographier les thèmes de l'actualité en ligne : le web mining du HuffPost

*Projet de web mining n° 3, travail de groupe (Groupe 3) · ISSEA, ISE L5 · 2026*

Quels sont les grands sujets de l'actualité en ligne, quelle tonalité les accompagne, et comment évoluent-ils dans le temps ? Notre groupe a mis un corpus de plus de 200 000 articles à l'épreuve de la détection de thèmes et de l'analyse de sentiments.

## Présentation

Ce projet de fouille de textes porte sur les titres et résumés d'articles du HuffPost entre 2012 et 2022. Il compare deux méthodes de détection de thèmes, mesure la tonalité des articles et suit l'évolution des thèmes dans le temps, puis restitue le tout dans une application Streamlit, « HuffPost Insight ». Le projet est un travail de groupe ; le dépôt contient le notebook complet et l'application.

## Problématique

Comment dégager, dans un corpus volumineux et déséquilibré, des thèmes interprétables et stables, comment mesurer leur tonalité, et que disent leurs évolutions de l'actualité publiée sur dix ans ? Il faut aussi savoir quelle confiance accorder à des thèmes que l'on nomme soi-même.

## Littérature et hypothèses

La détection de thèmes s'appuie sur l'allocation de Dirichlet latente (Blei, Ng et Jordan, 2003) et sur la factorisation en matrices non négatives (Lee et Seung, 1999) ; la qualité des thèmes se juge par la cohérence (Röder, Both et Hinneburg, 2015) ; la tonalité est mesurée avec le lexique VADER (Hutto et Gilbert, 2014). Les hypothèses sont que deux méthodes différentes retrouvent en partie les mêmes thèmes, que le poids de certains thèmes suit l'actualité politique, et que la tonalité d'ensemble se dégrade quand les thèmes de violence et de politique gagnent du poids.

## Données et méthodologie

### Le corpus

Le News Category Dataset (Misra, 2022) compte 209 527 articles avec le lien, le titre, la rubrique, le résumé, les auteurs et la date. Six titres vides et 509 doublons (sur le lien, puis sur le couple titre et résumé) sont supprimés, ce qui laisse 209 012 articles. Les rubriques passent de 42 à 33 : neuf rubriques renommées par le site sont fusionnées si deux preuves concordent, à savoir des périodes d'activité qui se relaient et un voisinage de vocabulaire mesuré par la similarité cosinus des profils TF-IDF. Le corpus est très déséquilibré : 91,8 % des articles datent de 2012-2017 ; les périodes d'analyse sont donc 2012 à 2018, puis 2019-2022 regroupées.

### Préparation du texte

Le texte analysé est le titre suivi du résumé. Il est mis en minuscules, débarrassé des adresses web et des possessifs, réduit aux lettres, puis les mots vides sont retirés : 198 de NLTK, 59 génériques et 17 éditoriaux, soit 274, avec écartement des mots de moins de trois lettres. Deux normalisations sont comparées : le stemming de Porter, appliqué à tout le corpus (de 85 521 mots distincts à 59 838 racines), et la lemmatisation WordNet, plus coûteuse, appliquée à un échantillon stratifié de 25 % dans chaque croisement rubrique par période, soit 52 236 articles. La marge d'erreur maximale de cet échantillon est de 0,37 point.

### Deux chaînes de détection de thèmes

La première chaîne compte les mots sur les racines (vocabulaire de 14 796 termes, fréquence minimale de 10 documents, maximale de 30 %) et ajuste une LDA en ligne sur le corpus complet. La seconde calcule un TF-IDF sur les lemmes de l'échantillon (avec pondération sous-linéaire) et ajuste une factorisation non négative avec la divergence de Kullback-Leibler. Le nombre de thèmes est choisi sur la cohérence C_v de la factorisation pour K de 6 à 14 : 0,512, 0,474, 0,524, 0,525 et 0,522 ; on retient K = 10, le plus petit nombre qui atteint le plateau sans thème fourre-tout. Les deux chaînes sont ensuite rapprochées par l'algorithme hongrois sur le tableau croisé des thèmes dominants. Les noms des thèmes viennent de listes de mots ancres rédigées à l'avance, alignées sur les thèmes trouvés.

### Tonalité et évolution

VADER note le texte brut de chaque article : positif au-delà de 0,05, négatif en deçà de −0,05, neutre sinon. Le solde d'opinion, pourcentage de positifs moins pourcentage de négatifs, est calculé par thème et par période, de même que le poids de chaque thème.

## Résultats

Les thèmes sont de bonne qualité : cohérence C_v moyenne de 0,52 (de 0,65 pour le thème Trump à 0,36 pour Société), diversité des mots de 0,96, similarité moyenne entre thèmes de 0,07, silhouette de 0,50 contre −0,02 pour un découpage aléatoire. L'accord entre la LDA et la factorisation est de 41 % ; cinq thèmes sont confirmés par les deux méthodes : célébrités (72 %), Trump (68 %), famille (63 %), santé (45 %) et cuisine (36 %).

Le poids du thème Trump et Maison Blanche passe de 1,8 % des articles en 2012 à 26 % en 2018, celui des violences, de la police et des discriminations de 2,9 % à 16,9 %, alors que celui de la cuisine tombe de 17,6 % à 1,9 %. La tonalité suit le mouvement : 50,2 % des articles sont positifs, 34,0 % négatifs et 15,8 % neutres, mais la part des négatifs passe de 25,3 % en 2012 à 46,5 % en 2018 et à 50,9 % en 2019-2022. Le solde du thème des violences passe de −34 à −59 puis −62 ; celui de la cuisine de +53 à +17.

Lecture du graphique : parmi les dix thèmes, aucun ne domine fortement, le plus important (célébrités, mode et mariages) pesant 13 % de l'échantillon. La part d'articles positifs passe de 61 % en 2012 à 37 % en 2019-2022 et celle des négatifs de 25 % à 51 %. Ces résultats décrivent le corpus étudié, issu d'un site américain, et non l'actualité en général ni l'opinion publique ; la période 2019-2022 repose sur beaucoup moins d'articles.

L'application propose six pages : vue d'ensemble, thème à la loupe, sentiments par thème, qualité des thèmes, exploration des articles avec recherche de mot et analyse d'un texte saisi, qui est nettoyé, lemmatisé et projeté sur les thèmes puis noté par VADER.

![Poids des thèmes et tonalité par période](../../assets/images/huffpost-themes-tonalite.png)

## Limites

Le corpus vient d'une seule source américaine et compte peu d'articles après 2018. Les noms des thèmes sont attribués par l'analyste, et la silhouette, calculée sur les mêmes poids qui définissent les thèmes, mesure la netteté des affectations plutôt qu'une validité externe. VADER est un lexique sans vérité terrain pour le valider. Les deux chaînes diffèrent par plusieurs choix à la fois (vectorisation, normalisation, modèle, population), si bien que leurs écarts ne s'attribuent pas à un seul facteur. La dégradation de la tonalité vaut pour la période 2012-2018 ; en 2019-2022, la famille, la cuisine et les célébrités remontent.

Le corpus préparé (24 Mo) et le modèle entraîné ne sont pas dans le dépôt : il faut télécharger le jeu de données sur Kaggle et exécuter le notebook pour les produire avant de lancer l'application.

## Références

- Blei, D. M., Ng, A. Y. et Jordan, M. I. (2003). Latent Dirichlet allocation. Journal of Machine Learning Research, 3, 993-1022.

- Lee, D. D. et Seung, H. S. (1999). Learning the parts of objects by non-negative matrix factorization. Nature, 401, 788-791.

- Hutto, C. J. et Gilbert, E. (2014). VADER: a parsimonious rule-based model for sentiment analysis of social media text. Proceedings of ICWSM.

- Röder, M., Both, A. et Hinneburg, A. (2015). Exploring the space of topic coherence measures. Proceedings of WSDM.

- Misra, R. (2022). News Category Dataset. arXiv:2209.11429.

Code et fichiers : https://github.com/Fabrice-Jordan/Portfolio/tree/main/projects/webmining-huffpost

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/webmining-huffpost/
