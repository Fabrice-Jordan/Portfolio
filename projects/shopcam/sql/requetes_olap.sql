-- ============================================================================
-- 3 REQUETES OLAP DE VALIDATION - DWH_ShopCam (phase 3 du devoir)
-- ============================================================================
USE dwh_shopcam;

-- ----------------------------------------------------------------------------
-- Q1 - Performance commerciale : CA net, remises et marge par agence et par
--      trimestre, avec sous-totaux (ROLLUP) par agence puis total general.
-- ----------------------------------------------------------------------------
SELECT COALESCE(a.nom_agence, 'TOUS')                       AS agence,
       COALESCE(CONCAT('T', t.trimestre), 'TOUS')           AS trimestre,
       SUM(f.montant_brut)                                  AS ca_brut,
       SUM(f.remise)                                        AS remises,
       SUM(f.montant_ca_net)                                AS ca_net,
       SUM(f.marge_nette)                                   AS marge_nette,
       ROUND(100 * SUM(f.marge_nette) / SUM(f.montant_ca_net), 1) AS taux_marge_pct
FROM fact_ventes f
JOIN dim_agence a ON a.id_agence_sk = f.id_agence_sk
JOIN dim_temps  t ON t.date_sk      = f.date_cmd_sk
GROUP BY a.nom_agence, t.trimestre WITH ROLLUP;

-- ----------------------------------------------------------------------------
-- Q2 - Qualite logistique : delai moyen, delai max, cout et commandes en cours
--      par transporteur (la commande 1012 non livree a un delai NULL :
--      AVG ignore les NULL, COUNT(*) - COUNT(delai) compte les commandes en cours).
-- ----------------------------------------------------------------------------
SELECT tr.transporteur,
       COUNT(*)                                   AS nb_commandes,
       COUNT(fl.delai_livraison_jours)            AS nb_livrees,
       COUNT(*) - COUNT(fl.delai_livraison_jours) AS nb_en_cours,
       ROUND(AVG(fl.delai_livraison_jours), 1)    AS delai_moyen_jours,
       MAX(fl.delai_livraison_jours)              AS delai_max_jours,
       SUM(fl.cout_livraison)                     AS cout_transport_total
FROM fact_livraisons fl
JOIN dim_transport tr ON tr.id_transport_sk = fl.id_transport_sk
GROUP BY tr.transporteur
ORDER BY delai_moyen_jours;

-- ----------------------------------------------------------------------------
-- Q3 - Evolution de la clientele (SCD2) : CA net par segment, en utilisant la
--      version du client valide A LA DATE DE LA COMMANDE (cle SK stockee dans
--      le fait). Apres le test de mutation (client 102 : Standard -> VIP),
--      les achats anterieurs restent rattaches a "Standard".
-- ----------------------------------------------------------------------------
SELECT c.segment,
       COUNT(DISTINCT f.id_cmd)  AS nb_commandes,
       SUM(f.montant_ca_net)     AS ca_net,
       SUM(f.marge_nette)        AS marge_nette
FROM fact_ventes f
JOIN dim_client c ON c.id_client_sk = f.id_client_sk
GROUP BY c.segment
ORDER BY ca_net DESC;
