# Processus d'évaluation et d'amélioration continue

Objectif : chaque itération laisse le projet **mesurablement meilleur** et ne peut pas régresser
sans que ce soit visible. Tout repose sur `python tools/quality_gate.py`.

## Boucle (à chaque itération)
1. **Mesurer** : `python tools/quality_gate.py` → `reports/quality_report.md`.
2. **Comparer** à `quality/baseline.json` : le nombre de tests, de règles et le score de mutation
   ne peuvent que monter ; les défauts statiques et les tests en échec ne peuvent que baisser.
3. **Corriger la cause, pas le symptôme** : pour chaque défaut trouvé (revue, CI, appareil),
   ajouter (a) une règle dans `tools/static_checks.py` ou un test, (b) la correction.
4. **Tester les tests** : `tools/mutation_smoke.py` casse volontairement les règles critiques du
   serveur. Un mutant survivant = un test manquant, à ajouter avant de continuer.
5. **Protéger le cœur** : `tests/test_core_principles.py` fait échouer toute dérive vis-à-vis de
   `docs/CORE_PRINCIPLES.md` (pas de chat libre, serveur autoritaire, parent obligatoire, etc.).
6. **Consigner** : `python tools/quality_gate.py --update-baseline --log "ce qui a changé"`
   (refusé si une régression existe) alimente `docs/IMPROVEMENT_LOG.md`.

## Leçon du premier vrai run Godot (2026-12-20)
Les 118 tests Python étaient verts alors que la scène Godot ne se chargeait pas. Godot sort avec le code 0
après une erreur d'analyse, et un plantage dans un test asynchrone bloque le processus. Règles qui en
découlent : le statut d'un moteur vient du **journal** (`tools/check_engine_log.py`) et pas du code de
sortie ; tout test moteur a un chien de garde et un `timeout` ; un `PASS` exige le marqueur de réussite.

## Ce que le gate ne peut PAS prouver
Le gate vérifie ce qui s'exécute en Python et des règles statiques. Les étapes ci-dessous restent
`NOT RUN` dans le rapport tant que leur CI/appareil n'a pas réellement tourné :
tests NUnit Unity, builds Android/iOS, benchmark sur appareils (Godot headless est exécuté dès que `GODOT_BIN` est défini ou que la CI tourne).
Un `NOT RUN` n'est jamais converti en `PASS` à la main (CP-12).

## Définition de « terminé » pour une fonctionnalité
- Une règle du cœur ou un besoin documenté la justifie.
- Elle a des tests exécutables (pas des recherches de texte) et le gate est vert.
- Elle respecte le contrat partagé (catalogue, sauvegarde v4, rotation) pour Godot ET Unity.
- Son statut moteur est consigné (`PASS` avec preuve CI, sinon `NOT RUN`).
