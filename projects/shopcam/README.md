# ShopCam : entrepôt de données e-commerce

Devoir de modélisation décisionnelle, ISSEA, décembre 2026.

## Problème
ShopCam vend des produits électroniques dans trois agences (Yaoundé, Douala, Bafoussam) et sur le web. La direction veut analyser :
1. le chiffre d'affaires, les remises et la marge nette ;
2. le respect des délais de livraison et les frais de transport ;
3. l'évolution des segments clients, avec l'historique des achats sous l'ancien statut (Standard → VIP).

## Modèle
Constellation de deux tables de faits :

| Table de faits | Grain | Mesures |
|---|---|---|
| `fact_ventes` | une ligne de commande | quantité, montant brut, remise, CA net, coût d'achat, marge nette |
| `fact_livraisons` | une commande | coût de livraison, délai en jours |

Dimensions : `dim_temps` (deux rôles : commande et livraison), `dim_client` (**SCD Type 2**), `dim_produit`, `dim_agence`, `dim_paiement`, `dim_transport`.

**Piège évité :** les frais de transport sont portés par l'en-tête de commande. Ils sont donc dans `fact_livraisons` et jamais répartis sur les lignes de `fact_ventes`, ce qui évite de les compter plusieurs fois.

## ETL Pentaho
- 4 transformations de dimensions, dont `TR_Dim_Client_SCD2.ktr` (Dimension lookup/update).
- `TR_Fact_Ventes.ktr` et `TR_Fact_Livraisons.ktr` : mesures calculées, clés résolues, client retrouvé à la date de commande.
- `JOB_Chargement_DWH_ShopCam.kjb` : vérification du CSV, dimensions en parallèle, faits en séquence, journal de succès ou d'échec.
- La commande 1012, non livrée, est conservée avec une clé de date NULL et tracée dans `rejets/`.

## SQL
- `sql/dwh_shopcam.sql` : DDL avec contraintes.
- `sql/requetes_olap.sql` : 3 requêtes de validation (ROLLUP par agence et trimestre, délais par transporteur, CA par segment client).
- `sql/test_scd2.sql` : test de mutation du client 102.

## Tableau de bord
- `dashboard/index.html` : tableau de bord interactif pour le décideur (filtres par agence, catégorie, segment et trimestre), construit sur les données de l'entrepôt. Il s'ouvre dans un navigateur.
- `powerbi/` : kit pour le reproduire dans Power BI (modèle, mesures DAX, mise en page, thème, CSV de l'entrepôt).

## Reproduire
Voir `LISEZMOI.txt` : créer les bases `ERP_Ventes` et `DWH_ShopCam`, configurer les connexions `CNX_ERP_SOURCE` et `CNX_DWH_CIBLE` dans Spoon, puis exécuter le job maître.

## Résultats de contrôle
CA net total de 4 088 000 FCFA, marge nette de 728 000 FCFA.
