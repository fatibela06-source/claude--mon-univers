using System;
using System.Collections.Generic;
using UnityEngine;

public static class ArchitecturalBuildSystem
{
    public const float CellSize = 2f;
    public static readonly Vector3Int MinGrid = new Vector3Int(-12, 0, -12);
    public static readonly Vector3Int MaxGrid = new Vector3Int(12, 8, 12);

    [Serializable]
    public class PieceDefinition
    {
        public string pieceId;
        public Vector3 size;
        public string kind;
        public string opening;
        public PieceDefinition(string id, Vector3 s, string k, string o = null) { pieceId=id; size=s; kind=k; opening=o; }
    }

    static readonly Dictionary<string, PieceDefinition> Catalog = new Dictionary<string, PieceDefinition> {
        {"wall", new PieceDefinition("wall", new Vector3(2,2.6f,.25f), "structure")},
        {"wall_door", new PieceDefinition("wall_door", new Vector3(2,2.6f,.25f), "structure_opening", "door")},
        {"wall_window", new PieceDefinition("wall_window", new Vector3(2,2.6f,.25f), "structure_opening", "window")},
        {"floor", new PieceDefinition("floor", new Vector3(2,.18f,2), "structure")},
        {"stair", new PieceDefinition("stair", new Vector3(2,2.6f,2), "structure")},
        {"door", new PieceDefinition("door", new Vector3(1,2.2f,.12f), "detail")},
        {"window", new PieceDefinition("window", new Vector3(1.2f,1.1f,.12f), "detail")},
        {"furniture", new PieceDefinition("furniture", new Vector3(1.2f,.8f,.8f), "furniture")},
        {"block", new PieceDefinition("block", new Vector3(2,1,2), "generic")}
    };

    public static bool IsKnown(string id) => Catalog.ContainsKey(id);
    public static bool InBounds(Vector3Int g) =>
        g.x >= MinGrid.x && g.x <= MaxGrid.x && g.y >= MinGrid.y && g.y <= MaxGrid.y && g.z >= MinGrid.z && g.z <= MaxGrid.z;
    public static Vector3 GridToWorld(Vector3Int g) => new Vector3(g.x,g.y,g.z) * CellSize;
    public static Quaternion GridRotation(int turns) => Quaternion.Euler(0f, 90f * (((turns % 4)+4)%4), 0f);

    public static GameObject Create(string id, Vector3Int grid, int turns, Transform parent)
    {
        if (!Catalog.TryGetValue(id, out var def) || !InBounds(grid)) return null;
        var go = new GameObject("Build_" + id);
        go.transform.SetParent(parent, false);
        go.transform.position = GridToWorld(grid);
        go.transform.rotation = GridRotation(turns);
        var piece = go.AddComponent<BuildPiece>();
        piece.pieceId=id; piece.gridPosition=grid; piece.quarterTurns=((turns%4)+4)%4;

        if (id == "wall_door")
        {
            AddBox(go.transform, "Lintel", new Vector3(2,.35f,.25f), new Vector3(0,1.125f,0), new Color(.85f,.72f,.60f));
            AddBox(go.transform, "LeftPier", new Vector3(.5f,2.25f,.25f), new Vector3(-.75f,-.175f,0), new Color(.85f,.72f,.60f));
            AddBox(go.transform, "RightPier", new Vector3(.5f,2.25f,.25f), new Vector3(.75f,-.175f,0), new Color(.85f,.72f,.60f));
        }
        else if (id == "wall_window")
        {
            AddBox(go.transform, "Lower", new Vector3(2,.65f,.25f), new Vector3(0,-.975f,0), new Color(.85f,.72f,.60f));
            AddBox(go.transform, "Upper", new Vector3(2,.65f,.25f), new Vector3(0,.975f,0), new Color(.85f,.72f,.60f));
            AddBox(go.transform, "LeftPier", new Vector3(.4f,1.3f,.25f), new Vector3(-.8f,0,0), new Color(.85f,.72f,.60f));
            AddBox(go.transform, "RightPier", new Vector3(.4f,1.3f,.25f), new Vector3(.8f,0,0), new Color(.85f,.72f,.60f));
            AddBox(go.transform, "Glass", new Vector3(1.2f,.06f,.16f), Vector3.zero, new Color(.45f,.72f,.83f));
        }
        else
        {
            Color color = id=="floor" ? new Color(.70f,.49f,.34f) : id=="stair" ? new Color(.55f,.38f,.25f) : id=="furniture" ? new Color(.82f,.59f,.32f) : id=="block" ? new Color(.91f,.78f,.49f) : new Color(.85f,.72f,.60f);
            AddBox(go.transform, id, def.size, Vector3.zero, color);
        }
        return go;
    }

    static void AddBox(Transform parent, string name, Vector3 size, Vector3 localPos, Color color)
    {
        var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
        go.name=name; go.transform.SetParent(parent,false); go.transform.localPosition=localPos; go.transform.localScale=size;
        var renderer=go.GetComponent<Renderer>();
        var material=new Material(Shader.Find("Standard")); material.color=color; renderer.material=material;
    }
}
