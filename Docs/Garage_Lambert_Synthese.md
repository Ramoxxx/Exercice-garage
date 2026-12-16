# Garage Lambert & Fils
*Analyse fonctionnelle — synthèse | Décembre 2026*

## 1. Note de cadrage

Garage familial à Namur : 6 mécaniciens, 2 secrétaires, environ 2 400 clients actifs. Les rendez-vous sont gérés par
téléphone, agenda papier et Excel. Objectif : centraliser les réservations, éviter les conflits de planning et réduire de moitié
les appels reçus par Sophie.
Solution : site web responsive en français, réservation sans compte et gestion interne de l’atelier. Budget annoncé : 25 000
à 40 000 € ; maintenance : 100 €/mois ; livraison souhaitée sous 2 à 3 mois.

## 2. Entretien client


| ID / priorité | Sujet | Réponse essentielle |
| --- | --- | --- |
| Q01 / P1 | Budget | 25 000–40 000 € |
| Q02 / P1 | Échéance | 2–3 mois ; périmètre MVP à valider |
| Q03 / P1 | Support | Site responsive ; application native optionnelle |
| Q04 / P1 | Validation | Manuelle au-delà de 1 h ; blocage à préciser |
| Q05 / P1 | Ressources | 4 ponts réservables sur 5 ; Marc gère les mécaniciens |
| Q06 / P1 | Identification | Nom, prénom, téléphone, marque, modèle ; châssis pour historique |
| Q07 / P1 | Annulation | Téléphone uniquement ; pas de déplacement confirmé |
| Q08 / P1 | Saisonnalité | Mars-avril, octobre-novembre ; 2 ponts pneus, 30 min, samedi matin pneus |
| Q09 / P2 | Prestations / prix | Prix visibles ; catalogue définitif à confirmer |
| Q10 / P2 | Planning | Marc ; Thomas en son absence ; lecture seule mécaniciens |
| Q11 / P2 | Suivi | Fin d’intervention ; états détaillés à préciser |
| Q12 / P2 | Historique | Interne, lié au véhicule, RGPD |
| Q13 / P2 | Notifications | E-mail avec ID, SMS 24 h avant, notification de fin |
| Q14 / P2 | Remplacement | Sophie, par téléphone, selon disponibilité |
| Q15 / P2 | Professionnels | Téléphone uniquement, Sophie |
| Q16 / P3 | Facturation | Pas d’acompte ; intégration non confirmée |
| Q17 / P3 | Langue | Français uniquement |
| Q18 / P3 | Compléments | Photos internes ; avis non prioritaires ; pas de rappel contrôle technique |

## 3. Périmètre

MVP : catalogue et tarifs, réservation en ligne et par téléphone, validation et annulation internes, planning et ponts,
journées pneus, données clients, signalement de fin, e-mail, SMS, authentification et droits.
Après MVP (proposition à valider) : besoins en mécaniciens, gestion des propriétaires et historique, notification
automatique de fin, administration des tarifs, chatbot. Hors version actuelle : application native, stock, facturation/paiement,
acomptes, newsletter. Les véhicules de remplacement et les accords de réparation restent gérés par téléphone.

## 4. Acteurs et exigences


| Acteur | Responsabilité |
| --- | --- |
| Client particulier | Réserver sans compte, recevoir les notifications |
| Marc / Thomas / Sophie | Accès métier complet ; Marc décide, Thomas le remplace ; Sophie gère les appels |
| Mécaniciens | Lecture seule des rendez-vous |
| Services externes | Envoi des e-mails et SMS |
Exigences fonctionnelles essentielles (identifiants du dossier complet) :

| Référence | Exigence |
| --- | --- |
| EF-01 | consulter les prestations proposées par le garage. |
| EF-02 | afficher les prix des prestations proposées. |
| EF-03 | consulter les créneaux disponibles pour une prestation sélectionnée. |
| EF-04 | prendre rendez-vous sans créer de compte client. |
| EF-07 | collecter le nom, le prénom et le numéro de téléphone du client. |
| EF-08 | collecter la marque et le modèle du véhicule concerné. |
| EF-10 | générer un identifiant unique pour chaque réservation. |
| EF-11 | permettre au personnel autorisé de créer une réservation à la suite d'une demande téléphonique. |
| EF-12 | soumettre les réservations concernant une intervention de plus d'une heure à une validation manuelle. |
| EF-13 | permettre au personnel autorisé d'accepter ou de refuser une demande de réservation. |
| EF-16 | permettre au personnel autorisé d'enregistrer l'annulation d'un rendez-vous à la suite d'une demande téléphonique. |
| EF-17 | empêcher les conflits de réservation concernant les ressources de l'atelier. |
| EF-21 | centraliser les réservations en ligne et les réservations prises par téléphone dans un planning commun. |
| EF-23 | permettre au personnel autorisé de gérer le planning de l'atelier. |
| EF-25 | prendre en compte la disponibilité des ponts élévateurs lors d'une réservation. |
| EF-26 | limiter les réservations ordinaires à quatre ponts élévateurs sur les cinq disponibles. |
| EF-27 | conserver un pont disponible pour les urgences. |
| EF-32 | permettre d'appliquer des règles de planification spécifiques pendant les périodes de changement de pneus. |
| EF-33 | réserver deux ponts aux interventions liées aux pneus pendant les périodes saisonnières. |
| EF-34 | appliquer une durée fixe de 30 minutes aux changements de pneus saisonniers. |
| EF-35 | limiter les réservations du samedi matin aux prestations liées aux pneus. |
| EF-42 | conserver l'historique des interventions réalisées sur chaque véhicule. |
| EF-46 | permettre au personnel autorisé de signaler qu'une intervention est terminée. |
| EF-48 | envoyer un e-mail lors de la création d'une réservation. |
| EF-50 | envoyer automatiquement un rappel par SMS 24 heures avant un rendez-vous confirmé. |
| EF-55 | attribuer des droits d'accès en fonction du rôle de l'utilisateur. |
| EF-56 | attribuer un accès complet aux fonctionnalités métier internes à Marc, Thomas et Sophie. |
| EF-57 | limiter les autres employés à un accès en lecture seule aux rendez-vous. |

## 4. Exigences non fonctionnelles (suite)

ENF-01 à 05 : interface responsive, simple, française, lisible, collecte minimale. ENF-10 à 13 : concurrence sans conflit,
pics saisonniers, accès public 24/7 hors maintenance, intégrité des réservations. Sécurité des accès, sauvegardes,
confidentialité et RGPD indispensables. Les cibles WCAG AA et temps de réponse (3 s pages, 2 s créneaux) sont des
propositions à valider.

## 5. Règles de gestion


| ID | Règle essentielle | Statut |
| --- | --- | --- |
| RG01 | Un client particulier peut effectuer une réservation sans créer de compte. | Confirmée |
| RG02 | Une réservation ne peut concerner qu'une seule intervention sur un seul véhicule. | Confirmée |
| RG03 | Toute réservation doit contenir au minimum le nom, le prénom et le numéro de téléphone du client, ainsi que la marque et le modèle du véhicule. | Confirmée |
| RG04 | Chaque réservation doit posséder un identifiant unique. | Confirmée |
| RG05 | Toute réservation concernant une intervention dont la durée prévue est strictement supérieure à une heure nécessite une validation manuelle. | Confirmée |
| RG06 | Toute réservation concernant une intervention dont la durée prévue est inférieure ou égale à une heure est automatiquement confirmée, sous réserve de disponibilité des ressources nécessaires. | Déduite |
| RG07 | Un rendez-vous confirmé ne peut pas être déplacé. | Confirmée |
| RG08 | Toute demande d'annulation doit être effectuée par téléphone auprès du garage. Le client ne peut pas annuler directement depuis le site. | Confirmée |
| RG09 | Les réservations effectuées en ligne sont prioritaires par rapport aux réservations téléphoniques. Les modalités d'application de cette priorité restent à définir. | À confirmer |
| RG10 | Les rendez-vous des clients professionnels sont exclusivement pris par téléphone et gérés par Sophie. | Confirmée |
| RG12 | Une même ressource de l'atelier ne peut pas être affectée simultanément à plusieurs interventions incompatibles. | Déduite |
| RG13 | Sur les cinq ponts élévateurs disponibles, quatre au maximum peuvent être utilisés pour les réservations ordinaires. Le cinquième est réservé aux urgences. | Confirmée |
| RG16 | Marc est responsable de la gestion du planning et détermine le nombre de mécaniciens nécessaires pour chaque intervention. Thomas assure la prise de décision en son absence. | Confirmée |
| RG17 | Pour les interventions importantes, le véhicule doit être déposé le matin. L'heure limite et les prestations concernées restent à préciser. | À confirmer |
| RG18 | Les périodes saisonnières de changement de pneus correspondent aux mois de mars, avril, octobre et novembre. | Confirmée |
| RG19 | Pendant les journées pneus organisées durant les périodes saisonnières, deux ponts sont réservés aux interventions liées aux pneus. | Confirmée |
| RG20 | La durée d'un changement de pneus saisonnier est fixée à 30 minutes. | Confirmée |
| RG21 | Le samedi matin est exclusivement réservé aux interventions liées aux pneus. | Confirmée |
| RG22 | Un retard du client inférieur ou égal à 15 minutes est toléré. Les conséquences d'un retard supérieur restent à définir. | Confirmée |
| RG25 | Un véhicule est identifié par son numéro de châssis et peut être associé à son propriétaire actuel. Cette association est facultative. | Confirmée |
| RG26 | L'historique des interventions est associé au véhicule et ne doit pas être accessible aux clients depuis le site public. | Confirmée |
| RG27 | Lors de la création d'une réservation, un e-mail contenant son identifiant unique doit être envoyé au client. Pour une réservation soumise à validation, la distinction entre accusé de réception et confirmation définitive reste à préciser. | Confirmée |
| RG28 | Un rappel par SMS doit être envoyé au client 24 heures avant son rendez-vous confirmé. Aucun rappel ne doit être envoyé pour un rendez-vous annulé. | Déduite en partie |
| RG29 | Lorsque l'intervention est terminée, le client doit recevoir une notification. Le canal de notification reste à déterminer. | Confirmée |

| ID | Règle essentielle | Statut |
| --- | --- | --- |
| RG30 | Marc, Thomas et Sophie disposent d'un accès complet aux fonctionnalités métier internes. Les autres employés disposent uniquement d'un accès en lecture aux rendez-vous. | Confirmée |

## 6. Parcours et wireframes

Prestation → créneau disponible → coordonnées et récapitulatif → contrôle final des disponibilités → confirmation
automatique (≤ 1 h, règle déduite) ou demande de validation (> 1 h). Un identifiant est attribué ; e-mail envoyé. En cas de
conflit, choisir un autre créneau.
```text
1. Prestation           2. Créneau              3. Informations
Petit entretien         Choisir une date        Nom / prénom
Grand entretien         08:00 09:00             Téléphone / e-mail*
Changement de pneus     10:00 11:00             Marque / modèle
Prix / durée / validation  Créneaux disponibles  Récapitulatif
[Continuer]             [Continuer]             [Valider]
```

* Caractère obligatoire de l’e-mail à confirmer. Wireframes simplifiés, non contractuels.

## 7. Architecture

N-tier monolithique à trois couches logiques : séparation des responsabilités, coût et complexité limités, maintenance et
évolution facilitées. Pas de technologie de base de données imposée.
```mermaid
flowchart TD
    A[Présentation : site public et interface interne] --> B[Métier : réservations, planning, droits, notifications]
    B --> C[Accès aux données : persistance et intégrité]
```
Services externes : fournisseurs e-mail et SMS. Limite : déploiement commun des couches ; dimensionnement et
fournisseurs à valider.

## 8. Product Backlog

7 epics : site public, rendez-vous, planning, clients/véhicules/interventions, notifications, accès/administration,
compléments. M = Must (MVP), S = Should, C = Could, W = Won’t.

| US | Fonctionnalité | P / SP | Acceptation synthétique |
| --- | --- | --- | --- |
| US01 | Consulter les prestations et leurs tarifs | M/3 | Prix et prestations visibles |
| US02 | Sélectionner une prestation | M/2 | Une prestation sélectionnée |
| US03 | Consulter et sélectionner un créneau | M/8 | Créneaux compatibles uniquement |
| US04 | Encoder les informations du client et du véhicule | M/5 | Champs minimaux validés |
| US05 | Finaliser une réservation | M / 13 | ID unique ; aucun conflit ; statut correct |
| US06 | Consulter les réservations | M/3 | Réservations consultables selon droits |
| US07 | Enregistrer une réservation téléphonique | M/5 | Réservation ajoutée au planning commun |
| US08 | Valider ou refuser une demande | M/5 | Demande acceptée ou refusée |
| US09 | Annuler une réservation | M/3 | Annulation interne et libération du créneau |
| US10 | Consulter le planning de l'atelier | M/5 | Planning quotidien consultable |
| US11 | Gérer les disponibilités des ponts | M / 13 | Aucun conflit de pont |
| US12 | Gérer les horaires et les fermetures | M/5 | Fermetures prises en compte |
| US13 | Gérer les journées pneus | M/5 | Règles pneus appliquées |
| US14 | Gérer les besoins en mécaniciens | S/5 | Besoins par intervention renseignés |
| US15 | Gérer les informations clients | M/5 | Données clients accessibles aux autorisés |
| US16 | Gérer les véhicules et leurs propriétaires | S/5 | Véhicule identifié et propriétaire associé |
| US17 | Consulter l'historique des interventions | S/5 | Historique interne consultable |
| US18 | Signaler la fin d'une intervention | M/2 | Fin signalée par personnel autorisé |
| US19 | Recevoir un e-mail de réservation | M/5 | E-mail avec ID envoyé |
| US20 | Recevoir un rappel SMS | M/8 | SMS 24 h avant RDV confirmé |
| US21 | Recevoir une notification de fin d'intervention | S/3 | Notification de fin envoyée |
| US22 | S'authentifier en tant que membre du personnel | M/5 | Accès après authentification |
| US23 | Appliquer les droits d'accès du personnel | M/5 | Lecture seule pour mécaniciens |
| US24 | Administrer les prestations et les tarifs | C/5 | Tarifs modifiables par autorisés |
| US25 | Utiliser un chatbot | C / 13 | Réponses aux questions courantes |
| US26 | Réserver depuis une application mobile native | W / Non | Hors version actuelle estimée |
MVP : 19 US / 105 SP. Hors MVP : 36 SP estimés ; total 141 SP. US18 ne déclenche pas automatiquement US21 dans le
MVP : information du client par téléphone.

## 9. Estimations

Trois US détaillées : 115 h. Les autres sont estimées en Story Points (voir backlog). Les heures et SP ne s’additionnent
pas.

### US01 — 19 h / 3 SP


| Tâche | Description | h |
| --- | --- | --- |
| T01 | Définir la structure des données d'une prestation. | 1 |
| T02 | Implémenter la récupération du catalogue. | 2 |
| T03 | Configurer les prestations initiales du garage. | 2 |
| T04 | Implémenter la logique de consultation des prestations. | 2 |
| T05 | Créer l'interface responsive de consultation. | 4 |
| T06 | Afficher les tarifs, les durées et les conditions de validation. | 2 |
| T07 | Gérer les états vides et les erreurs de chargement. | 1 |
| T08 | Réaliser les tests unitaires. | 2 |
| T09 | Réaliser les tests fonctionnels et responsive. | 2 |
| T10 | Effectuer la revue de code et la documentation. | 1 |

### US05 — 60 h / 13 SP


| Tâche | Description | h |
| --- | --- | --- |
| T01 | Définir la structure d'une réservation et ses statuts. | 3 |
| T02 | Implémenter la génération d'un identifiant unique. | 1 |
| T03 | Implémenter la validation finale des informations reçues. | 3 |
| T04 | Intégrer le moteur de vérification des disponibilités. | 4 |
| T05 | Implémenter la protection contre les réservations simultanées incompatibles. | 8 |
| T06 | Implémenter la règle de validation manuelle des interventions de plus d'une heure. | 3 |
| T07 | Implémenter la confirmation automatique des interventions éligibles. | 2 |
| T08 | Implémenter l'enregistrement de la réservation. | 4 |
| T09 | Créer l'interface de récapitulation. | 4 |
| T10 | Implémenter la soumission du formulaire. | 3 |
| T11 | Afficher le résultat et l'identifiant de réservation. | 3 |
| T12 | Gérer les erreurs et les conflits de disponibilité. | 3 |
| T13 | Prévoir le déclenchement de la notification de réservation. | 2 |
| T14 | Tester les règles de validation et les statuts. | 4 |
| T15 | Tester les réservations simultanées. | 5 |
| T16 | Réaliser les tests d'intégration et de bout en bout. | 5 |
| T17 | Effectuer la revue de code et la documentation. | 3 |

### US20 — 36 h / 8 SP


| Tâche | Description | h |
| --- | --- | --- |
| T01 | Évaluer et sélectionner un fournisseur de SMS. | 2 |
| T02 | Configurer l'accès sécurisé au service SMS. | 2 |
| T03 | Implémenter le composant d'intégration au service SMS. | 4 |

| Tâche | Description | h |
| --- | --- | --- |
| T04 | Définir le modèle de message de rappel. | 1 |
| T05 | Implémenter le calcul de la date d'envoi du rappel. | 2 |
| T06 | Implémenter le mécanisme d'exécution planifiée des rappels. | 5 |
| T07 | Vérifier le statut de la réservation avant l'envoi. | 2 |
| T08 | Empêcher les envois multiples d'un même rappel. | 3 |
| T09 | Enregistrer le résultat des tentatives d'envoi. | 2 |
| T10 | Gérer les erreurs et les nouvelles tentatives d'envoi. | 3 |
| T11 | Réaliser les tests unitaires des règles d'envoi. | 3 |
| T12 | Réaliser les tests d'intégration avec le fournisseur. | 3 |
| T13 | Tester les annulations et les changements de statut. | 2 |
| T14 | Effectuer la revue de code et la documentation. | 2 |

## 10. Planification


| Sprint | Objectif | US | SP | Transverse |
| --- | --- | --- | --- | --- |
| 1 | Fondations et sécurité | 6 | 25 | 26 h |
| 2 | Disponibilités et ressources | 3 | 26 | 4h |
| 3 | Réservation opérationnelle | 4 | 26 | 0h |
| 4 | Gestion quotidienne | 5 | 20 | 0h |
| 5 | Notifications, recette, livraison | 1 | 8 | 26 h |
| Total | 10 semaines | 19 | 105 | 56 h |
Chaque sprint dure deux semaines. La capacité réelle de l’équipe, les coûts et la date de livraison restent à confirmer.
Recette : vérifier réservation, absence de conflits, règles saisonnières, permissions et notifications.

## Hypothèses et arbitrages à valider

Marc doit valider les livrables et la priorisation. Le report de US14, US16, US17 et US21 n’est pas une suppression du
besoin client. Le catalogue, les durées variables, la priorité des réservations en ligne, le blocage des demandes en attente,
l’heure de dépôt, les retards > 15 min, les e-mails et SMS tardifs, le canal de fin d’intervention, la conservation RGPD et les
objectifs techniques restent à préciser. Les estimations ne sont pas des engagements.

## Contribution de l’IA et du groupe

IA : structuration des livrables, reformulation des besoins, propositions de règles, architecture, backlog, estimations et
planification ; synthèse du dossier. Groupe : entretien et notes client, arbitrage du maintien du MVP par le demandeur. Les
autres modifications et validations du groupe restent à documenter. Sources : briefing initial, compte rendu et annexe, dix
livrables Markdown et dossier consolidé.
