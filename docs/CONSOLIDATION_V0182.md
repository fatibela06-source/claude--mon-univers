# V0.1.8.2 — Consolidation corrective

## Correctifs inclus
1. **Godot clavier** : `Input.get_vector` reçoit `ui_down` comme axe négatif Y et `ui_up` comme axe positif Y ; haut avance.
2. **Rotation** : convention positive Y commune aux scripts Unity et Godot. Unity EditMode teste les vecteurs transformés pour les quatre quarts de tour.
3. **Sauvegarde Unity** : schéma v4, coordonnées `int[3]`, conservation de `cellSize`, migrations v1 (position monde vers grille), v2 (coordonnées entières) et v3. Le champ v3 `worldScale` n'est pas réappliqué comme dimension de géométrie ; les dimensions du catalogue restent sur le mesh enfant. Les racines des pièces sont à l'échelle neutre.
4. **Assemblies Unity** : `MonUnivers.Runtime.asmdef` et `MonUnivers.EditModeTests.asmdef`, avec tests NUnit de migration v1/v2/v3.
5. **Godot scène** : mode construction, placement sur plan de grille, sélection de pièce, rotation, sauvegarde/chargement, annuler/rétablir et caméra isométrique indépendante ajoutés au prototype principal.
6. **Assise** : collision désactivée et déplacement verrouillé pendant l'assise ; ancrage sur le siège ; points d'approche dérivés de la géométrie du canapé et filtrés par distance / visibilité physique.
7. **UI Unity** : les clics/touches qui commencent au-dessus d'un contrôle UI sont ignorés par le contrôleur de placement.
8. **Documentation** : README réécrit sans sections répétées ; changelog sans ligne orpheline.

## Tests
- Tests Python : exécutés localement dans l'environnement de génération.
- Unity NUnit : trois tests de migration ajoutés, mais pas exécutés ici faute d'éditeur Unity.
- Godot : smoke test étendu pour vérifier l'assise, le verrouillage, construction, undo/redo, sauvegarde/chargement et bascule caméra. Le moteur Godot n'est pas disponible dans l'environnement de génération ; l'exécution doit être confirmée par CI.

## Limites
Le placement Godot utilise encore une intersection de rayon avec un plan horizontal, pas un éditeur architectural complet avec accrochage multi-niveaux. La navigation A*/NavMesh, les animations d'assise de production et le système multijoueur restent hors de cette consolidation.
