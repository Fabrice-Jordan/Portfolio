# ShopCam : un entrepôt de données pour une entreprise de e-commerce

*Devoir de modélisation décisionnelle · ISSEA, ISE L5 · décembre 2026*

Comment donner à la direction d'une entreprise de e-commerce une vue fiable de ses ventes, de ses marges et de ses livraisons, sans perdre l'historique des clients qui changent de statut ? J'ai construit pour cela un entrepôt de données complet, de la modélisation au tableau de bord.

## Présentation

ShopCam est une entreprise fictive de vente de produits électroniques, présente dans trois agences (Yaoundé, Douala, Bafoussam) et sur le web. Le devoir consistait à bâtir, pour elle, un entrepôt de données décisionnel : partir d'une base de gestion des commandes, la transformer en un modèle dimensionnel, automatiser son chargement et restituer les résultats à un décideur. J'ai réalisé l'ensemble de la chaîne : la modélisation, les scripts SQL, les flux Pentaho, les requêtes de contrôle, le tableau de bord et le kit Power BI.

![Capture du tableau de bord ShopCam](../../assets/images/shopcam-dashboard.png)

## Problématique

La direction veut répondre à trois questions : combien l'entreprise gagne, une fois les remises déduites, et sur quels produits, agences et périodes ; si les délais de livraison sont tenus et ce que coûte le transport ; comment évoluent ses segments de clients, sachant qu'un client passé de « Standard » à « VIP » doit conserver l'historique de ses achats sous son ancien statut. La difficulté de fond est double : ne jamais compter deux fois une mesure, et ne pas réécrire le passé quand un attribut change.

## Données et méthodologie

### Les sources

La base de gestion (`erp_ventes_source`) compte quatre tables : clients, produits, commandes et lignes de commande. Les données d'exercice comprennent 8 clients, 8 produits, 12 commandes passées entre janvier et octobre 2026 et 17 lignes, avec quatre modes de paiement. Un fichier plat de logistique (`Logistique.csv`) donne, pour chaque commande, le transporteur, le coût de livraison et le statut. La commande 1012 n'est pas encore livrée, ce qui crée volontairement un cas particulier à traiter.

### Le modèle dimensionnel

J'ai suivi la démarche de Kimball : choisir le processus, fixer le grain, puis définir les dimensions et les mesures. Le résultat est une constellation de deux tables de faits qui partagent leurs dimensions. `fact_ventes` a pour grain la ligne de commande et porte quatre mesures calculées au chargement : le montant brut (quantité fois prix unitaire), le chiffre d'affaires net (montant brut moins la remise), le coût d'achat total et la marge nette. La remise est une remise totale sur la ligne, et non par unité, hypothèse que j'ai documentée. `fact_livraisons` a pour grain la commande entière et porte le coût de livraison et le délai en jours.

Six dimensions entourent ces faits : le temps, le produit, l'agence (avec son type de canal, physique ou en ligne), le mode de paiement, le transporteur et le client. La dimension temps joue deux rôles, date de commande et date de livraison. Toutes les dimensions portent une clé substitut auto-incrémentée distincte de la clé naturelle de la source. Les frais de transport sont portés par l'en-tête de la commande et non par ses lignes : les répartir sur `fact_ventes` les aurait comptés autant de fois qu'une commande a de lignes. Ils n'existent donc que dans `fact_livraisons`, où une commande n'apparaît qu'une fois.

### Garder l'historique des clients

Le client est une dimension à variation lente de type 2. Chaque version porte une date de début, une date de fin, un numéro de version et un indicateur d'activité calculé. Un déclencheur remplace les dates vides par des bornes extrêmes (1900 et 2199). Quand le segment, la ville ou le quartier change, une nouvelle ligne est créée, alors que le nom et la date d'inscription, qui ne reflètent pas un changement de situation, sont simplement corrigés sur toutes les versions. Au chargement des ventes, la clé du client est résolue à la date de la commande, si bien qu'une vente reste rattachée au statut qu'avait le client ce jour-là.

### Le chargement avec Pentaho Data Integration

Le chargement est automatisé par six transformations et un job maître. La transformation du temps génère les 365 jours de 2026 avec leur trimestre, leur nom de mois en français et une clé de forme AAAAMMJJ. Celle du produit nettoie les libellés et met à jour les attributs. Une troisième charge l'agence, le mode de paiement et le transporteur, en remplaçant les valeurs manquantes par « INCONNU ». La quatrième gère le client avec l'étape de recherche de dimension. Les deux dernières chargent les faits : calcul des mesures, résolution des clés par recherche, insertion ou mise à jour sur la clé naturelle, ce qui rend le chargement rejouable sans doublons.

Le job maître vérifie d'abord la présence du fichier de logistique, lance les quatre transformations de dimensions en parallèle, puis enchaîne les faits de ventes et de livraisons. Il journalise chaque succès et chaque échec dans un fichier. La commande non livrée n'est ni exclue ni perdue : elle est chargée avec une date de livraison nulle et tracée dans un fichier de rejets. Les paramètres de connexion sont externalisés et aucun mot de passe n'est stocké.

### Contrôles et restitution

Les contrôles combinent un comptage des lignes de chaque table (365 jours, 8 produits, 4 agences, 4 modes de paiement, 5 couples transporteur-statut, 9 clients avec la ligne « inconnu », 17 ventes et 12 livraisons), trois requêtes OLAP et un test de mutation. La première requête calcule le chiffre d'affaires, les remises, la marge et son taux par agence et par trimestre, avec `GROUP BY … WITH ROLLUP` pour obtenir les sous-totaux et le total. La deuxième mesure, par transporteur, le nombre de commandes livrées et en cours, le délai moyen et maximal, et le coût. La troisième compare les segments de clients. Le test de mutation passe le client 102 de Standard à VIP dans la source, relance le flux et vérifie que deux versions coexistent et que ses anciennes commandes pointent toujours vers l'ancienne.

La restitution prend deux formes : un tableau de bord HTML autonome, sans bibliothèque externe, avec des filtres par année, agence, segment et objectif de délai, et un kit Power BI qui décrit le modèle de dix relations, quinze mesures DAX, quatre pages et un thème de couleurs.

## Résultats

Sur les données d'exercice, le chiffre d'affaires brut est de 4 239 000 FCFA pour 151 000 FCFA de remises, soit 4 088 000 FCFA de chiffre d'affaires net, un coût d'achat de 3 360 000 FCFA et une marge nette de 728 000 FCFA, soit 17,8 % du chiffre d'affaires net. Douala réalise 1 823 000 FCFA, devant le web (935 000), Yaoundé (925 000) et Bafoussam (405 000). Les clients VIP pèsent 2 938 000 FCFA contre 1 150 000 pour les clients Standard. Le délai moyen de livraison est de 2,5 jours sur les 11 commandes livrées, et les frais de transport s'élèvent à 44 000 FCFA.

Les 17 lignes de vente sont regroupées en 12 commandes (d'où un panier moyen de 340 667 FCFA, soit 4 088 000 divisé par 12) ; 11 de ces commandes sont livrées et la douzième est encore en transit. Les 8 clients actifs sont ceux qui ont commandé au cours de la période. Plus que ces montants, qui sont des données d'exercice, le résultat est l'entrepôt lui-même : un modèle sans double comptage, un historique des clients préservé, un chargement rejouable et vérifié.

## Limites

Les données sont synthétiques et très peu nombreuses : aucune conclusion statistique n'en découle, et le tableau de bord l'annonce comme « données d'exercice ». La dimension temps ne couvre que 2026, le chargement est complet à chaque exécution et non incrémental, et le chiffre d'affaires est reconnu à la commande, y compris pour la commande encore en transit. La rejouabilité complète demande le pilote JDBC de MySQL, qui n'est pas fourni ; un export SQL prêt à l'emploi évite toutefois de passer par Pentaho.

## Références

- Kimball, R. et Ross, M. (2013). The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling (3e éd.). Wiley.

[Ouvrir le tableau de bord interactif](dashboard/)

Code et fichiers : https://github.com/Fabrice-Jordan/Portfolio/tree/main/projects/shopcam

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/shopcam/
