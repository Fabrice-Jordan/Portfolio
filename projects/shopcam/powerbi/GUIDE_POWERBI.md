# Dashboard Power BI : ShopCam (guide pas à pas, environ 1 heure)

Prérequis : Power BI Desktop (Windows, gratuit sur le site de Microsoft). Sans MySQL sur votre machine, utilisez les CSV du dossier `donnees_csv/` (déjà exportés depuis l'entrepôt).

## 1. Importer les données
**Option A : depuis MySQL/MariaDB.** Accueil → Obtenir les données → Base de données MySQL → serveur `localhost`, base `dwh_shopcam`. Sélectionnez les 8 tables. (Le connecteur MySQL de Power BI demande d'installer MySQL Connector/NET.)

**Option B : depuis les CSV.** Obtenir les données → Dossier ou Texte/CSV → les 8 fichiers de `donnees_csv/`. Dans Power Query, pour chaque colonne décimale, faites Type de données → Utiliser les paramètres régionaux… → **Anglais (États-Unis)**, sinon le point décimal est mal lu. Les dates (`date_complete`, `date_inscription`) en type **Date**.

Renommez les tables : `Fact_Ventes`, `Fact_Livraisons`, `Dim_Temps`, `Dim_Client`, `Dim_Produit`, `Dim_Agence`, `Dim_Paiement`, `Dim_Transport`.

## 2. Modèle (vue Modèle)
Une flèche va toujours de la dimension (côté 1) vers le fait (côté *), filtre dans un seul sens.

| Table de faits | Colonne | Dimension | Colonne | Active |
|---|---|---|---|---|
| Fact_Ventes | date_cmd_sk | Dim_Temps | date_sk | oui |
| Fact_Ventes | id_client_sk | Dim_Client | id_client_sk | oui |
| Fact_Ventes | id_produit_sk | Dim_Produit | id_produit_sk | oui |
| Fact_Ventes | id_agence_sk | Dim_Agence | id_agence_sk | oui |
| Fact_Ventes | id_paiement_sk | Dim_Paiement | id_paiement_sk | oui |
| Fact_Livraisons | date_cmd_sk | Dim_Temps | date_sk | oui |
| Fact_Livraisons | date_livraison_sk | Dim_Temps | date_sk | **non** (rôle « livraison ») |
| Fact_Livraisons | id_client_sk | Dim_Client | id_client_sk | oui |
| Fact_Livraisons | id_agence_sk | Dim_Agence | id_agence_sk | oui |
| Fact_Livraisons | id_transport_sk | Dim_Transport | id_transport_sk | oui |

Points importants :
- Utilisez la clé de substitution `id_client_sk` (jamais `id_client_nk`) : c'est elle qui conserve l'historique SCD2. Un client passé de Standard à VIP garde ses anciens achats sous « Standard ».
- Sur `Dim_Temps`, clic droit → **Marquer comme table de dates** → colonne `date_complete`. Triez `nom_mois` par `mois`.
- Masquez les colonnes `*_sk` et `*_nk` dans la vue Rapport, pour ne garder que les attributs lisibles.

## 3. Mesures DAX
Créez une table vide « Mesures » (Accueil → Entrer des données) et ajoutez :

```dax
CA Net = SUM ( Fact_Ventes[montant_ca_net] )
CA Brut = SUM ( Fact_Ventes[montant_brut] )
Remises = SUM ( Fact_Ventes[remise] )
Marge Nette = SUM ( Fact_Ventes[marge_nette] )
Taux de Marge = DIVIDE ( [Marge Nette], [CA Net] )
Taux de Remise = DIVIDE ( [Remises], [CA Brut] )
Nb Commandes = DISTINCTCOUNT ( Fact_Ventes[id_cmd] )
Panier Moyen = DIVIDE ( [CA Net], [Nb Commandes] )

Délai Moyen (j) = AVERAGE ( Fact_Livraisons[delai_livraison_jours] )
Commandes Livrées = COUNT ( Fact_Livraisons[delai_livraison_jours] )
Commandes En Cours = COUNTROWS ( Fact_Livraisons ) - [Commandes Livrées]
Frais de Transport = SUM ( Fact_Livraisons[cout_livraison] )
Livrées en 3 jours ou moins =
DIVIDE (
    COUNTROWS ( FILTER ( Fact_Livraisons,
        NOT ISBLANK ( Fact_Livraisons[delai_livraison_jours] )
        && Fact_Livraisons[delai_livraison_jours] <= 3 ) ),
    [Commandes Livrées]
)

CA Net Mois Précédent =
CALCULATE ( [CA Net], DATEADD ( Dim_Temps[date_complete], -1, MONTH ) )
Évolution CA vs Mois Précédent =
DIVIDE ( [CA Net] - [CA Net Mois Précédent], [CA Net Mois Précédent] )
CA Net Cumulé = TOTALYTD ( [CA Net], Dim_Temps[date_complete] )
```
Le seuil de 3 jours est un choix de démonstration : ajustez-le à l'objectif de ShopCam. Mettez les formats : montants en nombre entier avec séparateur de milliers, taux en pourcentage à 1 décimale.

## 4. Pages du rapport (format 16:9)
**Page 1, Vue direction.** Reprenez la mise en page de `ShopCam_dashboard.html` : trois blocs aux en-têtes bleu marine (Performance commerciale), vert (Qualité logistique) et orange (Clients). Six cartes en haut : CA Net, Marge Nette, Taux de Marge, Délai Moyen (j), Commandes En Cours, Frais de Transport. En dessous : histogramme CA Net par mois (avec la marge en ligne), barres CA Net par agence, anneau CA Net par catégorie. À droite, un visuel « Q&R » ou une zone de texte avec les messages clés. Segments (filtres) en haut : Agence, Catégorie, Trimestre.

**Page 2, Ventes.** Matrice Catégorie > Produit avec CA Net, Remises, Marge Nette, Taux de Marge (mise en forme conditionnelle : barres de données sur la marge). Nuage de points Remise / Marge par produit. Tableau des 5 produits les plus rentables (filtre « N premiers »).

**Page 3, Logistique.** Barres Délai Moyen par transporteur, jauge Livrées en 3 jours ou moins, tableau des commandes non livrées (filtre `Commandes En Cours` > 0, colonnes id_cmd, agence, transporteur, statut), histogramme Frais de Transport par transporteur.

**Page 4, Clientèle.** Anneau CA Net par segment, colonnes empilées CA Net par mois et par segment, tableau Dim_Client avec `version` et `date_debut`/`date_fin` pour montrer l'historique SCD2 (par exemple le client 102 après le test de mutation).

## 5. Mise en forme « décideur »
- Thème : Affichage → Thèmes → Parcourir les thèmes → `ShopCam_theme.json`.
- Police Segoe UI, titres de visuels de 12 à 14 pt, fond de page gris très clair (#F3F6FB), visuels en cartes blanches à coins arrondis.
- Un seul message par visuel : titre explicite (« CA net par agence »), pas de légende inutile, étiquettes de données activées.
- Infobulles de page pour détailler au survol, signets pour naviguer entre pages (boutons en haut).
- Affichage → Mode mobile pour une version téléphone.

## 6. Partager
- Publier dans le service Power BI (compte professionnel ou scolaire requis) pour l'envoyer à un décideur.
- Évitez « Publier sur le web » : le rapport devient public. Pour le portfolio, prenez plutôt des captures d'écran des 4 pages, et mettez le fichier `.pbix` dans le dépôt GitHub.

## 7. Tests de cohérence
Avec les données du TP, vous devez retrouver : CA net **4 088 000**, marge nette **728 000**, taux de marge **17,8 %**, remises **151 000**, frais de transport **44 000**, délai moyen **2,5 jours** sur 11 commandes livrées, et **1** commande en cours (n° 1012).
