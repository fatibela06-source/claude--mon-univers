# MON UNIVERS V0.1.2 — état d'implémentation

## Ajouts de cette itération

- Godot : prototype gris procédural avec quartier, avatar placeholder, joystick tactile, rotation caméra par glissement, zoom molette desktop, bascule troisième personne/isométrique, prévisualisation fantôme, validation simple du placement, rotation 90°, suppression logique via undo/redo, sauvegarde/restauration locale.
- Unity : contrôleur de placement avec grille, prévisualisation, validation, rotation, undo/redo ; animation placeholder procédurale de l'avatar.
- Contrôles desktop : clavier pour déplacer, clic pour poser, bouton droit/glissement pour orienter la caméra, molette pour zoomer.

## Limites connues à ne pas masquer

- Le zoom par pincement multi-touch, le pan isométrique borné et la collision robuste de caméra restent à terminer/valider.
- La validation de placement est un contrôle de grille et d'occupation simplifié ; ce n'est pas encore un système de collision volumétrique complet.
- Le système d'annulation couvre l'ajout dans cette tranche, pas encore toutes les opérations de suppression/déplacement.
- La sauvegarde Godot de cette scène greybox utilise un sous-ensemble `block` du schéma v2. Le chargeur/serializer partagé complet reste à connecter au runtime de la scène.
- Les projets ne sont pas compilés ici : aucune affirmation de build réussi. Unity Editor et Godot ne sont pas installés dans l'environnement d'exécution.
- Unity n'a pas encore de scène de démonstration complète ni de prefab/asset final ; les scripts doivent être reliés dans l'éditeur.

## Prochaine tranche

1. Finaliser zoom pinch et pan isométrique.
2. Faire correspondre les formats JSON inter-moteurs, notamment `gridPosition` sous forme de tableau.
3. Compléter les tests de sérialisation et fixtures communes.
4. Ajouter le test réseau WebSocket minimal et l'interpolation.
5. Importer un jeu d'assets communs et exécuter le parcours benchmark sur appareils réels.
