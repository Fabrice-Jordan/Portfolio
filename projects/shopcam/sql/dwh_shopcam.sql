-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Hôte : 127.0.0.1
-- Généré le : jeu. 17 déc. 2026 à 09:33
-- Version du serveur : 10.11.16-MariaDB-log
-- Version de PHP : 8.5.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de données : `dwh_shopcam`
--
CREATE DATABASE IF NOT EXISTS `dwh_shopcam` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `dwh_shopcam`;

-- Permet de rejouer le script sans erreur
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS `fact_livraisons`, `fact_ventes`, `dim_agence`, `dim_client`,
  `dim_paiement`, `dim_produit`, `dim_temps`, `dim_transport`;
SET FOREIGN_KEY_CHECKS = 1;

-- --------------------------------------------------------

--
-- Structure de la table `dim_agence`
--

CREATE TABLE `dim_agence` (
  `id_agence_sk` int(11) NOT NULL,
  `id_agence_nk` int(11) NOT NULL,
  `nom_agence` varchar(60) NOT NULL,
  `type_canal` varchar(30) NOT NULL,
  `ville` varchar(60) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `dim_client`
--

CREATE TABLE `dim_client` (
  `id_client_sk` int(11) NOT NULL,
  `id_client_nk` int(11) NOT NULL DEFAULT 0,
  `nom` varchar(100) NOT NULL DEFAULT 'INCONNU',
  `ville` varchar(60) NOT NULL DEFAULT 'INCONNU',
  `quartier` varchar(60) NOT NULL DEFAULT 'INCONNU',
  `segment` varchar(30) NOT NULL DEFAULT 'INCONNU',
  `date_inscription` date NOT NULL DEFAULT '1900-01-01',
  `date_debut` datetime NOT NULL DEFAULT '1900-01-01 00:00:00',
  `date_fin` datetime DEFAULT NULL,
  `version` int(11) NOT NULL DEFAULT 1,
  `actif` tinyint(1) GENERATED ALWAYS AS (CASE WHEN `date_fin` IS NULL OR `date_fin` >= '2199-01-01' THEN 1 ELSE 0 END) VIRTUAL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `dim_paiement`
--

CREATE TABLE `dim_paiement` (
  `id_paiement_sk` int(11) NOT NULL,
  `mode_paiement` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `dim_produit`
--

CREATE TABLE `dim_produit` (
  `id_produit_sk` int(11) NOT NULL,
  `id_produit_nk` int(11) NOT NULL,
  `sku` varchar(40) NOT NULL,
  `libelle` varchar(150) NOT NULL,
  `categorie` varchar(60) NOT NULL,
  `sous_categorie` varchar(60) NOT NULL,
  `prix_achat_unitaire` decimal(12,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `dim_temps`
--

CREATE TABLE `dim_temps` (
  `date_sk` int(11) NOT NULL,
  `date_complete` date NOT NULL,
  `jour` tinyint(4) NOT NULL,
  `mois` tinyint(4) NOT NULL,
  `nom_mois` varchar(20) NOT NULL,
  `trimestre` tinyint(4) NOT NULL,
  `annee` smallint(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `dim_transport`
--

CREATE TABLE `dim_transport` (
  `id_transport_sk` int(11) NOT NULL,
  `transporteur` varchar(80) NOT NULL,
  `statut_livraison` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `fact_livraisons`
--

CREATE TABLE `fact_livraisons` (
  `id_livraison_sk` bigint(20) NOT NULL,
  `id_cmd` int(11) NOT NULL,
  `date_cmd_sk` int(11) NOT NULL,
  `date_livraison_sk` int(11) DEFAULT NULL,
  `id_client_sk` int(11) NOT NULL,
  `id_agence_sk` int(11) NOT NULL,
  `id_transport_sk` int(11) NOT NULL,
  `cout_livraison` decimal(12,2) NOT NULL DEFAULT 0.00,
  `delai_livraison_jours` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Structure de la table `fact_ventes`
--

CREATE TABLE `fact_ventes` (
  `id_vente_sk` bigint(20) NOT NULL,
  `id_cmd` int(11) NOT NULL,
  `id_prod_nk` int(11) NOT NULL,
  `date_cmd_sk` int(11) NOT NULL,
  `id_client_sk` int(11) NOT NULL,
  `id_agence_sk` int(11) NOT NULL,
  `id_paiement_sk` int(11) NOT NULL,
  `id_produit_sk` int(11) NOT NULL,
  `qte` int(11) NOT NULL,
  `prix_unitaire_vente` decimal(12,2) NOT NULL,
  `remise` decimal(12,2) NOT NULL DEFAULT 0.00,
  `montant_brut` decimal(14,2) NOT NULL,
  `montant_ca_net` decimal(14,2) NOT NULL,
  `cout_achat_total` decimal(14,2) NOT NULL,
  `marge_nette` decimal(14,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Index pour les tables déchargées
--

--
-- Index pour la table `dim_agence`
--
ALTER TABLE `dim_agence`
  ADD PRIMARY KEY (`id_agence_sk`),
  ADD UNIQUE KEY `id_agence_nk` (`id_agence_nk`);

--
-- Index pour la table `dim_client`
--
ALTER TABLE `dim_client`
  ADD PRIMARY KEY (`id_client_sk`),
  ADD KEY `idx_client_nk_dates` (`id_client_nk`,`date_debut`,`date_fin`);

--
-- Index pour la table `dim_paiement`
--
ALTER TABLE `dim_paiement`
  ADD PRIMARY KEY (`id_paiement_sk`),
  ADD UNIQUE KEY `mode_paiement` (`mode_paiement`);

--
-- Index pour la table `dim_produit`
--
ALTER TABLE `dim_produit`
  ADD PRIMARY KEY (`id_produit_sk`),
  ADD UNIQUE KEY `id_produit_nk` (`id_produit_nk`);

--
-- Index pour la table `dim_temps`
--
ALTER TABLE `dim_temps`
  ADD PRIMARY KEY (`date_sk`),
  ADD UNIQUE KEY `date_complete` (`date_complete`);

--
-- Index pour la table `dim_transport`
--
ALTER TABLE `dim_transport`
  ADD PRIMARY KEY (`id_transport_sk`),
  ADD UNIQUE KEY `uq_transport_statut` (`transporteur`,`statut_livraison`);

--
-- Index pour la table `fact_livraisons`
--
ALTER TABLE `fact_livraisons`
  ADD PRIMARY KEY (`id_livraison_sk`),
  ADD UNIQUE KEY `id_cmd` (`id_cmd`),
  ADD KEY `fk_fl_date_cmd` (`date_cmd_sk`),
  ADD KEY `fk_fl_date_liv` (`date_livraison_sk`),
  ADD KEY `fk_fl_client` (`id_client_sk`),
  ADD KEY `fk_fl_agence` (`id_agence_sk`),
  ADD KEY `fk_fl_transport` (`id_transport_sk`);

--
-- Index pour la table `fact_ventes`
--
ALTER TABLE `fact_ventes`
  ADD PRIMARY KEY (`id_vente_sk`),
  ADD UNIQUE KEY `uq_fact_ventes_ligne` (`id_cmd`,`id_prod_nk`),
  ADD KEY `fk_fv_temps` (`date_cmd_sk`),
  ADD KEY `fk_fv_client` (`id_client_sk`),
  ADD KEY `fk_fv_agence` (`id_agence_sk`),
  ADD KEY `fk_fv_paiement` (`id_paiement_sk`),
  ADD KEY `fk_fv_produit` (`id_produit_sk`);

--
-- AUTO_INCREMENT pour les tables déchargées
--

--
-- AUTO_INCREMENT pour la table `dim_agence`
--
ALTER TABLE `dim_agence`
  MODIFY `id_agence_sk` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `dim_client`
--
ALTER TABLE `dim_client`
  MODIFY `id_client_sk` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `dim_paiement`
--
ALTER TABLE `dim_paiement`
  MODIFY `id_paiement_sk` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `dim_produit`
--
ALTER TABLE `dim_produit`
  MODIFY `id_produit_sk` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `dim_transport`
--
ALTER TABLE `dim_transport`
  MODIFY `id_transport_sk` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `fact_livraisons`
--
ALTER TABLE `fact_livraisons`
  MODIFY `id_livraison_sk` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `fact_ventes`
--
ALTER TABLE `fact_ventes`
  MODIFY `id_vente_sk` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- Contraintes pour les tables déchargées
--

--
-- Contraintes pour la table `fact_livraisons`
--
ALTER TABLE `fact_livraisons`
  ADD CONSTRAINT `fk_fl_agence` FOREIGN KEY (`id_agence_sk`) REFERENCES `dim_agence` (`id_agence_sk`),
  ADD CONSTRAINT `fk_fl_client` FOREIGN KEY (`id_client_sk`) REFERENCES `dim_client` (`id_client_sk`),
  ADD CONSTRAINT `fk_fl_date_cmd` FOREIGN KEY (`date_cmd_sk`) REFERENCES `dim_temps` (`date_sk`),
  ADD CONSTRAINT `fk_fl_date_liv` FOREIGN KEY (`date_livraison_sk`) REFERENCES `dim_temps` (`date_sk`),
  ADD CONSTRAINT `fk_fl_transport` FOREIGN KEY (`id_transport_sk`) REFERENCES `dim_transport` (`id_transport_sk`);

--
-- Contraintes pour la table `fact_ventes`
--
ALTER TABLE `fact_ventes`
  ADD CONSTRAINT `fk_fv_agence` FOREIGN KEY (`id_agence_sk`) REFERENCES `dim_agence` (`id_agence_sk`),
  ADD CONSTRAINT `fk_fv_client` FOREIGN KEY (`id_client_sk`) REFERENCES `dim_client` (`id_client_sk`),
  ADD CONSTRAINT `fk_fv_paiement` FOREIGN KEY (`id_paiement_sk`) REFERENCES `dim_paiement` (`id_paiement_sk`),
  ADD CONSTRAINT `fk_fv_produit` FOREIGN KEY (`id_produit_sk`) REFERENCES `dim_produit` (`id_produit_sk`),
  ADD CONSTRAINT `fk_fv_temps` FOREIGN KEY (`date_cmd_sk`) REFERENCES `dim_temps` (`date_sk`);
--
-- Trigger de securite : Kettle (etape SCD2) peut envoyer des dates vides pour la 1re version
-- d'un client ; on les remplace par les bornes habituelles (1900-01-01 / 2199-12-31).
--
CREATE TRIGGER `trg_dim_client_bi` BEFORE INSERT ON `dim_client` FOR EACH ROW
  SET NEW.date_debut = COALESCE(NEW.date_debut, '1900-01-01 00:00:00'),
      NEW.date_fin   = COALESCE(NEW.date_fin,   '2199-12-31 00:00:00');
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
