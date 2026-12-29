# Recherche

[Retour au portfolio](README.md)

## Économie appliquée et économétrie

**Modéliser et prévoir l'indice des prix : SARMA puis VECM**  
Comment se comporte l'IPC sur vingt-six ans et ses composantes alimentation et transport l'entraînent-elles ? 312 observations mensuelles, ruptures de tendance (Bai-Perron et Chow), SARMA(1,0,0)(2,0,2)[12] choisi parmi 358 modèles, prévisions 2024-2025 (erreur relative de 1,08 %), puis VECM à deux relations de cointégration, réponses impulsionnelles : les chocs de transport ont un effet persistant. Limites : R² modeste des prévisions, trois indices seulement. [Voir le projet](projects/econometrie-series-ipc/)

**Crédit, inflation et croissance au Burkina Faso (1962-2025)**  
Un choc de crédit au secteur privé influence-t-il l'inflation et la croissance ? Quatre séries annuelles de la Banque mondiale, 62 observations. SVAR à identification récursive, estimé après tests de stationnarité et de cointégration, avec réponses impulsionnelles par bootstrap, treize variantes de robustesse. Les résultats sont conditionnels aux hypothèses d'identification : aucun effet significatif du crédit, un canal monétaire significatif sur les prix. Limites : données annuelles, système à quatre variables, faible puissance. [Voir le projet](projects/econometrie-svar-burkina/)

## Statistique appliquée

**OscarInsight : prévoir un nombre de prix à partir d'un comptage tronqué**  
Combien de statuettes remporte un film nommé, sachant qu'il en a gagné au moins une ? Données de 87 films obtenues par scraping. Poisson tronqué en zéro codé à la main, sélection de variables par bootstrap et test du rapport de vraisemblance corrigé de Holm, validation croisée répétée. Résultat : erreur de 0,44 statuette avec la prévision moyenne et de 0,39 avec la médiane, contre 0,53 pour la meilleure référence naïve (gain de 17 % et de 25 %) ; face à la forêt aléatoire, gain seulement probable. Limites : petit échantillon, biais de sélection. [Voir le projet](projects/oscarinsight/)

**Prix immobiliers en Silicon Valley**  
Quelle part du prix explique le quartier ? 1 064 annonces nettoyées, rapports de corrélation, encodage cible sans fuite, quatre modèles comparés. Erreur relative de l'ordre de 28 %. Limites : prix demandés, très peu d'annonces par code postal. [Voir le projet](projects/scraping-century21/)

## Data science et marketing science

**Thèmes et tonalité de l'actualité en ligne**  
Quels thèmes et quelle tonalité dans 209 012 articles du HuffPost (2012-2022) ? Deux chaînes de détection de thèmes (LDA et factorisation non négative), K = 10 choisi sur la cohérence, tonalité mesurée avec VADER. Résultat : montée des thèmes politiques et de la violence, dégradation de la tonalité entre 2012 et 2018. Limites : source unique, noms de thèmes attribués par l'analyste, lexique sans vérité terrain. [Voir le projet](projects/webmining-huffpost/)

**Entrepôt décisionnel pour le e-commerce**  
Comment suivre ventes, marges et livraisons sans perdre l'historique des segments de clients ? Constellation de deux faits, dimension à variation lente de type 2, ETL Pentaho, requêtes OLAP. Limites : données d'exercice, chargement complet non incrémental. [Voir le projet](projects/shopcam/)

## Recherche en cours

**Mémoire de fin de cycle**  
Mon mémoire de fin de cycle sera présenté ici, avec sa question, ses données et sa méthode, dès que son sujet sera arrêté.

