using UnityEngine;

public class BuildPiece : MonoBehaviour
{
    public string pieceId = "block";
    public Vector3Int gridPosition;
    public int quarterTurns;
    public void SetOrientation(int turns) { quarterTurns = ((turns % 4) + 4) % 4; transform.rotation = ArchitecturalBuildSystem.GridRotation(quarterTurns); }
    public void RotateClockwise() => SetOrientation(quarterTurns + 1);
}
