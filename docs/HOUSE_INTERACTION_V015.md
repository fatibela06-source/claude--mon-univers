# MON UNIVERS V0.1.5 — Maison habitable

## Fonctionnalités ajoutées
- Contrat de catalogue v4 : toits plats/inclinés, balcon et garde-corps.
- Validateur d'occupation de grille et de limites dans Unity et Godot.
- Porte interactive animée avec état ouvert/fermé.
- Générateur d'escalier placeholder en marches avec colliders.
- Catalogue synchronisé dans les ressources des deux moteurs.

## Règles
- Les ouvertures utilisent `wall_door` et `wall_window` à la place du mur plein.
- La porte s'anime sur charnière et expose `CanPass`/`can_pass` pour le contrôle de passage.
- Les escaliers sont des marches physiques simples, à tester avec le contrôleur de personnage.
- Le validateur vérifie l'occupation de cellules et les limites, pas encore les collisions polygonales arbitraires ni la stabilité structurelle.
- Les niveaux restent déterminés par `gridPosition.y`.

## Limites et validations restantes
- Compilation et intégration dans les éditeurs Unity/Godot non réalisées dans cet environnement.
- La navigation d'avatar sur les escaliers doit être vérifiée et ajustée.
- La porte nécessite d'être intégrée au système d'interaction contextuelle et aux permissions de visite.
- Le déplacement/suppression et undo/redo doivent être branchés au même journal de commandes.
- Les contrôles d'accès et la validation serveur seront nécessaires avant le multijoueur réel.
