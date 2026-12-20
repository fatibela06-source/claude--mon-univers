using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

[Serializable]
public struct IntBoundsXZ {
    public int minX, minZ, maxX, maxZ;
    public IntBoundsXZ(int minX, int minZ, int maxX, int maxZ) {
        this.minX=minX; this.minZ=minZ; this.maxX=maxX; this.maxZ=maxZ;
    }
}

[Serializable]
public class DetectedRoom {
    public string roomId;
    public int floor;
    public List<Vector3Int> cells;
    public int area;
    public IntBoundsXZ bounds;
    public string category;
    public List<string> activities;
}

public sealed class RoomDetector {
    static readonly Vector3Int[] Directions = {
        Vector3Int.right, Vector3Int.left,
        new Vector3Int(0,0,1), new Vector3Int(0,0,-1)
    };
    static string Edge(Vector3Int a, Vector3Int b) =>
        string.CompareOrdinal(a.ToString(), b.ToString()) <= 0 ? a + "|" + b : b + "|" + a;

    public List<DetectedRoom> Detect(IEnumerable<Vector3Int> floorCells,
        ISet<string> blockedEdges = null, IDictionary<string,bool> doors = null,
        IDictionary<Vector3Int,List<string>> objects = null) {
        blockedEdges = blockedEdges ?? new HashSet<string>();
        doors = doors ?? new Dictionary<string,bool>();
        objects = objects ?? new Dictionary<Vector3Int,List<string>>();
        var unseen = new HashSet<Vector3Int>(floorCells);
        var output = new List<DetectedRoom>();
        while (unseen.Count > 0) {
            var seed = unseen.OrderBy(c=>c.x).ThenBy(c=>c.y).ThenBy(c=>c.z).First();
            var queue = new Queue<Vector3Int>();
            var cells = new List<Vector3Int>();
            queue.Enqueue(seed); unseen.Remove(seed);
            while (queue.Count > 0) {
                var cell = queue.Dequeue(); cells.Add(cell);
                foreach (var next in Directions.Select(d=>cell+d)) {
                    if (!unseen.Contains(next)) continue;
                    var edge = Edge(cell,next);
                    bool blocked = blockedEdges.Contains(edge);
                    if (doors.TryGetValue(edge,out bool open)) blocked = !open;
                    if (!blocked) { unseen.Remove(next); queue.Enqueue(next); }
                }
            }
            cells = cells.OrderBy(c=>c.x).ThenBy(c=>c.y).ThenBy(c=>c.z).ToList();
            var kinds = cells.Where(objects.ContainsKey).SelectMany(c=>objects[c]).ToList();
            var rules = new Dictionary<string,string[]> {
                {"living_room",new[]{"sofa","television","coffee_table"}},
                {"bedroom",new[]{"bed","wardrobe","nightstand"}},
                {"kitchen",new[]{"stove","fridge","sink","counter"}},
                {"playroom",new[]{"toy_box","game_table","arcade"}},
                {"workshop",new[]{"workbench","tool_rack","laboratory"}},
                {"garden",new[]{"plant","garden_bed","tree"}}
            };
            string category="room"; int best=0;
            foreach (var rule in rules) {
                int score=kinds.Count(k=>rule.Value.Contains(k));
                if(score>best){best=score;category=rule.Key;}
            }
            var actionMap = new Dictionary<string,string> {
                {"sofa","sit"},{"chair","sit"},{"computer","use_computer"},
                {"stove","cook"},{"plant","garden"},{"garden_bed","garden"},
                {"arcade","play_arcade"},{"workbench","craft"},{"bed","rest"}
            };
            var activities=kinds.Where(actionMap.ContainsKey).Select(k=>actionMap[k]).Distinct().OrderBy(x=>x).ToList();
            output.Add(new DetectedRoom {
                roomId=$"room_{cells[0].x}_{cells[0].y}_{cells[0].z}",
                floor=cells[0].y, cells=cells, area=cells.Count,
                bounds=new IntBoundsXZ(cells.Min(c=>c.x),cells.Min(c=>c.z),cells.Max(c=>c.x),cells.Max(c=>c.z)),
                category=category, activities=activities
            });
        }
        return output.OrderBy(r=>r.roomId).ToList();
    }
}
