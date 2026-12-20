# Changelog

## 0.1.1 — durcissement benchmark et fondations
- Convention de déplacement Godot corrigée; gravité ajoutée aux contrôleurs.
- Convention de rotation horaire unifiée.
- Sauvegarde v2 basée sur coordonnées entières, validation et migration documentées.
- Matrice appareils, protocole scripté, CSV brut et temps de développement ajoutés.
- Structure de dépôt, versions moteurs, CI et cadrage sécurité enfant ajoutés.

## V0.1.2 — Vertical slice greybox
- Enrichissement du prototype Godot : contrôles desktop/tactiles, caméras, aperçu de construction, grille, rotation, undo/redo et sauvegarde locale de test.
- Ajout Unity BuildPlacementController et AvatarPlaceholderAnimator.
- Ajout du document d'état et des limites connues.

## V0.1.3 — Construction modulaire greybox
- Ajout du catalogue partagé wall/floor/door/window/furniture/block.
- Ajout d'une fabrique de pièces Godot et Unity.
- Ajout de la sélection de type, placement, rotation, undo/redo et sauvegarde typée côté Godot.
- Ajout des dimensions de référence et de la convention spatiale dans la documentation.
- Les primitives restent des placeholders ; pas de compilation moteur réalisée.


## V0.1.4
- Ajout d'un catalogue architectural partagé v3.
- Ajout de variantes de murs avec ouvertures intégrées (porte/fenêtre).
- Ajout d'un système de création de pièces architecturales greybox pour Godot et Unity.
- Ajout d'un contrat de grille, d'étages et de limites communes.

## V0.1.5
- Catalogue architectural v4 : toits, balcon et garde-corps.
- Ajout de validateurs de placement par occupation de grille et limites dans Unity/Godot.
- Ajout de portes interactives animées.
- Ajout de générateurs d'escaliers placeholder avec collisions.
- Ajout de tests du contrat architectural et de documentation de la maison habitable.

## V0.1.6 — Room recognition (prototype)
- Added deterministic grid flood-fill room detector in Python, Godot and Unity reference implementations.
- Added door-state connectivity, stable room IDs, bounds, optional room classification and contextual activity tags.
- Added automated room detection tests and integration/limitation documentation.
- Engine scripts remain uncompiled; no mobile build or in-engine navigation validation is claimed.

## V0.1.7 — Avatar interactions
- Added contextual interaction planning, reachable approach selection, capacity checks and state transitions.
- Added Python, Godot and Unity reference implementations and tests.
- Navigation, animations, scene integration and mobile builds remain unverified.

## V0.1.8 — Consolidation
- Fixed Godot catalog schema check (v4), reserved `signal` identifier and added a door state signal.
- Replaced Unity's nonexistent `Vector4Int` with a serializable integer bounds struct.
- Unified Unity rotation through `ArchitecturalBuildSystem.GridRotation`; added vector-based parity tests.
- Reworked Unity save schema v3 with integer coordinate arrays, world scale, v1/v2 migration and catalog-wide known IDs; wired save/restore into build placement controller.
- Replaced the Godot demo scene controller with a playable room slice: detached camera rig, responsive anchored UI, wall/interactive door, room detection, sofa and sit/stand interaction.
- CI now runs pytest, Godot editor script analysis/import and a Godot headless vertical-slice smoke test. Unity editor compilation remains dependent on a licensed Unity runner.



## V0.1.8.1 — Audit fixes
- Removed duplicate Godot door signal declarations/emissions and duplicate smoke-test declarations.
- Expanded headless smoke test to exercise door, room connectivity, and sofa sit/stand flow.
- Added Python regression guards. Local engine execution remains pending.

## V0.1.8.2 — Consolidation corrective
- Corrected Godot up/down controls and bound Z/Q/S/D physical keys; added build mode, piece selection, placement, save/load, undo/redo and independent isometric camera.
- Locked avatar movement/collision while seated; derived sofa approach candidates from geometry and physical line-of-sight checks.
- Unified Unity/Godot rotation to positive Y and added expected-vector NUnit tests.
- Added Unity save schema v4 with v1/v2/v3 migrations, array coordinates and catalogue-authoritative piece dimensions.
- Added Unity runtime/EditMode assembly definitions, UGUI dependency and UI pointer filtering for placement.
- Rewrote README and added `docs/CONSOLIDATION_V0182.md`.

## V0.1.8.3 — Validation gate candidate
- Replaced source-text regression checks with executable Python behavior tests.
- Reworked Godot headless smoke test to collect failures and exit non-zero.
- CI now uploads JUnit and engine logs; Unity EditMode job is explicitly conditional on configured credentials.
- No GitHub Actions run is claimed by this package.
- Removed remaining source-text assertions from Python catalog/parity tests; added executable rotation reference tests and engine-side factory parity tests.

## V0.1.8.4 — Cross-engine contract alignment candidate
- Added Unity UI assembly reference and adjusted EditMode test assembly references.
- Unified Godot save output and migration normalization on schema v4; added shared v4 fixture consumed by Godot/Unity tests.
- Corrected physical WASD positions for ZQSD and clarified engine-native positive-Y rotation semantics.
- Connected Godot grid footprint validation and screen-ray placement; corrected base-origin piece positioning and save node ownership.
- Added Unity footprint collision checks and transparent ghost rendering.
- Engine execution remains NOT RUN until actual CI jobs complete.


## V0.1.9 — Serveur autoritaire et boucle d'amélioration continue (candidate)
- Added `docs/CORE_PRINCIPLES.md` (CP-01..CP-12) and `tests/test_core_principles.py`.
- Added `server/` (accounts, missions/rewards, friendships, visits, predefined interactions, signed tokens) with 28 executable tests; no free-text channel exists (CP-05).
- Added `tools/static_checks.py` (20 rules, each born from a real past defect, each with a detection test), `tools/mutation_smoke.py` (19 mutants on server rules) and `tools/quality_gate.py` (baseline ratchet, NOT RUN engine statuses, report in `reports/`).
- Fixed drift: engine copies of the shared catalogue were out of sync with `assets/shared` (rule JSON-002).
- Godot: piece origin is now the piece base in the factory actually used by the scene (v0.1.8.4 changelog claimed this but only changed the unused architectural factory); placement uses the surface normal; collidable outdoor ground added; smoke test asserts ground-level placement.
- CI runs the quality gate and uploads its report. Engine execution (Godot headless, Unity EditMode, builds, devices) remains NOT RUN until real runs exist.


## V0.1.9.1 — First real Godot 4.3 runs (CI + local)
- First execution of Godot ever: the CI run on v0.1.9 exposed two parse errors (`prototype.gd:452` `delta`, `save_contract_smoke.gd:12` `ok`), which made the main scene unloadable; both fixed with explicit types.
- Fixed `look_at` being called on a camera not yet in the tree (`prototype.gd`).
- Godot exits 0 even after script parse errors, and a script error inside the async smoke test hung the job indefinitely. Added `tools/check_engine_log.py` (fails on SCRIPT/Parse/SMOKE errors, requires the PASS marker, ignores only the known dummy-renderer noise), a 60 s watchdog in the smoke test, `timeout` on every Godot CI step and `timeout-minutes: 15`.
- `quality_gate.py` now runs Godot when `GODOT_BIN` or `godot` is available and derives PASS/FAIL from the log, not from the exit code. Unity, Android, iOS and devices remain NOT RUN.
