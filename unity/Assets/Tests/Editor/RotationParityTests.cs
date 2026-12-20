using NUnit.Framework;
using UnityEngine;

public class RotationParityTests {
    // Convention: one clockwise quarter-turn in the agreed top-view grid
    // maps +X to -Z in Unity world coordinates (positive Y rotation).
    [TestCase(0, 1f, 0f, 0f)]
    [TestCase(1, 0f, 0f, -1f)]
    [TestCase(2, -1f, 0f, 0f)]
    [TestCase(3, 0f, 0f, 1f)]
    public void GridRotation_TransformsRightVectorToExpectedClockwiseDirection(int turns, float x, float y, float z) {
        Vector3 actual = ArchitecturalBuildSystem.GridRotation(turns) * Vector3.right;
        Vector3 expected = new Vector3(x, y, z);
        Assert.That(Vector3.Distance(actual, expected), Is.LessThan(0.0001f),
            $"turns={turns}: expected {expected}, got {actual}");
    }
}
