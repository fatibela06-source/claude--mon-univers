using System.Collections.Generic;
using UnityEngine;

public static class PlacementValidator
{
    public static readonly Vector3Int MinGrid = new Vector3Int(-12, 0, -12);
    public static readonly Vector3Int MaxGrid = new Vector3Int(12, 8, 12);

    public static Vector3Int Footprint(string id, int turns)
    {
        Vector3Int d = Vector3Int.one;
        switch (id)
        {
            case "wall": case "wall_door": case "wall_window": case "stair":
                d = new Vector3Int(1, 2, 1); break;
            case "floor": case "roof_flat": case "roof_slope": case "balcony_floor":
            case "furniture": case "railing":
                d = Vector3Int.one; break;
        }
        if (Mathf.Abs(turns % 2) == 1) { int x=d.x; d.x=d.z; d.z=x; }
        return d;
    }


    public static IEnumerable<Vector3Int> Cells(string id, Vector3Int origin, int turns)
    {
        Vector3Int d = Footprint(id, turns);
        for (int x=0; x<d.x; x++)
            for (int y=0; y<d.y; y++)
                for (int z=0; z<d.z; z++)
                    yield return origin + new Vector3Int(x,y,z);
    }

    public static bool Validate(string id, Vector3Int origin, int turns, HashSet<Vector3Int> occupied, out string reason)
    {
        foreach (var c in Cells(id, origin, turns))
        {
            if (c.x < MinGrid.x || c.x > MaxGrid.x || c.y < MinGrid.y || c.y > MaxGrid.y || c.z < MinGrid.z || c.z > MaxGrid.z)
            { reason = "outside_bounds"; return false; }
            if (occupied.Contains(c)) { reason = "occupied"; return false; }
        }
        reason = "ok";
        return true;
    }
}
