-- Controles a lancer apres le chargement (resultats attendus en commentaire)
USE dwh_shopcam;

SELECT 'dim_temps' AS table_dw, COUNT(*) AS nb_lignes FROM dim_temps          -- 365
UNION ALL SELECT 'dim_produit',   COUNT(*) FROM dim_produit                    -- 8
UNION ALL SELECT 'dim_agence',    COUNT(*) FROM dim_agence                     -- 4
UNION ALL SELECT 'dim_paiement',  COUNT(*) FROM dim_paiement                   -- 4
UNION ALL SELECT 'dim_transport', COUNT(*) FROM dim_transport                  -- 5
UNION ALL SELECT 'dim_client',    COUNT(*) FROM dim_client                     -- 8 clients (+1 ligne "inconnu" ajoutee par Kettle)
UNION ALL SELECT 'fact_ventes',   COUNT(*) FROM fact_ventes                    -- 17
UNION ALL SELECT 'fact_livraisons', COUNT(*) FROM fact_livraisons;             -- 12

-- CA net, marge et nombre de lignes par categorie
SELECT p.categorie, SUM(f.montant_ca_net) AS ca_net, SUM(f.marge_nette) AS marge_nette
FROM fact_ventes f JOIN dim_produit p ON p.id_produit_sk = f.id_produit_sk
GROUP BY p.categorie ORDER BY ca_net DESC;

-- Delai moyen de livraison par transporteur
SELECT t.transporteur, ROUND(AVG(f.delai_livraison_jours),1) AS delai_moyen_jours, SUM(f.cout_livraison) AS cout_total
FROM fact_livraisons f JOIN dim_transport t ON t.id_transport_sk = f.id_transport_sk
GROUP BY t.transporteur;
