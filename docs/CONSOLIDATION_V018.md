# V0.1.8 — Consolidation and vertical slice

## Fixes
- Godot architectural catalog loader expects schema v4; the room detector no longer uses the reserved identifier `signal`.
- Door emits `door_state_changed(is_open)` and room connectivity refreshes from its state.
- Unity room bounds use a serializable integer bounds struct, not nonexistent `Vector4Int`.
- Unity build pieces use one `GridRotation` function. Vector tests verify all four quarter-turn results.

## Unity save schema v3
- Integer coordinate array `[x,y,z]`, float scale array `[x,y,z]`, and saved `cellSize`.
- Migration from v1 array-position saves and v2 `Vector3Int` saves.
- Known IDs come from the complete modular catalog.
- BuildPlacementController restores at startup and persists after place, undo and redo.

## Godot vertical slice
The main scene creates a small furnished room with a wall opening and hinged door. The door toggles open/closed and updates detected-space connectivity. The avatar can approach and sit on the sofa. Camera rig is a sibling of the avatar; UI uses viewport anchors and containers.

## Verification status
- Python contract suite executed locally.
- Godot parser/import and headless scene smoke test are in CI but were not run locally because the Godot binary download failed.
- Unity C# compilation and Play Mode were not run; the repository includes an EditMode vector test for Unity's actual quaternion transform.
- Greybox art and placeholder sit pose only; not production animation.
