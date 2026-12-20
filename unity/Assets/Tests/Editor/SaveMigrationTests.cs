using NUnit.Framework;

public class SaveMigrationTests {
    [Test]
    public void V1_WorldPositionMigratesToGridUsingCellSize() {
        const string json = "{\"schemaVersion\":1,\"cellSize\":2,\"items\":[{\"piece_id\":\"wall\",\"position\":[2,0,4],\"quarter_turns\":1}]}";
        BuildSaveData data = LocalBuildSave.Deserialize(json, 2f);
        Assert.That(data.items.Count, Is.EqualTo(1));
        CollectionAssert.AreEqual(new[] {1,0,2}, data.items[0].gridPosition);
        Assert.That(data.items[0].quarterTurns, Is.EqualTo(1));
    }

    [Test]
    public void V2_ArrayCoordinatesArePreserved() {
        const string json = "{\"schemaVersion\":2,\"cellSize\":2,\"items\":[{\"pieceId\":\"wall\",\"gridPosition\":[3,0,-2],\"quarterTurns\":3}]}";
        BuildSaveData data = LocalBuildSave.Deserialize(json, 2f);
        Assert.That(data.items.Count, Is.EqualTo(1));
        CollectionAssert.AreEqual(new[] {3,0,-2}, data.items[0].gridPosition);
        Assert.That(data.items[0].quarterTurns, Is.EqualTo(3));
    }

    [Test]
    public void V3_UnitWorldScaleDoesNotOverrideCataloguePieceSize() {
        const string json = "{\"schemaVersion\":3,\"cellSize\":2,\"items\":[{\"pieceId\":\"wall_door\",\"gridPosition\":[1,0,2],\"worldScale\":[1,1,1],\"quarterTurns\":1}]}";
        BuildSaveData data = LocalBuildSave.Deserialize(json, 2f);
        Assert.That(data.items.Count, Is.EqualTo(1));
        Assert.That(data.items[0].pieceId, Is.EqualTo("wall_door"));
        CollectionAssert.AreEqual(new[] {1f,1f,1f}, data.items[0].scaleMultiplier);
        Assert.That(ModularPieceFactory.IsKnown("wall_door"), Is.True);
    }
}
