using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

[Serializable] public class BuildItemData {
    public string pieceId;
    public int[] gridPosition = new int[3];
    public float[] scaleMultiplier = new float[3] {1f,1f,1f};
    public int quarterTurns;
}
[Serializable] public class BuildSaveData {
    public int schemaVersion = 4;
    public float cellSize = 2f;
    public List<BuildItemData> items = new List<BuildItemData>();
}
[Serializable] class SaveEnvelope { public int schemaVersion; public float cellSize = 2f; public List<BuildItemData> items; }
[Serializable] class LegacyV1Item { public string piece_id; public float[] position; public int quarter_turns; }
[Serializable] class LegacyV1Save { public int schemaVersion; public float cellSize = 2f; public List<LegacyV1Item> items; }
[Serializable] class LegacyV2Item { public string pieceId; public int[] gridPosition; public int quarterTurns; }
[Serializable] class LegacyV2Save { public int schemaVersion; public float cellSize = 2f; public List<LegacyV2Item> items; }
[Serializable] class LegacyV3Item { public string pieceId; public int[] gridPosition; public float[] worldScale; public int quarterTurns; }
[Serializable] class LegacyV3Save { public int schemaVersion; public float cellSize = 2f; public List<LegacyV3Item> items; }

public class LocalBuildSave : MonoBehaviour {
    public Transform buildRoot;
    public float cellSize = ArchitecturalBuildSystem.CellSize;
    const int SchemaVersion = 4, GridLimit = 64;
    string SavePath => Path.Combine(Application.persistentDataPath, "mon_univers_build.json");
    static readonly HashSet<string> Known = new HashSet<string>(ModularPieceFactory.KnownIds);

    public void SaveFromRoot() {
        if (buildRoot == null) throw new InvalidOperationException("buildRoot non assigné");
        var data = new BuildSaveData { cellSize = cellSize };
        foreach (var piece in buildRoot.GetComponentsInChildren<BuildPiece>(true)) {
            if (piece == null || piece.gameObject.name == "PlacementPreview") continue;
            var scale = piece.transform.localScale;
            var item = new BuildItemData {
                pieceId = piece.pieceId,
                gridPosition = new[] {piece.gridPosition.x,piece.gridPosition.y,piece.gridPosition.z},
                scaleMultiplier = new[] {scale.x,scale.y,scale.z},
                quarterTurns = ((piece.quarterTurns % 4) + 4) % 4
            };
            if (!Valid(item)) throw new InvalidDataException("Pièce invalide: " + item.pieceId);
            data.items.Add(item);
        }
        string temp = SavePath + ".tmp";
        File.WriteAllText(temp, JsonUtility.ToJson(data, true));
        if (File.Exists(SavePath)) File.Replace(temp, SavePath, null); else File.Move(temp, SavePath);
    }

    public BuildSaveData Load() {
        if (!File.Exists(SavePath)) return Empty();
        try { return Deserialize(File.ReadAllText(SavePath), cellSize); }
        catch (Exception e) {
            Debug.LogWarning("MON UNIVERS save unreadable: " + e.Message);
            return Empty();
        }
    }

    public static BuildSaveData Deserialize(string raw, float fallbackCellSize = 2f) {
        try {
            var envelope = JsonUtility.FromJson<SaveEnvelope>(raw);
            if (envelope == null) return new BuildSaveData { cellSize = fallbackCellSize };
            switch (envelope.schemaVersion) {
                case 1: return MigrateV1(raw, fallbackCellSize);
                case 2: return MigrateV2(raw, fallbackCellSize);
                case 3: return MigrateV3(raw, fallbackCellSize);
                case SchemaVersion:
                    if (envelope.items == null) return new BuildSaveData { cellSize = fallbackCellSize };
                    var clean = new BuildSaveData { cellSize = Positive(envelope.cellSize, fallbackCellSize) };
                    foreach (var item in envelope.items) if (Valid(item)) clean.items.Add(item);
                    return clean;
                default: return new BuildSaveData { cellSize = fallbackCellSize };
            }
        } catch {
            return new BuildSaveData { cellSize = fallbackCellSize };
        }
    }

    static BuildSaveData MigrateV1(string raw, float fallbackCellSize) {
        var old = JsonUtility.FromJson<LegacyV1Save>(raw);
        float size = old == null ? fallbackCellSize : Positive(old.cellSize, fallbackCellSize);
        var data = new BuildSaveData { cellSize = size };
        if (old == null || old.items == null) return data;
        foreach (var x in old.items) {
            if (x == null || x.position == null || x.position.Length != 3) continue;
            var item = new BuildItemData {
                pieceId = x.piece_id,
                // v1 position was stored in world units; convert using the file's cell size.
                gridPosition = new[] {Mathf.RoundToInt(x.position[0]/size), Mathf.RoundToInt(x.position[1]/size), Mathf.RoundToInt(x.position[2]/size)},
                scaleMultiplier = new[] {1f,1f,1f},
                quarterTurns = ((x.quarter_turns % 4) + 4) % 4
            };
            if (Valid(item)) data.items.Add(item);
        }
        return data;
    }

    static BuildSaveData MigrateV2(string raw, float fallbackCellSize) {
        var old = JsonUtility.FromJson<LegacyV2Save>(raw);
        float size = old == null ? fallbackCellSize : Positive(old.cellSize, fallbackCellSize);
        var data = new BuildSaveData { cellSize = size };
        if (old == null || old.items == null) return data;
        foreach (var x in old.items) {
            if (x == null || x.gridPosition == null || x.gridPosition.Length != 3) continue;
            var item = new BuildItemData {
                pieceId = x.pieceId, gridPosition = (int[])x.gridPosition.Clone(),
                scaleMultiplier = new[] {1f,1f,1f},
                quarterTurns = ((x.quarterTurns % 4) + 4) % 4
            };
            if (Valid(item)) data.items.Add(item);
        }
        return data;
    }

    static BuildSaveData MigrateV3(string raw, float fallbackCellSize) {
        var old = JsonUtility.FromJson<LegacyV3Save>(raw);
        float size = old == null ? fallbackCellSize : Positive(old.cellSize, fallbackCellSize);
        var data = new BuildSaveData { cellSize = size };
        if (old == null || old.items == null) return data;
        foreach (var x in old.items) {
            if (x == null || x.gridPosition == null || x.gridPosition.Length != 3) continue;
            // v3 worldScale was a root transform value, commonly [1,1,1]. Applying it
            // to catalogue-sized primitives collapsed their dimensions. Catalog geometry
            // is now authoritative; v3 scale is intentionally not applied.
            var item = new BuildItemData {
                pieceId = x.pieceId, gridPosition = (int[])x.gridPosition.Clone(),
                scaleMultiplier = new[] {1f,1f,1f},
                quarterTurns = ((x.quarterTurns % 4) + 4) % 4
            };
            if (Valid(item)) data.items.Add(item);
        }
        return data;
    }

    public void RestoreIntoRoot() {
        if (buildRoot == null) return;
        var data = Load();
        foreach (var piece in buildRoot.GetComponentsInChildren<BuildPiece>(true)) {
            if (piece != null && piece.gameObject.name != "PlacementPreview") Destroy(piece.gameObject);
        }
        foreach (var item in data.items) {
            var grid = new Vector3Int(item.gridPosition[0], item.gridPosition[1], item.gridPosition[2]);
            var go = ModularPieceFactory.Create(item.pieceId, grid, item.quarterTurns, data.cellSize, buildRoot);
            if (go == null) continue;
            if (item.scaleMultiplier != null && item.scaleMultiplier.Length == 3)
                go.transform.localScale = new Vector3(item.scaleMultiplier[0], item.scaleMultiplier[1], item.scaleMultiplier[2]);
        }
        cellSize = data.cellSize;
    }

    BuildSaveData Empty() => new BuildSaveData { cellSize = cellSize };
    static float Positive(float value, float fallback) => value > 0.0001f ? value : fallback;
    static bool Valid(BuildItemData x) => x != null && Known.Contains(x.pieceId) &&
        x.gridPosition != null && x.gridPosition.Length == 3 &&
        x.scaleMultiplier != null && x.scaleMultiplier.Length == 3 &&
        x.quarterTurns >= 0 && x.quarterTurns <= 3 &&
        Math.Abs(x.gridPosition[0]) <= GridLimit && Math.Abs(x.gridPosition[1]) <= GridLimit && Math.Abs(x.gridPosition[2]) <= GridLimit &&
        x.scaleMultiplier[0] > 0 && x.scaleMultiplier[1] > 0 && x.scaleMultiplier[2] > 0;
}
