# MON UNIVERS — prototype comparatif

Prototype de préproduction Unity / Godot pour Android et iOS. Cette archive contient des systèmes greybox et une première scène de démonstration ; elle ne constitue pas encore un jeu de production.

## Projets
- `godot/` : projet Godot 4.3, scène verticale principale et scripts GDScript.
- `unity/` : projet Unity 2022.3 LTS, scripts C# et tests EditMode NUnit.
- `assets/shared/` : catalogue partagé.
- `tests/` : tests Python et fixtures de sauvegarde v1/v2/v3.
- `docs/` : contrats, décisions et limites.

## Lancer
Ouvrir `godot/` dans Godot 4.3 et lancer `res://scenes/main.tscn`.
Ouvrir `unity/` dans Unity 2022.3 LTS. Les scripts Unity et les tests EditMode sont structurés en assemblies dédiées ; exécuter les tests depuis Test Runner.

## Contrôles Godot
- Déplacement : flèches ou ZQSD (AZERTY) / WASD (QWERTY).
- `F` : ouvrir / fermer la porte ; `E` : s'asseoir / se lever.
- `B` : activer le mode construction ; `1` à `4` : choisir un type de pièce ; `R` : tourner ; `C` : basculer la caméra.
- Clic gauche : placer une pièce en mode construction ; les boutons à l'écran permettent aussi de placer, annuler, rétablir, sauvegarder et charger.
- `Ctrl+Z` / `Ctrl+Y` : annuler / rétablir.

## Grille et rotation
`quarterTurns` est un pas de +90° autour de Y dans chaque moteur (horaire vu du dessus dans Unity, antihoraire dans Godot : voir `coordinateContract` du catalogue). Les coordonnées de grille sont entières ; la taille de cellule par défaut est 2 unités.

## Sauvegarde
Les deux moteurs écrivent le schéma canonique v4 et migrent les schémas v1, v2 et v3. Les dimensions géométriques des pièces proviennent du catalogue ; l'échelle racine est un multiplicateur neutre.

## Validation
Exécuter `python -m pytest -q` depuis `mon_univers_v01/`. La CI lance aussi l'analyse/import Godot et le smoke test headless. Les tests NUnit Unity sont présents avec leurs `.asmdef`; ils nécessitent une exécution dans Unity Test Runner ou un runner Unity configuré.

Les tests Python ne remplacent pas une validation d'exécution des moteurs. Les builds Android/iOS, la navigation physique complète et les animations finales ne sont pas encore validés.


## Validation gate
See `docs/VALIDATION_GATE_V0183.md`. A local pytest pass is not a substitute for Godot/Unity CI evidence. Engine jobs must be reported as NOT RUN until they execute successfully.


## V0.1.8.4 — Contrats multiplateformes
Voir `docs/CONTRACT_ALIGNMENT_V0184.md`.


## V0.1.9 — Serveur autoritaire et amélioration continue
- `docs/CORE_PRINCIPLES.md` : les 12 principes non négociables du jeu (CP-01 à CP-12).
- `server/` : domaine serveur en Python pur (comptes parent/enfants, missions et récompenses permanentes, amitiés à double validation parentale, visites, interactions prédéfinies sans chat libre, jetons signés). Testé par `tests/test_server_domain.py`.
- `tools/quality_gate.py` : tests + règles statiques + mutation smoke + baseline qui ne peut que s'améliorer. Voir `docs/CONTINUOUS_IMPROVEMENT.md`.
- `docs/IMPROVEMENT_LOG.md` : journal des itérations mesurées.
- Godot : pièces posées sur leur base, placement selon la normale de la surface, sol extérieur collisionnable.

## V0.1.9.1 — Godot exécuté pour la première fois
Import, smoke test de la scène et contrat de sauvegarde Godot 4.3 : PASS (local et CI). Unity, Android, iOS et appareils : NOT RUN. Voir `CHANGELOG.md`.
