# Gestion SP — XI PROJECT • FIFA 27  (by ¡BooP!)

Bot Discord (discord.py 2.4+, SQLite) qui gère les disponibilités du Club Pro **XI PROJECT**, en fuseau **Europe/Paris**.

## Arborescence
```
gestion-sp/
├── bot.py              # point d'entrée, sync des commandes /, statut Streaming, logs
├── formations.py       # postes + formations (extensible)
├── pitch.py            # image du terrain (Pillow)
├── compo.py            # accès base : profils, compositions
├── config.py           # valeurs par défaut (textes, horaires…) modifiables ensuite via /panel
├── database.py         # SQLite (aiosqlite) + réglages persistants
├── utils.py            # temps Paris, embeds signés « by ¡BooP! », aperçu + confirmation
├── cogs/
│   ├── availability.py # /dispo_semaine /dispo_jour /dispo_supprimer /rapport + boutons ✅/❌
│   ├── scheduler.py    # rappel 13h, clôture 16h, sanctions, kick, cycle hebdo + rattrapage
│   ├── members.py      # /absence /absence_annuler /paypal /sanctions /sanction_retirer /exempt
│   ├── profiles.py     # /monprofil /profil_joueur /profil_modifier
│   ├── compositions.py # compositions interactives, confirmations, sanctions de 18h
│   ├── help.py         # /help adapté au niveau (membre / staff / admin)
│   ├── messaging.py    # /dm (tous / rôle / personne) et /annonce, avec aperçu
│   ├── support.py      # MP -> ticket staff, /repondre, /fermer_ticket
│   └── panel.py        # /panel (contrôle total) + /installer_logs
├── data/               # base gestion_sp.db (créée au 1er lancement)
├── requirements.txt  .env.example  env_a_remplir.txt  README.md
```

## Installation
1. `pip install -r requirements.txt`
2. Copie `.env.example` en `.env`, remplis `DISCORD_TOKEN` (voir `env_a_remplir.txt`).
3. `python bot.py`

## Configuration Discord
**Intent privilégié (portail développeur) :** *Server Members Intent* uniquement (Message Content inutile).

**Invitation :** scopes `bot` + `applications.commands`.

**Serveur principal XI PROJECT** — permissions du bot : Voir les salons, Envoyer des messages, Intégrer des liens, Lire l'historique, Expulser des membres (kick), Changer le pseudo.
Le rôle du bot doit être **au-dessus** des rôles des joueurs (sinon le kick échoue).

**Serveur de logs** — permissions : Gérer les salons (pour `/installer_logs`), Envoyer des messages, Créer des fils publics, Envoyer dans les fils, Gérer les fils.

### Mise en route
1. Invite le bot sur les **deux** serveurs et lance-le.
2. Sur le serveur de logs : `/installer_logs` → crée la catégorie privée avec les salons dédiés : disponibilités, rappels/MP, clôtures/sanctions/kicks, absences, tickets/support, commandes/erreurs, rapports par jour, + `tickets-staff`.
3. Sur le serveur XI PROJECT : `/panel` → **Salons** (dispos + général) et **Rôles** (joueurs suivis ; sans rôle joueurs, tous les membres non-bots sont suivis).
4. Sur le serveur de logs : `/panel` → **Rôles** → rôle staff (peut répondre aux tickets).
5. Test : `/dispo_semaine` → aperçu → Valider.

## Fonctionnement
- **Jours :** Dimanche→Jeudi (modifiable). Boutons ✅ Accepter / ❌ Refuser par jour, changement d'avis possible.
- **Verrouillage :** dès 16h00 le jour même, boutons désactivés et clic refusé (message « fermé »).
- **13h00 :** MP + message salon général aux membres sans réponse. **16h00 :** MP + message de clôture, 1 sanction (hors absents/exemptés), **kick à 3 sanctions** avec MP expliquant la raison (sanctions remises à zéro après le kick).
- **Cycle :** publication auto dimanche 00:00, suppression auto à la fin du jeudi (**vendredi 00:00**, car « jeudi soir 00h00 » = minuit après le jeudi ; sinon le jeudi serait supprimé avant d'avoir lieu — réglable dans `/panel` ➜ Horaires ➜ Cycle). **Rattrapage** si le bot a été arrêté. Au tout premier démarrage, le bot mémorise la semaine en cours sans publier ; utilise `/dispo_semaine` pour la semaine courante.
- **Jour déjà passé à la création :** aucun rappel ni sanction rétroactif.
- **Support MP :** accueil → demande (1 phrase) → « oui/non » → ticket (fil dans `tickets-staff`) → échanges bidirectionnels (boutons Répondre/Fermer ou `/repondre`, `/fermer_ticket`).
- **Aperçu + Valider/Annuler** avant toute publication ou action importante.
- **Signature** `by ¡BooP!` sur tous les embeds.
- **Statut Streaming** et identité (nom/surnom) modifiables dans `/panel` (changement du nom d'utilisateur limité par Discord).

## Commandes
`/panel` `/installer_logs` `/dispo_semaine` `/dispo_jour` `/dispo_supprimer` `/rapport` `/absence` `/absence_supprimer` `/paypal` `/sanctions` `/sanction_ajouter` `/sanction_retirer` `/exempter` `/prendre_ticket` `/repondre` `/fermer_ticket` `/dm` `/annonce` `/help`

Synchronisation : globale par défaut. `SYNC_GUILD_IDS` = synchro instantanée par serveur (les commandes globales sont retirées pour éviter les doublons).

## Aide, visibilité des commandes et rapports
- `/help` : un membre voit uniquement ses commandes ; le staff et les administrateurs voient **toutes** les commandes (celles réservées aux administrateurs sont signalées).
- Les commandes staff sont masquées pour les membres sans la permission « Gérer le serveur » ; `/panel` et `/installer_logs` sont réservées aux administrateurs. Pour qu'un rôle staff sans cette permission voie les commandes : Paramètres du serveur → Intégrations → Gestion SP → choisir la commande → autoriser le rôle. Les vérifications sont aussi faites côté bot.
- **Rapport par jour :** posté dans le salon des rapports à l'heure de clôture (16h00).
- **Rapport global de la semaine :** posté dans le salon des rapports juste avant la suppression hebdomadaire (vendredi 00h00) : résumé par jour, bilan des sanctions, détail par joueur.

## Tickets : prise en charge et mention
- À l'ouverture d'un ticket, le bot poste une alerte dans le **salon des tickets** (serveur de logs) avec une mention (**@everyone par défaut**).
- Le ticket reste « en attente » jusqu'à ce qu'un staff clique sur **Prendre en charge** (ou `/prendre_ticket`). Après aperçu et validation, le joueur reçoit un MP : « {pseudo} a pris ton ticket en charge ».
- Répondre au joueur (`/repondre` ou bouton Répondre) n'est possible qu'après la prise en charge. Fermer est toujours possible.
- La mention se change dans `/panel` → Rôles → « Mention à l'ouverture d'un ticket » : un rôle au choix, **@everyone** ou **aucune mention**.
- Le bot doit avoir la permission **Mentionner @everyone, @here et tous les rôles** dans le salon des tickets.

## Sanctions : salon et message
- Salon réglable dans `/panel` → Salons → « Salon des sanctions » (s'il est vide, le salon général est utilisé).
- À la fermeture de chaque jour (16h00), seuls les membres **sans réponse pour ce jour-là** (hors absents et exemptés) reçoivent 1 sanction. Répondre le lundi n'empêche pas d'être sanctionné le mardi.
- Le message mentionne chaque sanctionné avec son total (ex. « @pseudo — 2/3 »), puis une phrase invitant à écrire au bot en message privé en cas d'erreur.
- À 3 sanctions : MP avec la raison et le détail, puis expulsion. Le membre expulsé apparaît dans le message sans mention (il a quitté le serveur).
- Textes modifiables dans `/panel` → Messages ; publication désactivable dans Fonctionnalités.

## Absences et sanctions manuelles
- `/absence_supprimer` (tout le monde) : choisir une absence dans la liste proposée, ou laisser vide pour supprimer toutes ses absences à venir. Journal : `logs-absences`.
- `/sanction_ajouter` (staff) : sanction avec motif, MP au joueur, message dans le salon des sanctions ; au seuil, expulsion avec MP. `/sanction_retirer` (staff) : retire des sanctions, MP au joueur. Journal : `logs-clotures-sanctions-kicks`.
- Dans `/panel` : textes des MP (Messages), activation « Sanctions manuelles (commandes) » (Fonctionnalités).

## Profils joueurs et compositions (nouveau)
- `/monprofil` (tout le monde) : poste principal + jusqu'à 4 postes secondaires, maîtrise de ⭐ à ⭐⭐⭐⭐⭐. Staff : `/profil_joueur`, `/profil_modifier`, ou `/panel` ➜ Compositions ➜ Profils joueurs.
- `/composition` (staff / rôle coach) : éditeur à menus et boutons (formation, titulaires, remplaçants, suggestion, validation, publication, historique, annulation). Seuls les joueurs ayant **accepté** ce jour-là (et non absents) sont proposés ; un joueur ne peut occuper qu'un poste.
- **16h00** : le bot crée le brouillon du jour, publie le panneau « Composition à préparer » (mention du rôle coach/staff) ; une composition **validée** est publiée automatiquement avec l'image du terrain, les joueurs reçoivent un MP et des boutons ✅ / ❌. Une composition non terminée peut être publiée plus tard (publication manuelle).
- **18h00** (limite de confirmation, au moins `délai minimum` après la publication) : les sélectionnés sans réponse reçoivent **1 sanction** dans la table `sanctions` existante (même seuil, exemptions, absences, expulsion). Contrainte `UNIQUE(user_id, day_id)` respectée : jamais deux sanctions pour une même journée. Un refus est une réponse : aucune sanction.
- Tout est enregistré en base (compositions, slots, réponses, historique, état du traitement) : les boutons restent actifs après redémarrage, un traitement interrompu est repris sans double sanction.
- `/panel` ➜ Gestion des compositions : système, sanctions, notifications, horaires, délai minimum, effectifs, salons (publication, confirmations, logs), rôle coach.
- Logs : `logs-compositions` (créé par `/installer_logs`).
- Nouvelle dépendance : **Pillow** (image du terrain ; sans elle, tout fonctionne sans image).
