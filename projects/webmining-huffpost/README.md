# Cartographie des thématiques de l'actualité en ligne (web mining)

Projet de web mining n° 3, travail de groupe (Groupe 3), ISSEA, ISE 3, 2026.

## Question
Quels sont les grands sujets de l'actualité en ligne, quelle tonalité les accompagne, et comment évoluent-ils dans le temps ?

## Données
*News Category Dataset* v3 (Kaggle) : titres et résumés d'articles du HuffPost entre 2012 et 2022. Après nettoyage : **209 012 articles** et 33 rubriques (42 à l'origine ; 9 rubriques renommées par le site ont été fusionnées sur preuve : succession dans le temps et proximité du vocabulaire).

## Méthode
1. **Description et qualité** : chaînes vides, doublons, déséquilibres (92 % des articles avant 2018).
2. **Prétraitement** : fusion titre et résumé, nettoyage en cinq règles, mots vides adaptés au corpus, stemming du corpus complet et lemmatisation d'un échantillon stratifié de 25 % (marge d'erreur inférieure à 0,4 point, représentativité vérifiée par χ²).
3. **Détection des thèmes** : LDA et NMF, avec TF-IDF et comptages. Choix de **K = 10** au plateau de cohérence ; 5 thèmes confirmés par les deux approches.
4. **Sentiments** : VADER, par thème et par année, avec un solde d'opinion (% positifs moins % négatifs).

## Résultats principaux
- 10 thèmes bien séparés : cohérence C_v moyenne de 0,52 et silhouette de 0,50, contre -0,02 pour un découpage aléatoire.
- *Trump et Maison Blanche* passe de 2 % des articles en 2012 à 26 % en 2018 ; *Violences, police, discriminations* de 3 % à 17 %. La cuisine, la santé et la famille reculent après 2014.
- La part d'articles négatifs passe de 25 % (2012) à 47 % (2018) et 51 % (2019-2022), et la tonalité se dégrade dans les dix thèmes.

## Limites
Une seule source américaine ; peu d'articles après 2018 ; noms des thèmes attribués par l'analyste ; sentiment lexical sans vérité terrain.

## Contenu
| Fichier | Rôle |
|---|---|
| `Projet_G3_fusion.ipynb` | Notebook complet : données, prétraitement, thèmes, sentiments |
| `app_fusion.py` | Tableau de bord Streamlit « HuffPost Insight » |
| `dashboard/` | Résultats synthétiques (fiche des thèmes, métriques) |

Le corpus (24 Mo) et le modèle entraîné ne sont pas dans le dépôt : téléchargez le jeu de données sur Kaggle, exécutez le notebook, puis lancez `streamlit run app_fusion.py`.
