using System.Linq;
using NUnit.Framework;
using UnityEngine;

public class CatalogueParityTests {
    [Test]
    public void RuntimeFactory_ExposesRequiredArchitecturalPieceIds() {
        string[] required = {
            "wall","wall_door","wall_window","floor","stair","furniture",
            "door","window","block","roof_flat","roof_slope","balcony_floor","railing"
        };
        var known = ModularPieceFactory.KnownIds.ToArray();
        foreach (var id in required)
            Assert.That(known, Does.Contain(id), $"Missing runtime catalogue id: {id}");
    }

    [Test]
    public void RuntimeFactory_CreatesPieceWithNeutralRootScaleAndGridPosition() {
        var parent = new GameObject("test-parent");
        try {
            var piece = ModularPieceFactory.Create("wall_door",
                new Vector3Int(2,0,3), 1, 2f, parent.transform);
            Assert.That(piece.transform.localScale, Is.EqualTo(Vector3.one));
            Assert.That(piece.transform.position, Is.EqualTo(new Vector3(4,0,6)));
            Assert.That(piece.transform.GetChild(0).localScale,
                Is.EqualTo(new Vector3(2f,2.6f,.25f)));
        } finally {
            Object.DestroyImmediate(parent);
        }
    }
}
