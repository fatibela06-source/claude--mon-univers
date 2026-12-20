# V0.1.7 — Avatar et interactions contextuelles

## Fonctionnement
L'enfant sélectionne un objet. Le système vérifie son état, sa capacité et les
cellules d'approche accessibles. Il choisit un point d'approche déterministe,
puis fournit au moteur l'ancre et l'animation à jouer.

| Objet | Activité | Animation de référence |
|---|---|---|
| Canapé / chaise | S'asseoir | `sit_down` |
| Ordinateur | Utiliser | `type_at_desk` |
| Cuisinière | Cuisiner | `cook_at_stove` |
| Plante | Jardiner | `water_plant` |
| Borne d'arcade | Jouer | `play_arcade` |
| Établi | Fabriquer | `workbench_use` |
| Lit | Se reposer | `lie_down` |

## Règles
- L'avatar doit disposer d'un point d'approche accessible.
- Aucun déclenchement d'animation à distance.
- Les places sont limitées par la capacité de l'objet.
- L'enfant déclenche explicitement chaque activité et peut l'annuler.
- Une interaction bloquée ou occupée ne démarre pas.

## Limites
La navigation A*/NavMesh, le rig et les animations finales, l'alignement
cinématique, la synchronisation réseau et l'intégration en scènes restent à faire.
Les scripts Godot/Unity sont des références non compilées. Les tests Python
valident la logique de planification, pas le déplacement 3D réel.

## Intégration suivante
Générer les points d'approche selon la géométrie et l'orientation des objets,
brancher le planificateur à NavigationAgent3D / NavMeshAgent, gérer l'annulation,
puis réserver/libérer les places côté serveur en multijoueur.
