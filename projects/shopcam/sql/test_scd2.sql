-- ============================================================================
-- TEST DE MUTATION SCD TYPE 2 : le client 102 passe de Standard a VIP
-- Ordre : (1) etat avant  (2) mutation source  (3) relancer TR_Dim_Client_SCD2.ktr
--         (4) etat apres  (5) controle : les ventes passees restent "Standard"
-- ============================================================================

-- (1) ETAT AVANT : 1 seule ligne pour le client 102
USE dwh_shopcam;
SELECT id_client_sk, id_client_nk, nom, segment, date_debut, date_fin, version, actif
FROM dim_client WHERE id_client_nk = 102 ORDER BY version;

-- (2) MUTATION dans la base source (a faire AVANT de relancer la transformation)
UPDATE erp_ventes_source.Clients SET segment = 'VIP' WHERE id_client = 102;

-- (3) >>> Dans Spoon : relancer transformations/TR_Dim_Client_SCD2.ktr <<<

-- (4) ETAT APRES : 2 lignes -> ancienne version fermee (actif = 0), nouvelle ouverte (actif = 1)
SELECT id_client_sk, id_client_nk, nom, segment, date_debut, date_fin, version, actif
FROM dim_client WHERE id_client_nk = 102 ORDER BY version;

-- (5) CONTROLE : les commandes 1002 et 1010 du client 102, deja chargees dans
--     fact_ventes, pointent toujours vers l'ancienne cle SK (segment Standard).
SELECT f.id_cmd, c.id_client_sk, c.segment, c.version, f.montant_ca_net
FROM fact_ventes f
JOIN dim_client c ON c.id_client_sk = f.id_client_sk
WHERE c.id_client_nk = 102;

-- (6) REMISE A ZERO (pour rejouer le test)
-- UPDATE erp_ventes_source.Clients SET segment = 'Standard' WHERE id_client = 102;
-- DELETE FROM dim_client WHERE id_client_nk = 102 AND version > 1;
-- UPDATE dim_client SET date_fin = '2199-12-31' WHERE id_client_nk = 102;
