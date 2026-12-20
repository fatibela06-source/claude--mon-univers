using System;
using System.Collections.Generic;
using UnityEngine;

// Shared greybox catalogue. Production art replaces these primitives without changing IDs.
public static class ModularPieceFactory
{
    public struct Definition { public Vector3 size; public Color color; public string label; public Definition(Vector3 s, Color c, string l){size=s;color=c;label=l;} }
    static readonly Dictionary<string, Definition> Catalog = new Dictionary<string, Definition> {
        {"wall", new Definition(new Vector3(2f,2.6f,.25f), new Color(.85f,.72f,.60f), "Mur")},
        {"floor", new Definition(new Vector3(2f,.18f,2f), new Color(.70f,.49f,.34f), "Plancher")},
        {"door", new Definition(new Vector3(1f,2.2f,.18f), new Color(.48f,.29f,.20f), "Porte")},
        {"window", new Definition(new Vector3(1.2f,1.1f,.16f), new Color(.45f,.72f,.83f), "Fenêtre")},
        {"furniture", new Definition(new Vector3(1.2f,.8f,.8f), new Color(.82f,.59f,.32f), "Meuble")},
        {"block", new Definition(new Vector3(2f,1f,2f), new Color(.91f,.78f,.49f), "Bloc")},
        {"wall_door", new Definition(new Vector3(2f,2.6f,.25f), new Color(.85f,.72f,.60f), "Mur avec porte")},
        {"wall_window", new Definition(new Vector3(2f,2.6f,.25f), new Color(.85f,.72f,.60f), "Mur avec fenêtre")},
        {"stair", new Definition(new Vector3(2f,2.6f,3.2f), new Color(.65f,.47f,.31f), "Escalier")},
        {"roof_flat", new Definition(new Vector3(2f,.25f,2f), new Color(.44f,.47f,.50f), "Toit plat")},
        {"roof_slope", new Definition(new Vector3(2f,1f,2f), new Color(.55f,.39f,.31f), "Toit incliné")},
        {"balcony_floor", new Definition(new Vector3(2f,.18f,2f), new Color(.70f,.49f,.34f), "Balcon")},
        {"railing", new Definition(new Vector3(2f,1f,.12f), new Color(.82f,.82f,.82f), "Garde-corps")}
    };
    public static IEnumerable<string> KnownIds => Catalog.Keys;
    public static bool IsKnown(string id) => Catalog.ContainsKey(id);
    public static GameObject Create(string id, Vector3Int grid, int turns, float cellSize, Transform parent)
    {
        if (!Catalog.TryGetValue(id, out Definition d)) throw new ArgumentException("Unknown pieceId: " + id);
        var go = new GameObject("Build_" + id);
        go.transform.SetParent(parent, false);
        go.transform.position = new Vector3(grid.x,grid.y,grid.z)*cellSize;
        go.transform.rotation = ArchitecturalBuildSystem.GridRotation(turns);
        // Neutral root scale; catalogue dimensions live on the child mesh.
        var primitive = GameObject.CreatePrimitive(PrimitiveType.Cube);
        primitive.name = d.label;
        primitive.transform.SetParent(go.transform, false);
        primitive.transform.localPosition = new Vector3(0f, d.size.y * 0.5f, 0f);
        primitive.transform.localRotation = Quaternion.identity;
        primitive.transform.localScale = d.size;
        var renderer = primitive.GetComponent<Renderer>();
        renderer.material = new Material(Shader.Find("Standard")); renderer.material.color=d.color;
        var piece = go.AddComponent<BuildPiece>(); piece.pieceId=id; piece.gridPosition=grid; piece.quarterTurns=((turns%4)+4)%4;
        return go;
    }
}
