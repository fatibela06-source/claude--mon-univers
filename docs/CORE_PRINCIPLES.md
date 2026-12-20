# MON UNIVERS — principes du cœur du jeu (non négociables)

Extraits des documents fondateurs (`README`, `IMPLEMENTATION_PLAN`, `PRIVACY_AND_CHILD_SAFETY`, `DECISIONS`).
Chaque principe a un identifiant `CP-xx`. Les tests `tests/test_core_principles.py` et la règle
`CORE-*` du quality gate échouent si le code s'en écarte. Toute évolution d'un principe exige
une décision écrite dans `DECISIONS.md`.

| ID | Principe | Où il est garanti |
|---|---|---|
| CP-01 | Jeu mobile (Android et iOS) de quartier familial : avatar, maison, quartier, construction libre. | Scène Godot/Unity, catalogue partagé |
| CP-02 | Deux caméras sans rechargement de scène : troisième personne et isométrique. | `prototype.gd`, `CameraModeSwitcher.cs` |
| CP-03 | Construction modulaire sur grille entière, rotation par quarts de tour, annuler/rétablir, sauvegarde versionnée. | catalogue v4, schéma de sauvegarde v4 |
| CP-04 | La grille entière `gridPosition` est la source de vérité ; la position monde est dérivée. | décision D-004 |
| CP-05 | **Aucun chat libre.** Seules des interactions prédéfinies (emotes, phrases fixes) existent. | `server/interactions.py` |
| CP-06 | **Le client propose, le serveur dispose** : récompenses, visites, amitiés et droits de maison sont décidés côté serveur uniquement. | `server/` |
| CP-07 | Un parent possède le compte ; les enfants ont des profils. Les actions sensibles exigent la validation parentale. | `server/accounts.py`, `server/missions.py` |
| CP-08 | Minimisation des données : pseudonymes, aucune adresse, école ou géolocalisation, aucun SDK publicitaire/analytique tiers. | `PRIVACY_AND_CHILD_SAFETY.md`, règle `CORE-NO-TRACKING` |
| CP-09 | Les récompenses sont permanentes, attribuées une seule fois (idempotence) et jamais par le client. | `server/missions.py` |
| CP-10 | Les activités d'avatar (s'asseoir, cuisiner…) sont des possibilités déclenchées explicitement par l'enfant, jamais automatiques. | `core/interaction_system.py` |
| CP-11 | Aucun moteur n'est déclaré gagnant sans mesures sur appareils réels (pas de FPS d'éditeur). | `benchmark/PROTOCOL.md` |
| CP-12 | Honnêteté de validation : ce qui n'a pas été exécuté est déclaré `NOT RUN`. | `tools/quality_gate.py` (statut des moteurs) |

## Ce qui est volontairement hors périmètre
Monétisation, publicité, chat libre, contenu généré par les utilisateurs partagé sans modération,
profil public d'un enfant, géolocalisation.
