# Journal d'amélioration continue

Chaque ligne est écrite par `python tools/quality_gate.py --log "ce qui a changé"` après un gate vert.
Les défauts historiques et la règle qu'ils ont produite sont listés dans `tools/static_checks.RULES`.

| Date | Changement | Tests Python | Défauts statiques | Mutants tués |
|---|---|---|---|---|
| 2026-12-20 | v0.1.9 : serveur autoritaire, quality gate, correctifs Godot | 118 | 0 | 100 % |
| 2026-12-20 | premiers vrais runs Godot 4.3 : 2 erreurs d'analyse corrigées, look_at, watchdog, contrôle du journal moteur | 121 | 0 | 100 % |
