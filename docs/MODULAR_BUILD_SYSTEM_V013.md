# MON UNIVERS V0.1.3 — Construction modulaire

## Catalogue greybox commun

| pieceId | Dimensions de référence (m) | Usage |
|---|---:|---|
| wall | 2 × 2.6 × 0.25 | Mur standard |
| floor | 2 × 0.18 × 2 | Sol / plancher |
| door | 1 × 2.2 × 0.18 | Porte |
| window | 1.2 × 1.1 × 0.16 | Fenêtre |
| furniture | 1.2 × 0.8 × 0.8 | Meuble placeholder |
| block | 2 × 1 × 2 | Bloc générique |

Les identifiants sont contractuels et doivent rester identiques entre moteurs et sauvegardes. Les modèles greybox sont des boîtes primitives ; ils ne sont pas les assets artistiques finaux.

## Convention spatiale
- Cellule : 2 mètres.
- `gridPosition` (entiers) est la source de vérité.
- Position monde = `gridPosition * cellSize`.
- Rotation horaire vue du dessus : rotation Y négative par incréments de 90 degrés.
- La sauvegarde stocke `pieceId`, `gridPosition`, `quarterTurns` pour reconstituer l'orientation exacte.

## Parcours utilisateur
1. Entrer en mode construction.
2. Changer de type de pièce avec le bouton `Type`.
3. Orienter la pièce par pas de 90 degrés.
4. Vérifier la prévisualisation.
5. Poser, annuler, rétablir ou sauvegarder.

## Limites connues V0.1.3
- Validation de placement par occupation de cellule, pas encore par volumes orientés complets.
- Les portes et fenêtres sont des pièces indépendantes, pas encore des ouvertures découpées dans les murs.
- Les étages sont possibles via la coordonnée Y, mais les escaliers et contraintes structurelles ne sont pas encore implémentés.
- La scène Unity doit encore être assemblée et testée dans l'éditeur.
- Compilation Godot/Unity non effectuée dans cet environnement.

## Critères de sortie du prochain jalon
- Placement de plusieurs types sur plusieurs niveaux.
- Déplacement/suppression ajoutés à l'historique undo/redo.
- Collision volumétrique et limites du terrain.
- Fixtures de sauvegarde chargées identiquement par les deux moteurs.
- Tests manuels tactiles Android et iOS.
