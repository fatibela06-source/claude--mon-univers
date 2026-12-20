# Plan d'implémentation technique — V0.1

## Architecture cible

### Client mobile
- Moteur 3D : Unity ou Godot (choix après benchmark).
- Contrôleur d'avatar : déplacement, orientation, animations et interactions.
- Caméra : troisième personne et isométrique, commutation sans rechargement de scène.
- Éditeur de construction : placement, rotation, suppression, annuler/rétablir, grille optionnelle.
- Persistance : sérialisation versionnée des constructions.
- Interface : commandes tactiles, menus contextuels, zones tactiles confortables.

### Backend (hors première preuve moteur)
- API Python/FastAPI.
- PostgreSQL.
- Authentification parent et profils enfants.
- Permissions d'amitié et de visite validées côté serveur.
- Missions, soumissions, validation parentale et récompenses.
- État multijoueur synchronisé côté serveur.

Ne pas intégrer de chat libre. Ne pas faire confiance au client pour attribuer une récompense, accepter une visite ou modifier les droits d'une maison.

## Sprints

### Sprint 0 — Baseline comparable
Livrables : deux scènes de quartier équivalentes, caméra, avatar placeholder, build Android de chaque moteur, configuration iOS documentée.

### Sprint 1 — Contrôles et caméra
Livrables : joystick virtuel, rotation caméra au toucher, zoom, bascule troisième personne/isométrique, commandes clavier/souris pour tests desktop.

### Sprint 2 — Construction
Livrables : placement de blocs/modules, rotation par pas de 90 degrés, suppression, annuler/rétablir, sauvegarde JSON locale versionnée.

### Sprint 3 — Interactions de quartier
Livrables : deux avatars simulés, interaction de porte, machine à états de visite, refus et fin de visite.

### Sprint 4 — Tranche verticale parent-enfant
Livrables : API de mission, soumission enfant, validation parentale, attribution serveur d'une récompense permanente.

### Sprint 5 — Stabilisation
Livrables : profils de performance, tests de reconnexion, tests de permissions, rapport comparatif et recommandation moteur.

## Critères de benchmark
Mesurer sur les mêmes scènes, assets, résolution et appareils :
- FPS médian et 1% low après échauffement.
- Temps de chargement initial et mémoire au repos/en charge.
- Batterie et température sur une session de 15 minutes.
- Taille du build et temps de compilation.
- Stabilité, crashs et qualité du rendu.
- Facilité d'implémenter caméra, tactile, construction et sauvegarde.
- Effort d'intégration multijoueur et pipeline iOS/Android.

Ne pas déclarer un moteur gagnant sur la seule base de FPS dans l'éditeur desktop.
