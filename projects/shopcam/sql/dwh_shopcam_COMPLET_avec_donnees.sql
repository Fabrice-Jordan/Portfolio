-- MariaDB dump 10.19  Distrib 10.11.14-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: dwh_shopcam
-- ------------------------------------------------------
-- Server version	10.11.14-MariaDB-0ubuntu0.24.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `dwh_shopcam`
--

/*!40000 DROP DATABASE IF EXISTS `dwh_shopcam`*/;

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `dwh_shopcam` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `dwh_shopcam`;

--
-- Table structure for table `dim_agence`
--

DROP TABLE IF EXISTS `dim_agence`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_agence` (
  `id_agence_sk` int(11) NOT NULL AUTO_INCREMENT,
  `id_agence_nk` int(11) NOT NULL,
  `nom_agence` varchar(60) NOT NULL,
  `type_canal` varchar(30) NOT NULL,
  `ville` varchar(60) NOT NULL,
  PRIMARY KEY (`id_agence_sk`),
  UNIQUE KEY `id_agence_nk` (`id_agence_nk`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_agence`
--

LOCK TABLES `dim_agence` WRITE;
/*!40000 ALTER TABLE `dim_agence` DISABLE KEYS */;
INSERT INTO `dim_agence` VALUES
(1,1,'Agence Yaoundé','Physique','Yaoundé'),
(2,2,'Agence Douala','Physique','Douala'),
(3,3,'Agence Bafoussam','Physique','Bafoussam'),
(4,4,'Site web','En ligne','En ligne');
/*!40000 ALTER TABLE `dim_agence` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dim_client`
--

DROP TABLE IF EXISTS `dim_client`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_client` (
  `id_client_sk` int(11) NOT NULL AUTO_INCREMENT,
  `id_client_nk` int(11) NOT NULL DEFAULT 0,
  `nom` varchar(100) NOT NULL DEFAULT 'INCONNU',
  `ville` varchar(60) NOT NULL DEFAULT 'INCONNU',
  `quartier` varchar(60) NOT NULL DEFAULT 'INCONNU',
  `segment` varchar(30) NOT NULL DEFAULT 'INCONNU',
  `date_inscription` date NOT NULL DEFAULT '1900-01-01',
  `date_debut` datetime NOT NULL DEFAULT '1900-01-01 00:00:00',
  `date_fin` datetime DEFAULT NULL,
  `version` int(11) NOT NULL DEFAULT 1,
  `actif` tinyint(1) GENERATED ALWAYS AS (case when `date_fin` is null or `date_fin` >= '2199-01-01' then 1 else 0 end) VIRTUAL,
  PRIMARY KEY (`id_client_sk`),
  KEY `idx_client_nk_dates` (`id_client_nk`,`date_debut`,`date_fin`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_client`
--

LOCK TABLES `dim_client` WRITE;
/*!40000 ALTER TABLE `dim_client` DISABLE KEYS */;
INSERT INTO `dim_client` VALUES
(1,0,'INCONNU','INCONNU','INCONNU','INCONNU','1900-01-01','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(2,101,'Kamga Jean-Paul','Yaoundé','Bastos','VIP','2025-02-10','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(3,102,'Ngono Mireille','Yaoundé','Ngoa-Ekellé','Standard','2025-05-18','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(4,103,'Tchouameni Boris','Douala','Bonapriso','VIP','2025-01-12','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(5,104,'Fotsing Clarisse','Bafoussam','Tamdja','Standard','2025-08-03','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(6,105,'Mbarga Alain','Yaoundé','Mvan','Standard','2025-11-20','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(7,106,'Ndjock Estelle','Douala','Akwa','VIP','2025-03-25','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(8,107,'Abega Rodrigue','Yaoundé','Biyem-Assi','Standard','2026-01-14','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1),
(9,108,'Kouam Sandrine','Bafoussam','Djeleng','Standard','2026-02-02','1900-01-01 00:00:00','2199-12-31 00:00:00',1,1);
/*!40000 ALTER TABLE `dim_client` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_dim_client_bi` BEFORE INSERT ON `dim_client` FOR EACH ROW
  SET NEW.date_debut = COALESCE(NEW.date_debut, '1900-01-01 00:00:00'),
      NEW.date_fin   = COALESCE(NEW.date_fin,   '2199-12-31 00:00:00') */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `dim_paiement`
--

DROP TABLE IF EXISTS `dim_paiement`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_paiement` (
  `id_paiement_sk` int(11) NOT NULL AUTO_INCREMENT,
  `mode_paiement` varchar(50) NOT NULL,
  PRIMARY KEY (`id_paiement_sk`),
  UNIQUE KEY `mode_paiement` (`mode_paiement`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_paiement`
--

LOCK TABLES `dim_paiement` WRITE;
/*!40000 ALTER TABLE `dim_paiement` DISABLE KEYS */;
INSERT INTO `dim_paiement` VALUES
(1,'Carte Bancaire'),
(4,'Espèces'),
(2,'Mobile Money'),
(3,'Virement');
/*!40000 ALTER TABLE `dim_paiement` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dim_produit`
--

DROP TABLE IF EXISTS `dim_produit`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_produit` (
  `id_produit_sk` int(11) NOT NULL AUTO_INCREMENT,
  `id_produit_nk` int(11) NOT NULL,
  `sku` varchar(40) NOT NULL,
  `libelle` varchar(150) NOT NULL,
  `categorie` varchar(60) NOT NULL,
  `sous_categorie` varchar(60) NOT NULL,
  `prix_achat_unitaire` decimal(12,2) NOT NULL,
  PRIMARY KEY (`id_produit_sk`),
  UNIQUE KEY `id_produit_nk` (`id_produit_nk`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_produit`
--

LOCK TABLES `dim_produit` WRITE;
/*!40000 ALTER TABLE `dim_produit` DISABLE KEYS */;
INSERT INTO `dim_produit` VALUES
(1,1,'ELC-TV-001','Téléviseur Smart LED 55 pouces','ÉLECTRONIQUE','TÉLÉVISION',210000.00),
(2,2,'ELC-SM-002','Smartphone Galaxy A55 128Go','ÉLECTRONIQUE','TÉLÉPHONIE',165000.00),
(3,3,'ELC-PC-003','Ordinateur Portable ProBook 15','INFORMATIQUE','PC PORTABLES',320000.00),
(4,4,'ELC-AC-004','Écouteurs Sans Fil Bluetooth','ÉLECTRONIQUE','AUDIO',15000.00),
(5,5,'ELM-FR-005','Réfrigérateur Combiné 300L','ÉLECTROMÉNAGER','FROID',240000.00),
(6,6,'ELM-CL-006','Climatiseur Split 1.5 CV','ÉLECTROMÉNAGER','CLIMATISATION',185000.00),
(7,7,'ELM-CU-007','Micro-ondes Digital 25L','ÉLECTROMÉNAGER','CUISSON',45000.00),
(8,8,'INF-IM-008','Imprimante Multifonction Wi-Fi','INFORMATIQUE','PÉRIPHÉRIQUES',75000.00);
/*!40000 ALTER TABLE `dim_produit` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dim_temps`
--

DROP TABLE IF EXISTS `dim_temps`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_temps` (
  `date_sk` int(11) NOT NULL,
  `date_complete` date NOT NULL,
  `jour` tinyint(4) NOT NULL,
  `mois` tinyint(4) NOT NULL,
  `nom_mois` varchar(20) NOT NULL,
  `trimestre` tinyint(4) NOT NULL,
  `annee` smallint(6) NOT NULL,
  PRIMARY KEY (`date_sk`),
  UNIQUE KEY `date_complete` (`date_complete`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_temps`
--

LOCK TABLES `dim_temps` WRITE;
/*!40000 ALTER TABLE `dim_temps` DISABLE KEYS */;
INSERT INTO `dim_temps` VALUES
(20260101,'2026-01-01',1,1,'Janvier',1,2026),
(20260102,'2026-01-02',2,1,'Janvier',1,2026),
(20260103,'2026-01-03',3,1,'Janvier',1,2026),
(20260104,'2026-01-04',4,1,'Janvier',1,2026),
(20260105,'2026-01-05',5,1,'Janvier',1,2026),
(20260106,'2026-01-06',6,1,'Janvier',1,2026),
(20260107,'2026-01-07',7,1,'Janvier',1,2026),
(20260108,'2026-01-08',8,1,'Janvier',1,2026),
(20260109,'2026-01-09',9,1,'Janvier',1,2026),
(20260110,'2026-01-10',10,1,'Janvier',1,2026),
(20260111,'2026-01-11',11,1,'Janvier',1,2026),
(20260112,'2026-01-12',12,1,'Janvier',1,2026),
(20260113,'2026-01-13',13,1,'Janvier',1,2026),
(20260114,'2026-01-14',14,1,'Janvier',1,2026),
(20260115,'2026-01-15',15,1,'Janvier',1,2026),
(20260116,'2026-01-16',16,1,'Janvier',1,2026),
(20260117,'2026-01-17',17,1,'Janvier',1,2026),
(20260118,'2026-01-18',18,1,'Janvier',1,2026),
(20260119,'2026-01-19',19,1,'Janvier',1,2026),
(20260120,'2026-01-20',20,1,'Janvier',1,2026),
(20260121,'2026-01-21',21,1,'Janvier',1,2026),
(20260122,'2026-01-22',22,1,'Janvier',1,2026),
(20260123,'2026-01-23',23,1,'Janvier',1,2026),
(20260124,'2026-01-24',24,1,'Janvier',1,2026),
(20260125,'2026-01-25',25,1,'Janvier',1,2026),
(20260126,'2026-01-26',26,1,'Janvier',1,2026),
(20260127,'2026-01-27',27,1,'Janvier',1,2026),
(20260128,'2026-01-28',28,1,'Janvier',1,2026),
(20260129,'2026-01-29',29,1,'Janvier',1,2026),
(20260130,'2026-01-30',30,1,'Janvier',1,2026),
(20260131,'2026-01-31',31,1,'Janvier',1,2026),
(20260201,'2026-02-01',1,2,'Février',1,2026),
(20260202,'2026-02-02',2,2,'Février',1,2026),
(20260203,'2026-02-03',3,2,'Février',1,2026),
(20260204,'2026-02-04',4,2,'Février',1,2026),
(20260205,'2026-02-05',5,2,'Février',1,2026),
(20260206,'2026-02-06',6,2,'Février',1,2026),
(20260207,'2026-02-07',7,2,'Février',1,2026),
(20260208,'2026-02-08',8,2,'Février',1,2026),
(20260209,'2026-02-09',9,2,'Février',1,2026),
(20260210,'2026-02-10',10,2,'Février',1,2026),
(20260211,'2026-02-11',11,2,'Février',1,2026),
(20260212,'2026-02-12',12,2,'Février',1,2026),
(20260213,'2026-02-13',13,2,'Février',1,2026),
(20260214,'2026-02-14',14,2,'Février',1,2026),
(20260215,'2026-02-15',15,2,'Février',1,2026),
(20260216,'2026-02-16',16,2,'Février',1,2026),
(20260217,'2026-02-17',17,2,'Février',1,2026),
(20260218,'2026-02-18',18,2,'Février',1,2026),
(20260219,'2026-02-19',19,2,'Février',1,2026),
(20260220,'2026-02-20',20,2,'Février',1,2026),
(20260221,'2026-02-21',21,2,'Février',1,2026),
(20260222,'2026-02-22',22,2,'Février',1,2026),
(20260223,'2026-02-23',23,2,'Février',1,2026),
(20260224,'2026-02-24',24,2,'Février',1,2026),
(20260225,'2026-02-25',25,2,'Février',1,2026),
(20260226,'2026-02-26',26,2,'Février',1,2026),
(20260227,'2026-02-27',27,2,'Février',1,2026),
(20260228,'2026-02-28',28,2,'Février',1,2026),
(20260301,'2026-03-01',1,3,'Mars',1,2026),
(20260302,'2026-03-02',2,3,'Mars',1,2026),
(20260303,'2026-03-03',3,3,'Mars',1,2026),
(20260304,'2026-03-04',4,3,'Mars',1,2026),
(20260305,'2026-03-05',5,3,'Mars',1,2026),
(20260306,'2026-03-06',6,3,'Mars',1,2026),
(20260307,'2026-03-07',7,3,'Mars',1,2026),
(20260308,'2026-03-08',8,3,'Mars',1,2026),
(20260309,'2026-03-09',9,3,'Mars',1,2026),
(20260310,'2026-03-10',10,3,'Mars',1,2026),
(20260311,'2026-03-11',11,3,'Mars',1,2026),
(20260312,'2026-03-12',12,3,'Mars',1,2026),
(20260313,'2026-03-13',13,3,'Mars',1,2026),
(20260314,'2026-03-14',14,3,'Mars',1,2026),
(20260315,'2026-03-15',15,3,'Mars',1,2026),
(20260316,'2026-03-16',16,3,'Mars',1,2026),
(20260317,'2026-03-17',17,3,'Mars',1,2026),
(20260318,'2026-03-18',18,3,'Mars',1,2026),
(20260319,'2026-03-19',19,3,'Mars',1,2026),
(20260320,'2026-03-20',20,3,'Mars',1,2026),
(20260321,'2026-03-21',21,3,'Mars',1,2026),
(20260322,'2026-03-22',22,3,'Mars',1,2026),
(20260323,'2026-03-23',23,3,'Mars',1,2026),
(20260324,'2026-03-24',24,3,'Mars',1,2026),
(20260325,'2026-03-25',25,3,'Mars',1,2026),
(20260326,'2026-03-26',26,3,'Mars',1,2026),
(20260327,'2026-03-27',27,3,'Mars',1,2026),
(20260328,'2026-03-28',28,3,'Mars',1,2026),
(20260329,'2026-03-29',29,3,'Mars',1,2026),
(20260330,'2026-03-30',30,3,'Mars',1,2026),
(20260331,'2026-03-31',31,3,'Mars',1,2026),
(20260401,'2026-04-01',1,4,'Avril',2,2026),
(20260402,'2026-04-02',2,4,'Avril',2,2026),
(20260403,'2026-04-03',3,4,'Avril',2,2026),
(20260404,'2026-04-04',4,4,'Avril',2,2026),
(20260405,'2026-04-05',5,4,'Avril',2,2026),
(20260406,'2026-04-06',6,4,'Avril',2,2026),
(20260407,'2026-04-07',7,4,'Avril',2,2026),
(20260408,'2026-04-08',8,4,'Avril',2,2026),
(20260409,'2026-04-09',9,4,'Avril',2,2026),
(20260410,'2026-04-10',10,4,'Avril',2,2026),
(20260411,'2026-04-11',11,4,'Avril',2,2026),
(20260412,'2026-04-12',12,4,'Avril',2,2026),
(20260413,'2026-04-13',13,4,'Avril',2,2026),
(20260414,'2026-04-14',14,4,'Avril',2,2026),
(20260415,'2026-04-15',15,4,'Avril',2,2026),
(20260416,'2026-04-16',16,4,'Avril',2,2026),
(20260417,'2026-04-17',17,4,'Avril',2,2026),
(20260418,'2026-04-18',18,4,'Avril',2,2026),
(20260419,'2026-04-19',19,4,'Avril',2,2026),
(20260420,'2026-04-20',20,4,'Avril',2,2026),
(20260421,'2026-04-21',21,4,'Avril',2,2026),
(20260422,'2026-04-22',22,4,'Avril',2,2026),
(20260423,'2026-04-23',23,4,'Avril',2,2026),
(20260424,'2026-04-24',24,4,'Avril',2,2026),
(20260425,'2026-04-25',25,4,'Avril',2,2026),
(20260426,'2026-04-26',26,4,'Avril',2,2026),
(20260427,'2026-04-27',27,4,'Avril',2,2026),
(20260428,'2026-04-28',28,4,'Avril',2,2026),
(20260429,'2026-04-29',29,4,'Avril',2,2026),
(20260430,'2026-04-30',30,4,'Avril',2,2026),
(20260501,'2026-05-01',1,5,'Mai',2,2026),
(20260502,'2026-05-02',2,5,'Mai',2,2026),
(20260503,'2026-05-03',3,5,'Mai',2,2026),
(20260504,'2026-05-04',4,5,'Mai',2,2026),
(20260505,'2026-05-05',5,5,'Mai',2,2026),
(20260506,'2026-05-06',6,5,'Mai',2,2026),
(20260507,'2026-05-07',7,5,'Mai',2,2026),
(20260508,'2026-05-08',8,5,'Mai',2,2026),
(20260509,'2026-05-09',9,5,'Mai',2,2026),
(20260510,'2026-05-10',10,5,'Mai',2,2026),
(20260511,'2026-05-11',11,5,'Mai',2,2026),
(20260512,'2026-05-12',12,5,'Mai',2,2026),
(20260513,'2026-05-13',13,5,'Mai',2,2026),
(20260514,'2026-05-14',14,5,'Mai',2,2026),
(20260515,'2026-05-15',15,5,'Mai',2,2026),
(20260516,'2026-05-16',16,5,'Mai',2,2026),
(20260517,'2026-05-17',17,5,'Mai',2,2026),
(20260518,'2026-05-18',18,5,'Mai',2,2026),
(20260519,'2026-05-19',19,5,'Mai',2,2026),
(20260520,'2026-05-20',20,5,'Mai',2,2026),
(20260521,'2026-05-21',21,5,'Mai',2,2026),
(20260522,'2026-05-22',22,5,'Mai',2,2026),
(20260523,'2026-05-23',23,5,'Mai',2,2026),
(20260524,'2026-05-24',24,5,'Mai',2,2026),
(20260525,'2026-05-25',25,5,'Mai',2,2026),
(20260526,'2026-05-26',26,5,'Mai',2,2026),
(20260527,'2026-05-27',27,5,'Mai',2,2026),
(20260528,'2026-05-28',28,5,'Mai',2,2026),
(20260529,'2026-05-29',29,5,'Mai',2,2026),
(20260530,'2026-05-30',30,5,'Mai',2,2026),
(20260531,'2026-05-31',31,5,'Mai',2,2026),
(20260601,'2026-06-01',1,6,'Juin',2,2026),
(20260602,'2026-06-02',2,6,'Juin',2,2026),
(20260603,'2026-06-03',3,6,'Juin',2,2026),
(20260604,'2026-06-04',4,6,'Juin',2,2026),
(20260605,'2026-06-05',5,6,'Juin',2,2026),
(20260606,'2026-06-06',6,6,'Juin',2,2026),
(20260607,'2026-06-07',7,6,'Juin',2,2026),
(20260608,'2026-06-08',8,6,'Juin',2,2026),
(20260609,'2026-06-09',9,6,'Juin',2,2026),
(20260610,'2026-06-10',10,6,'Juin',2,2026),
(20260611,'2026-06-11',11,6,'Juin',2,2026),
(20260612,'2026-06-12',12,6,'Juin',2,2026),
(20260613,'2026-06-13',13,6,'Juin',2,2026),
(20260614,'2026-06-14',14,6,'Juin',2,2026),
(20260615,'2026-06-15',15,6,'Juin',2,2026),
(20260616,'2026-06-16',16,6,'Juin',2,2026),
(20260617,'2026-06-17',17,6,'Juin',2,2026),
(20260618,'2026-06-18',18,6,'Juin',2,2026),
(20260619,'2026-06-19',19,6,'Juin',2,2026),
(20260620,'2026-06-20',20,6,'Juin',2,2026),
(20260621,'2026-06-21',21,6,'Juin',2,2026),
(20260622,'2026-06-22',22,6,'Juin',2,2026),
(20260623,'2026-06-23',23,6,'Juin',2,2026),
(20260624,'2026-06-24',24,6,'Juin',2,2026),
(20260625,'2026-06-25',25,6,'Juin',2,2026),
(20260626,'2026-06-26',26,6,'Juin',2,2026),
(20260627,'2026-06-27',27,6,'Juin',2,2026),
(20260628,'2026-06-28',28,6,'Juin',2,2026),
(20260629,'2026-06-29',29,6,'Juin',2,2026),
(20260630,'2026-06-30',30,6,'Juin',2,2026),
(20260701,'2026-07-01',1,7,'Juillet',3,2026),
(20260702,'2026-07-02',2,7,'Juillet',3,2026),
(20260703,'2026-07-03',3,7,'Juillet',3,2026),
(20260704,'2026-07-04',4,7,'Juillet',3,2026),
(20260705,'2026-07-05',5,7,'Juillet',3,2026),
(20260706,'2026-07-06',6,7,'Juillet',3,2026),
(20260707,'2026-07-07',7,7,'Juillet',3,2026),
(20260708,'2026-07-08',8,7,'Juillet',3,2026),
(20260709,'2026-07-09',9,7,'Juillet',3,2026),
(20260710,'2026-07-10',10,7,'Juillet',3,2026),
(20260711,'2026-07-11',11,7,'Juillet',3,2026),
(20260712,'2026-07-12',12,7,'Juillet',3,2026),
(20260713,'2026-07-13',13,7,'Juillet',3,2026),
(20260714,'2026-07-14',14,7,'Juillet',3,2026),
(20260715,'2026-07-15',15,7,'Juillet',3,2026),
(20260716,'2026-07-16',16,7,'Juillet',3,2026),
(20260717,'2026-07-17',17,7,'Juillet',3,2026),
(20260718,'2026-07-18',18,7,'Juillet',3,2026),
(20260719,'2026-07-19',19,7,'Juillet',3,2026),
(20260720,'2026-07-20',20,7,'Juillet',3,2026),
(20260721,'2026-07-21',21,7,'Juillet',3,2026),
(20260722,'2026-07-22',22,7,'Juillet',3,2026),
(20260723,'2026-07-23',23,7,'Juillet',3,2026),
(20260724,'2026-07-24',24,7,'Juillet',3,2026),
(20260725,'2026-07-25',25,7,'Juillet',3,2026),
(20260726,'2026-07-26',26,7,'Juillet',3,2026),
(20260727,'2026-07-27',27,7,'Juillet',3,2026),
(20260728,'2026-07-28',28,7,'Juillet',3,2026),
(20260729,'2026-07-29',29,7,'Juillet',3,2026),
(20260730,'2026-07-30',30,7,'Juillet',3,2026),
(20260731,'2026-07-31',31,7,'Juillet',3,2026),
(20260801,'2026-08-01',1,8,'Août',3,2026),
(20260802,'2026-08-02',2,8,'Août',3,2026),
(20260803,'2026-08-03',3,8,'Août',3,2026),
(20260804,'2026-08-04',4,8,'Août',3,2026),
(20260805,'2026-08-05',5,8,'Août',3,2026),
(20260806,'2026-08-06',6,8,'Août',3,2026),
(20260807,'2026-08-07',7,8,'Août',3,2026),
(20260808,'2026-08-08',8,8,'Août',3,2026),
(20260809,'2026-08-09',9,8,'Août',3,2026),
(20260810,'2026-08-10',10,8,'Août',3,2026),
(20260811,'2026-08-11',11,8,'Août',3,2026),
(20260812,'2026-08-12',12,8,'Août',3,2026),
(20260813,'2026-08-13',13,8,'Août',3,2026),
(20260814,'2026-08-14',14,8,'Août',3,2026),
(20260815,'2026-08-15',15,8,'Août',3,2026),
(20260816,'2026-08-16',16,8,'Août',3,2026),
(20260817,'2026-08-17',17,8,'Août',3,2026),
(20260818,'2026-08-18',18,8,'Août',3,2026),
(20260819,'2026-08-19',19,8,'Août',3,2026),
(20260820,'2026-08-20',20,8,'Août',3,2026),
(20260821,'2026-08-21',21,8,'Août',3,2026),
(20260822,'2026-08-22',22,8,'Août',3,2026),
(20260823,'2026-08-23',23,8,'Août',3,2026),
(20260824,'2026-08-24',24,8,'Août',3,2026),
(20260825,'2026-08-25',25,8,'Août',3,2026),
(20260826,'2026-08-26',26,8,'Août',3,2026),
(20260827,'2026-08-27',27,8,'Août',3,2026),
(20260828,'2026-08-28',28,8,'Août',3,2026),
(20260829,'2026-08-29',29,8,'Août',3,2026),
(20260830,'2026-08-30',30,8,'Août',3,2026),
(20260831,'2026-08-31',31,8,'Août',3,2026),
(20260901,'2026-09-01',1,9,'Septembre',3,2026),
(20260902,'2026-09-02',2,9,'Septembre',3,2026),
(20260903,'2026-09-03',3,9,'Septembre',3,2026),
(20260904,'2026-09-04',4,9,'Septembre',3,2026),
(20260905,'2026-09-05',5,9,'Septembre',3,2026),
(20260906,'2026-09-06',6,9,'Septembre',3,2026),
(20260907,'2026-09-07',7,9,'Septembre',3,2026),
(20260908,'2026-09-08',8,9,'Septembre',3,2026),
(20260909,'2026-09-09',9,9,'Septembre',3,2026),
(20260910,'2026-09-10',10,9,'Septembre',3,2026),
(20260911,'2026-09-11',11,9,'Septembre',3,2026),
(20260912,'2026-09-12',12,9,'Septembre',3,2026),
(20260913,'2026-09-13',13,9,'Septembre',3,2026),
(20260914,'2026-09-14',14,9,'Septembre',3,2026),
(20260915,'2026-09-15',15,9,'Septembre',3,2026),
(20260916,'2026-09-16',16,9,'Septembre',3,2026),
(20260917,'2026-09-17',17,9,'Septembre',3,2026),
(20260918,'2026-09-18',18,9,'Septembre',3,2026),
(20260919,'2026-09-19',19,9,'Septembre',3,2026),
(20260920,'2026-09-20',20,9,'Septembre',3,2026),
(20260921,'2026-09-21',21,9,'Septembre',3,2026),
(20260922,'2026-09-22',22,9,'Septembre',3,2026),
(20260923,'2026-09-23',23,9,'Septembre',3,2026),
(20260924,'2026-09-24',24,9,'Septembre',3,2026),
(20260925,'2026-09-25',25,9,'Septembre',3,2026),
(20260926,'2026-09-26',26,9,'Septembre',3,2026),
(20260927,'2026-09-27',27,9,'Septembre',3,2026),
(20260928,'2026-09-28',28,9,'Septembre',3,2026),
(20260929,'2026-09-29',29,9,'Septembre',3,2026),
(20260930,'2026-09-30',30,9,'Septembre',3,2026),
(20261001,'2026-10-01',1,10,'Octobre',4,2026),
(20261002,'2026-10-02',2,10,'Octobre',4,2026),
(20261003,'2026-10-03',3,10,'Octobre',4,2026),
(20261004,'2026-10-04',4,10,'Octobre',4,2026),
(20261005,'2026-10-05',5,10,'Octobre',4,2026),
(20261006,'2026-10-06',6,10,'Octobre',4,2026),
(20261007,'2026-10-07',7,10,'Octobre',4,2026),
(20261008,'2026-10-08',8,10,'Octobre',4,2026),
(20261009,'2026-10-09',9,10,'Octobre',4,2026),
(20261010,'2026-10-10',10,10,'Octobre',4,2026),
(20261011,'2026-10-11',11,10,'Octobre',4,2026),
(20261012,'2026-10-12',12,10,'Octobre',4,2026),
(20261013,'2026-10-13',13,10,'Octobre',4,2026),
(20261014,'2026-10-14',14,10,'Octobre',4,2026),
(20261015,'2026-10-15',15,10,'Octobre',4,2026),
(20261016,'2026-10-16',16,10,'Octobre',4,2026),
(20261017,'2026-10-17',17,10,'Octobre',4,2026),
(20261018,'2026-10-18',18,10,'Octobre',4,2026),
(20261019,'2026-10-19',19,10,'Octobre',4,2026),
(20261020,'2026-10-20',20,10,'Octobre',4,2026),
(20261021,'2026-10-21',21,10,'Octobre',4,2026),
(20261022,'2026-10-22',22,10,'Octobre',4,2026),
(20261023,'2026-10-23',23,10,'Octobre',4,2026),
(20261024,'2026-10-24',24,10,'Octobre',4,2026),
(20261025,'2026-10-25',25,10,'Octobre',4,2026),
(20261026,'2026-10-26',26,10,'Octobre',4,2026),
(20261027,'2026-10-27',27,10,'Octobre',4,2026),
(20261028,'2026-10-28',28,10,'Octobre',4,2026),
(20261029,'2026-10-29',29,10,'Octobre',4,2026),
(20261030,'2026-10-30',30,10,'Octobre',4,2026),
(20261031,'2026-10-31',31,10,'Octobre',4,2026),
(20261101,'2026-11-01',1,11,'Novembre',4,2026),
(20261102,'2026-11-02',2,11,'Novembre',4,2026),
(20261103,'2026-11-03',3,11,'Novembre',4,2026),
(20261104,'2026-11-04',4,11,'Novembre',4,2026),
(20261105,'2026-11-05',5,11,'Novembre',4,2026),
(20261106,'2026-11-06',6,11,'Novembre',4,2026),
(20261107,'2026-11-07',7,11,'Novembre',4,2026),
(20261108,'2026-11-08',8,11,'Novembre',4,2026),
(20261109,'2026-11-09',9,11,'Novembre',4,2026),
(20261110,'2026-11-10',10,11,'Novembre',4,2026),
(20261111,'2026-11-11',11,11,'Novembre',4,2026),
(20261112,'2026-11-12',12,11,'Novembre',4,2026),
(20261113,'2026-11-13',13,11,'Novembre',4,2026),
(20261114,'2026-11-14',14,11,'Novembre',4,2026),
(20261115,'2026-11-15',15,11,'Novembre',4,2026),
(20261116,'2026-11-16',16,11,'Novembre',4,2026),
(20261117,'2026-11-17',17,11,'Novembre',4,2026),
(20261118,'2026-11-18',18,11,'Novembre',4,2026),
(20261119,'2026-11-19',19,11,'Novembre',4,2026),
(20261120,'2026-11-20',20,11,'Novembre',4,2026),
(20261121,'2026-11-21',21,11,'Novembre',4,2026),
(20261122,'2026-11-22',22,11,'Novembre',4,2026),
(20261123,'2026-11-23',23,11,'Novembre',4,2026),
(20261124,'2026-11-24',24,11,'Novembre',4,2026),
(20261125,'2026-11-25',25,11,'Novembre',4,2026),
(20261126,'2026-11-26',26,11,'Novembre',4,2026),
(20261127,'2026-11-27',27,11,'Novembre',4,2026),
(20261128,'2026-11-28',28,11,'Novembre',4,2026),
(20261129,'2026-11-29',29,11,'Novembre',4,2026),
(20261130,'2026-11-30',30,11,'Novembre',4,2026),
(20261201,'2026-12-01',1,12,'Décembre',4,2026),
(20261202,'2026-12-02',2,12,'Décembre',4,2026),
(20261203,'2026-12-03',3,12,'Décembre',4,2026),
(20261204,'2026-12-04',4,12,'Décembre',4,2026),
(20261205,'2026-12-05',5,12,'Décembre',4,2026),
(20261206,'2026-12-06',6,12,'Décembre',4,2026),
(20261207,'2026-12-07',7,12,'Décembre',4,2026),
(20261208,'2026-12-08',8,12,'Décembre',4,2026),
(20261209,'2026-12-09',9,12,'Décembre',4,2026),
(20261210,'2026-12-10',10,12,'Décembre',4,2026),
(20261211,'2026-12-11',11,12,'Décembre',4,2026),
(20261212,'2026-12-12',12,12,'Décembre',4,2026),
(20261213,'2026-12-13',13,12,'Décembre',4,2026),
(20261214,'2026-12-14',14,12,'Décembre',4,2026),
(20261215,'2026-12-15',15,12,'Décembre',4,2026),
(20261216,'2026-12-16',16,12,'Décembre',4,2026),
(20261217,'2026-12-17',17,12,'Décembre',4,2026),
(20261218,'2026-12-18',18,12,'Décembre',4,2026),
(20261219,'2026-12-19',19,12,'Décembre',4,2026),
(20261220,'2026-12-20',20,12,'Décembre',4,2026),
(20261221,'2026-12-21',21,12,'Décembre',4,2026),
(20261222,'2026-12-22',22,12,'Décembre',4,2026),
(20261223,'2026-12-23',23,12,'Décembre',4,2026),
(20261224,'2026-12-24',24,12,'Décembre',4,2026),
(20261225,'2026-12-25',25,12,'Décembre',4,2026),
(20261226,'2026-12-26',26,12,'Décembre',4,2026),
(20261227,'2026-12-27',27,12,'Décembre',4,2026),
(20261228,'2026-12-28',28,12,'Décembre',4,2026),
(20261229,'2026-12-29',29,12,'Décembre',4,2026),
(20261230,'2026-12-30',30,12,'Décembre',4,2026),
(20261231,'2026-12-31',31,12,'Décembre',4,2026);
/*!40000 ALTER TABLE `dim_temps` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dim_transport`
--

DROP TABLE IF EXISTS `dim_transport`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_transport` (
  `id_transport_sk` int(11) NOT NULL AUTO_INCREMENT,
  `transporteur` varchar(80) NOT NULL,
  `statut_livraison` varchar(50) NOT NULL,
  PRIMARY KEY (`id_transport_sk`),
  UNIQUE KEY `uq_transport_statut` (`transporteur`,`statut_livraison`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_transport`
--

LOCK TABLES `dim_transport` WRITE;
/*!40000 ALTER TABLE `dim_transport` DISABLE KEYS */;
INSERT INTO `dim_transport` VALUES
(5,'CamExpress','En transit'),
(1,'CamExpress','Livrée'),
(3,'Littoral Fret','Livrée'),
(4,'Ouest Logistique','Livrée'),
(2,'Yaoundé Coursier','Livrée');
/*!40000 ALTER TABLE `dim_transport` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fact_livraisons`
--

DROP TABLE IF EXISTS `fact_livraisons`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `fact_livraisons` (
  `id_livraison_sk` bigint(20) NOT NULL AUTO_INCREMENT,
  `id_cmd` int(11) NOT NULL,
  `date_cmd_sk` int(11) NOT NULL,
  `date_livraison_sk` int(11) DEFAULT NULL,
  `id_client_sk` int(11) NOT NULL,
  `id_agence_sk` int(11) NOT NULL,
  `id_transport_sk` int(11) NOT NULL,
  `cout_livraison` decimal(12,2) NOT NULL DEFAULT 0.00,
  `delai_livraison_jours` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_livraison_sk`),
  UNIQUE KEY `id_cmd` (`id_cmd`),
  KEY `fk_fl_date_cmd` (`date_cmd_sk`),
  KEY `fk_fl_date_liv` (`date_livraison_sk`),
  KEY `fk_fl_client` (`id_client_sk`),
  KEY `fk_fl_agence` (`id_agence_sk`),
  KEY `fk_fl_transport` (`id_transport_sk`),
  CONSTRAINT `fk_fl_agence` FOREIGN KEY (`id_agence_sk`) REFERENCES `dim_agence` (`id_agence_sk`),
  CONSTRAINT `fk_fl_client` FOREIGN KEY (`id_client_sk`) REFERENCES `dim_client` (`id_client_sk`),
  CONSTRAINT `fk_fl_date_cmd` FOREIGN KEY (`date_cmd_sk`) REFERENCES `dim_temps` (`date_sk`),
  CONSTRAINT `fk_fl_date_liv` FOREIGN KEY (`date_livraison_sk`) REFERENCES `dim_temps` (`date_sk`),
  CONSTRAINT `fk_fl_transport` FOREIGN KEY (`id_transport_sk`) REFERENCES `dim_transport` (`id_transport_sk`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fact_livraisons`
--

LOCK TABLES `fact_livraisons` WRITE;
/*!40000 ALTER TABLE `fact_livraisons` DISABLE KEYS */;
INSERT INTO `fact_livraisons` VALUES
(1,1001,20260110,20260112,2,1,1,3500.00,2),
(2,1002,20260115,20260118,3,1,2,2000.00,3),
(3,1003,20260204,20260205,4,2,3,5000.00,1),
(4,1004,20260220,20260224,5,3,4,4500.00,4),
(5,1005,20260311,20260313,6,4,1,2500.00,2),
(6,1006,20260408,20260410,7,2,3,4000.00,2),
(7,1007,20260514,20260519,8,4,2,3000.00,5),
(8,1008,20260622,20260623,2,1,1,2500.00,1),
(9,1009,20260709,20260712,9,3,4,4000.00,3),
(10,1010,20260817,20260819,3,4,1,3500.00,2),
(11,1011,20260925,20260928,4,2,3,6000.00,3),
(12,1012,20261030,NULL,7,4,5,3500.00,NULL);
/*!40000 ALTER TABLE `fact_livraisons` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fact_ventes`
--

DROP TABLE IF EXISTS `fact_ventes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `fact_ventes` (
  `id_vente_sk` bigint(20) NOT NULL AUTO_INCREMENT,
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
  `marge_nette` decimal(14,2) NOT NULL,
  PRIMARY KEY (`id_vente_sk`),
  UNIQUE KEY `uq_fact_ventes_ligne` (`id_cmd`,`id_prod_nk`),
  KEY `fk_fv_temps` (`date_cmd_sk`),
  KEY `fk_fv_client` (`id_client_sk`),
  KEY `fk_fv_agence` (`id_agence_sk`),
  KEY `fk_fv_paiement` (`id_paiement_sk`),
  KEY `fk_fv_produit` (`id_produit_sk`),
  CONSTRAINT `fk_fv_agence` FOREIGN KEY (`id_agence_sk`) REFERENCES `dim_agence` (`id_agence_sk`),
  CONSTRAINT `fk_fv_client` FOREIGN KEY (`id_client_sk`) REFERENCES `dim_client` (`id_client_sk`),
  CONSTRAINT `fk_fv_paiement` FOREIGN KEY (`id_paiement_sk`) REFERENCES `dim_paiement` (`id_paiement_sk`),
  CONSTRAINT `fk_fv_produit` FOREIGN KEY (`id_produit_sk`) REFERENCES `dim_produit` (`id_produit_sk`),
  CONSTRAINT `fk_fv_temps` FOREIGN KEY (`date_cmd_sk`) REFERENCES `dim_temps` (`date_sk`)
) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fact_ventes`
--

LOCK TABLES `fact_ventes` WRITE;
/*!40000 ALTER TABLE `fact_ventes` DISABLE KEYS */;
INSERT INTO `fact_ventes` VALUES
(1,1001,1,20260110,2,1,1,1,1,265000.00,15000.00,265000.00,250000.00,210000.00,40000.00),
(2,1001,4,20260110,2,1,1,4,2,25000.00,0.00,50000.00,50000.00,30000.00,20000.00),
(3,1002,2,20260115,3,1,2,2,1,205000.00,5000.00,205000.00,200000.00,165000.00,35000.00),
(4,1003,3,20260204,4,2,3,3,2,395000.00,30000.00,790000.00,760000.00,640000.00,120000.00),
(5,1003,8,20260204,4,2,3,8,1,98000.00,0.00,98000.00,98000.00,75000.00,23000.00),
(6,1004,5,20260220,5,3,4,5,1,295000.00,10000.00,295000.00,285000.00,240000.00,45000.00),
(7,1005,4,20260311,6,4,2,4,1,25000.00,0.00,25000.00,25000.00,15000.00,10000.00),
(8,1005,7,20260311,6,4,2,7,1,62000.00,2000.00,62000.00,60000.00,45000.00,15000.00),
(9,1006,6,20260408,7,2,1,6,2,235000.00,20000.00,470000.00,450000.00,370000.00,80000.00),
(10,1007,2,20260514,8,4,2,2,1,205000.00,0.00,205000.00,205000.00,165000.00,40000.00),
(11,1008,3,20260622,2,1,1,3,1,395000.00,15000.00,395000.00,380000.00,320000.00,60000.00),
(12,1008,4,20260622,2,1,1,4,2,25000.00,5000.00,50000.00,45000.00,30000.00,15000.00),
(13,1009,7,20260709,9,3,4,7,2,62000.00,4000.00,124000.00,120000.00,90000.00,30000.00),
(14,1010,1,20260817,3,4,2,1,1,265000.00,10000.00,265000.00,255000.00,210000.00,45000.00),
(15,1011,5,20260925,4,2,3,5,1,295000.00,15000.00,295000.00,280000.00,240000.00,40000.00),
(16,1011,6,20260925,4,2,3,6,1,235000.00,0.00,235000.00,235000.00,185000.00,50000.00),
(17,1012,2,20261030,7,4,1,2,2,205000.00,20000.00,410000.00,390000.00,330000.00,60000.00);
/*!40000 ALTER TABLE `fact_ventes` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed
