-- ============================================================================
-- Chargement des TABLES DE FAITS (fact_ventes, fact_livraisons)
-- A executer APRES les 4 transformations Kettle (les dimensions doivent etre remplies).
-- Rejouable sans doublons. Sources : base erp_ventes_source + donnees de input/Logistique.csv
-- Hypothese : "remise" = remise totale de la ligne (montant en FCFA, pas par unite).
-- ============================================================================
USE dwh_shopcam;
SET NAMES utf8mb4;

-- ---------------------------------------------------------------- fact_ventes
INSERT INTO fact_ventes
  (id_cmd, id_prod_nk, date_cmd_sk, id_client_sk, id_agence_sk, id_paiement_sk, id_produit_sk,
   qte, prix_unitaire_vente, remise, montant_brut, montant_ca_net, cout_achat_total, marge_nette)
SELECT
  lc.id_cmd,
  lc.id_prod,
  t.date_sk,
  dc.id_client_sk,
  da.id_agence_sk,
  dp.id_paiement_sk,
  dpr.id_produit_sk,
  lc.qte,
  lc.prix_unitaire_vente,
  lc.remise,
  lc.qte * lc.prix_unitaire_vente,
  lc.qte * lc.prix_unitaire_vente - lc.remise,
  lc.qte * dpr.prix_achat_unitaire,
  (lc.qte * lc.prix_unitaire_vente - lc.remise) - lc.qte * dpr.prix_achat_unitaire
FROM erp_ventes_source.Lignes_Cmd lc
JOIN erp_ventes_source.Commandes c   ON c.id_cmd = lc.id_cmd
JOIN dim_temps    t   ON t.date_complete = c.date_cmd
JOIN dim_client   dc  ON dc.id_client_nk = c.id_client                 -- SCD2 : version valide a la date de commande
                     AND c.date_cmd >= dc.date_debut
                     AND c.date_cmd <  COALESCE(dc.date_fin, '2199-12-31')
JOIN dim_agence   da  ON da.id_agence_nk = c.id_agence
JOIN dim_paiement dp  ON dp.mode_paiement = TRIM(c.mode_paiement)
JOIN dim_produit  dpr ON dpr.id_produit_nk = lc.id_prod
ON DUPLICATE KEY UPDATE
  date_cmd_sk = VALUES(date_cmd_sk), id_client_sk = VALUES(id_client_sk), id_agence_sk = VALUES(id_agence_sk),
  id_paiement_sk = VALUES(id_paiement_sk), id_produit_sk = VALUES(id_produit_sk), qte = VALUES(qte),
  prix_unitaire_vente = VALUES(prix_unitaire_vente), remise = VALUES(remise), montant_brut = VALUES(montant_brut),
  montant_ca_net = VALUES(montant_ca_net), cout_achat_total = VALUES(cout_achat_total), marge_nette = VALUES(marge_nette);

-- ------------------------------------------------- fichier logistique (= Logistique.csv)
DROP TEMPORARY TABLE IF EXISTS tmp_logistique;
CREATE TEMPORARY TABLE tmp_logistique (
  id_cmd INT NOT NULL PRIMARY KEY,
  transporteur VARCHAR(80) NOT NULL,
  cout_livraison DECIMAL(12,2) NOT NULL,
  statut_livraison VARCHAR(50) NOT NULL
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
INSERT INTO tmp_logistique (id_cmd, transporteur, cout_livraison, statut_livraison) VALUES
  (1001, 'CamExpress', 3500, 'Livrée'),
  (1002, 'Yaoundé Coursier', 2000, 'Livrée'),
  (1003, 'Littoral Fret', 5000, 'Livrée'),
  (1004, 'Ouest Logistique', 4500, 'Livrée'),
  (1005, 'CamExpress', 2500, 'Livrée'),
  (1006, 'Littoral Fret', 4000, 'Livrée'),
  (1007, 'Yaoundé Coursier', 3000, 'Livrée'),
  (1008, 'CamExpress', 2500, 'Livrée'),
  (1009, 'Ouest Logistique', 4000, 'Livrée'),
  (1010, 'CamExpress', 3500, 'Livrée'),
  (1011, 'Littoral Fret', 6000, 'Livrée'),
  (1012, 'CamExpress', 3500, 'En transit');

-- ------------------------------------------------------------- fact_livraisons
INSERT INTO fact_livraisons
  (id_cmd, date_cmd_sk, date_livraison_sk, id_client_sk, id_agence_sk, id_transport_sk, cout_livraison, delai_livraison_jours)
SELECT
  c.id_cmd,
  tc.date_sk,
  tl.date_sk,                                   -- NULL si commande non livree
  dc.id_client_sk,
  da.id_agence_sk,
  dt.id_transport_sk,
  l.cout_livraison,
  DATEDIFF(c.date_livraison, c.date_cmd)        -- NULL si commande non livree
FROM erp_ventes_source.Commandes c
JOIN tmp_logistique l  ON l.id_cmd = c.id_cmd
JOIN dim_temps tc      ON tc.date_complete = c.date_cmd
LEFT JOIN dim_temps tl ON tl.date_complete = c.date_livraison
JOIN dim_client dc     ON dc.id_client_nk = c.id_client
                      AND c.date_cmd >= dc.date_debut
                      AND c.date_cmd <  COALESCE(dc.date_fin, '2199-12-31')
JOIN dim_agence da     ON da.id_agence_nk = c.id_agence
JOIN dim_transport dt  ON dt.transporteur = l.transporteur AND dt.statut_livraison = l.statut_livraison
ON DUPLICATE KEY UPDATE
  date_cmd_sk = VALUES(date_cmd_sk), date_livraison_sk = VALUES(date_livraison_sk), id_client_sk = VALUES(id_client_sk),
  id_agence_sk = VALUES(id_agence_sk), id_transport_sk = VALUES(id_transport_sk),
  cout_livraison = VALUES(cout_livraison), delai_livraison_jours = VALUES(delai_livraison_jours);

DROP TEMPORARY TABLE IF EXISTS tmp_logistique;
