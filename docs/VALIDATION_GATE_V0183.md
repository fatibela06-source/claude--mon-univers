# Validation gate — candidate V0.1.8.3

## Method change
- Python regression tests execute the Python room detector, interaction planner and quarter-turn reference implementation; they do not claim to execute C# or GDScript.
- The previous source-text-only regression assertions were removed from the two
  consolidation test modules and replaced with runtime behavior checks.
- Godot headless smoke checks now accumulate failures and explicitly call
  `quit(1)` on failure or `quit(0)` on success; no GDScript `assert` is used.
- GitHub Actions stores JUnit XML and engine logs as downloadable artifacts.
- Unity EditMode includes runtime factory catalogue/transform tests and is conditional on `UNITY_CI_ENABLED=true` and the required
  Unity license secrets. If not configured, the job is skipped and must be
  reported as NOT RUN, not PASS.

## Local execution evidence
Python test command: `python -m pytest -q`
Result: see the run result generated during packaging. This is local execution,
not a GitHub Actions run.

## CI evidence status
GitHub Actions run URL: NOT AVAILABLE — no repository remote or workflow run
was supplied to this environment.
Commit SHA: NOT AVAILABLE.
Godot engine execution in this environment: NOT RUN — Godot 4.3 binary is not
installed here.
Unity EditMode execution in this environment: NOT RUN — Unity Editor/license
is not installed/configured here.

## Release rule
No engine is declared validated until its actual CI job has completed with a
successful exit code and its evidence artifact is retained.
