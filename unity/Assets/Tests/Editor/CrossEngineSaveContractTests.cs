using System.IO;
using NUnit.Framework;
using UnityEngine;

public class CrossEngineSaveContractTests {
    [Test]
    public void CanonicalV4Fixture_DeserializesWithSameGridScaleAndCellSize() {
        string path = Path.Combine(Application.dataPath, "../../tests/fixtures/canonical_save_v4.json");
        Assert.That(File.Exists(path), Is.True, "Shared fixture missing: " + path);
        BuildSaveData data = LocalBuildSave.Deserialize(File.ReadAllText(path), 2f);
        Assert.That(data.schemaVersion, Is.EqualTo(4));
        Assert.That(data.cellSize, Is.EqualTo(2f));
        Assert.That(data.items.Count, Is.EqualTo(2));
        CollectionAssert.AreEqual(new[]{1,0,2}, data.items[0].gridPosition);
        CollectionAssert.AreEqual(new[]{1.0f,1.0f,1.0f}, data.items[0].scaleMultiplier);
        CollectionAssert.AreEqual(new[]{1.25f,1.0f,1.0f}, data.items[1].scaleMultiplier);
    }
}
