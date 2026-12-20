# V0.1.8.1 — Correctifs d'audit et validation renforcée

## Correctifs
- Suppression des déclarations répétées du signal `door_state_changed` et des émissions répétées.
- Réécriture du smoke test Godot : suppression des déclarations locales dupliquées et vérification du catalogue v4.
- Le smoke test instancie la scène, vérifie la caméra détachée, ouvre la porte, vérifie l'émission unique du signal, teste la connectivité des pièces et déclenche assis/debout près du canapé.
- Ajout de tests Python de régression pour éviter le retour des duplications et vérifier que le smoke test couvre la chaîne verticale.

## Résultats exécutés dans cet environnement
- `python -m pytest -q` : 29 tests réussis.
- Archive ZIP : intégrité vérifiée.
- Godot 4.3 et Unity Editor ne sont pas installés dans cet environnement; l'analyse GDScript headless et la compilation Unity n'ont donc pas été exécutées localement. La CI GitHub est configurée pour les exécuter après push.

## À ne pas confondre
Les tests Python valident les contrats et les gardes de régression; ils ne remplacent pas l'exécution du projet dans Godot/Unity. Le smoke test Godot est maintenant mieux ciblé, mais son résultat doit encore être confirmé par le runner CI équipé de Godot 4.3.
