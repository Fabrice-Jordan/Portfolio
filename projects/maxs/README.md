# Les MAXS : conception d'une plateforme web pour un groupe de répétition

*Projet réel, pour un groupe qui existe et que je dirige · conception personnelle · Django · dépôt GitHub privé · depuis novembre 2026*

Un groupe de répétition fonctionnait à coups de messages WhatsApp. J'ai pensé et conçu la plateforme web qui porte son organisation : qui fait quoi, quels documents circulent, comment ils sont validés, et ce que voit chaque visiteur.

## Présentation

« Les MAXS » est un groupe de répétition pour élèves de lycée et de collège de Yaoundé. La plateforme est un projet de conception personnel : j'en ai défini les besoins, les rôles, les écrans et les règles de gestion, puis je l'ai développée avec Django 5.2. Son code est hébergé dans un dépôt GitHub privé, que je ne rends pas public ; cette fiche en décrit la conception, et une démonstration est possible sur demande.

## Problématique

Avant la plateforme, les emplois du temps se décidaient par messages, les documents de cours circulaient sans circuit de validation et le suivi des programmes demandait des réunions coûteuses. Comment faire d'un groupe informel une organisation lisible, où chacun voit ce qui le concerne, où les documents sont déposés, relus et validés à des échéances connues, et où les informations pratiques sont accessibles aux parents et aux élèves ?

## Conception et méthodologie

### Une organisation par rôles

Le cœur de la conception est un système de rôles : le directeur général, qui administre la plateforme, les ressources humaines, la comptabilité, le coordonnateur général, les coordonnateurs de matière et les encadreurs, titulaires ou adjoints. Un même compte peut porter plusieurs rôles et basculer de l'un à l'autre : les droits suivent toujours le rôle actif. Chaque rôle ne voit que ses écrans et ses actions.

### Les modules

Le module des ressources humaines gère les comptes et les profils, l'attribution des rôles, les classes et sections, et les emplois du temps hebdomadaires, qui sont publiés une fois validés ; un tableau de bord résume la situation. Le module des documents organise le circuit d'un support de cours ou d'un sujet : dépôt, modification, soumission, validation par le coordonnateur de la matière, puis téléchargement sécurisé. Les fichiers restent privés et hors du dépôt GitHub. Un calendrier de production fixe les échéances, soumission dix jours avant, validation sept jours avant, programmation cinq jours avant, au rythme des compositions toutes les deux semaines. Un format de sujet en PDF est prévu, avec entête, barème sur 40 et deux parties.

Le module de comptabilité suit les paiements des élèves, la rémunération des encadreurs et la logistique, à partir de trois entrées distinctes. Une page propre au directeur général lui permet de gérer le personnel de direction, de réinitialiser les mots de passe, de suivre les rapports mensuels et les réunions. Enfin, une page publique destinée aux invités est organisée en onglets, pour les emplois du temps, l'inscription et le paiement, l'équipe et le contact ; son contenu est modifiable par l'administrateur sans toucher au code.

### Démarche de développement

Je suis parti des besoins du terrain pour définir les rôles, puis les écrans de chacun, puis les règles de validation, avant de coder application par application dans Django, avec des droits d'accès vérifiés rôle par rôle. Les données sensibles ne sont pas dans le dépôt. Une première version de test a été déployée sur PythonAnywhere fin novembre 2026.

## Résultats

La plateforme est en version de test : le portail par rôle avec changement de rôle, l'espace des ressources humaines, le circuit de validation des documents, le module de comptabilité et la page publique existent et sont déployés pour essai. L'organisation du groupe repose désormais sur des règles écrites que la plateforme applique, au lieu d'arrangements passant par des messages.

## Limites et suite

La mise en production reste à faire, après une phase de test avec les utilisateurs réels. Les évolutions envisagées sont un espace élève de type salle de classe virtuelle, avec à terme un assistant conversationnel, une application mobile installable et la synchronisation des annonces avec WhatsApp, ainsi qu'une fiche d'émargement. L'architecture actuelle est celle d'un premier déploiement : elle devra être durcie (sauvegardes, journalisation, tests automatisés) avant l'usage régulier.

Code et fichiers : https://github.com/Fabrice-Jordan/Portfolio/tree/main/projects/maxs

Fiche du projet sur le site du portfolio : https://fabrice-jordan.github.io/Portfolio/projects/maxs/
