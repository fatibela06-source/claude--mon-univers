# MON UNIVERS V0.1.4 — Éditeur architectural

## Modèle de construction
Le catalogue partagé `assets/shared/catalog/build_catalog_v3.json` définit les IDs, dimensions et types.
Les deux moteurs utilisent la même convention : cellule de 2 m, `gridPosition` entière et rotation horaire vue du dessus (Y négatif).

## Ouvertures intégrées
`wall_door` et `wall_window` sont des variantes de mur avec des volumes composés. Elles remplacent un mur plein : la porte ou la fenêtre ne flotte pas devant un mur intact.
Les pièces `door` et `window` restent des éléments de détail/compatibilité et ne doivent pas être utilisées pour simuler une ouverture dans un mur plein.

## Étages
La coordonnée Y de `gridPosition` identifie le niveau. Les planchers sont placés à chaque niveau. `stair` est un placeholder de volume pour le raccord vertical : le maillage d'escalier praticable, garde-corps, paliers et validation de circulation restent à produire.

## Limites de cette version
- Le catalogue et les fabriques produisent des primitives greybox.
- Le contrôle d'occupation et la validation de support ne sont pas encore un solveur architectural complet.
- La collision de placement doit encore tester les volumes orientés et les intersections.
- Les ouvertures sont géométriquement représentées par des assemblages de boîtes, pas par une découpe booléenne de maillage.
- Le rendu, l'assemblage des scènes et la compilation dans Unity/Godot restent à vérifier dans les éditeurs.
