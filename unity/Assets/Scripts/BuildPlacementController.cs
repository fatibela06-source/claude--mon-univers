using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

// Greybox modular construction controller. Supports mouse and first-touch placement.
public class BuildPlacementController : MonoBehaviour
{
    [Header("References")] public Camera buildCamera; public Transform buildRoot; public LocalBuildSave saveSystem;
    [Header("Grid")] public float cellSize = 2f; public int gridLimit = 24; public LayerMask placementMask = ~0;
    public bool BuildMode { get; private set; }
    public int QuarterTurns { get; private set; }
    public string SelectedPieceId { get; private set; } = "wall";
    readonly List<BuildPiece> placed = new List<BuildPiece>();
    readonly Stack<Command> undo = new Stack<Command>(); readonly Stack<Command> redo = new Stack<Command>();
    GameObject ghost;
    struct Command { public string id; public Vector3Int grid; public int turns; }

    void Start() {
        if (buildRoot == null) buildRoot = transform;
        if (saveSystem == null) saveSystem = GetComponent<LocalBuildSave>();
        if (saveSystem != null) {
            saveSystem.buildRoot = buildRoot;
            saveSystem.cellSize = cellSize;
            saveSystem.RestoreIntoRoot();
            cellSize = saveSystem.cellSize;
        }
        placed.Clear(); placed.AddRange(buildRoot.GetComponentsInChildren<BuildPiece>());
        RefreshGhost();
    }
    public void SaveBuild() { if (saveSystem != null) { saveSystem.cellSize = cellSize; saveSystem.SaveFromRoot(); } }
    public void LoadBuild() {
        if (saveSystem == null) return;
        saveSystem.buildRoot = buildRoot; saveSystem.cellSize = cellSize; saveSystem.RestoreIntoRoot(); cellSize = saveSystem.cellSize; placed.Clear();
        foreach (var piece in buildRoot.GetComponentsInChildren<BuildPiece>())
            if (piece != null && piece.gameObject.name != "PlacementPreview") placed.Add(piece);
    }
    void Update()
    {
        if (!BuildMode || ghost == null || buildCamera == null) return;
        Vector2 screen = Input.mousePosition;
        if (Input.touchCount > 0) {
            Touch touch = Input.GetTouch(0);
            if (touch.phase == TouchPhase.Began && EventSystem.current != null && EventSystem.current.IsPointerOverGameObject(touch.fingerId)) return;
            screen = touch.position;
        } else if (Input.GetMouseButtonDown(0) && EventSystem.current != null && EventSystem.current.IsPointerOverGameObject()) {
            return;
        }
        if (!Physics.Raycast(buildCamera.ScreenPointToRay(screen), out RaycastHit hit, 150f, placementMask)) return;
        Vector3Int grid = WorldToGrid(hit.point + Vector3.up * .5f);
        ghost.transform.position = GridToWorld(grid); ghost.transform.rotation = ArchitecturalBuildSystem.GridRotation(QuarterTurns);
        bool valid = Valid(grid); var renderer = ghost.GetComponentInChildren<Renderer>();
        if (renderer != null) renderer.material.color = valid ? new Color(.2f,.85f,.4f,.45f) : new Color(.95f,.2f,.2f,.45f);
        if (Input.GetMouseButtonDown(0) || (Input.touchCount > 0 && Input.GetTouch(0).phase == TouchPhase.Began)) Place(grid);
    }
    public void ToggleBuildMode() { BuildMode = !BuildMode; if (ghost) ghost.SetActive(BuildMode); }
    public void SelectNextPiece() { var ids = new List<string>(ModularPieceFactory.KnownIds); int i = ids.IndexOf(SelectedPieceId); SelectedPieceId = ids[(i+1)%ids.Count]; RefreshGhost(); }
    public void RotateClockwise() { QuarterTurns = (QuarterTurns + 1) % 4; }
    public void Undo() { if (undo.Count==0) return; Command c=undo.Pop(); RemoveAt(c.grid); redo.Push(c); SaveBuild(); }
    public void Redo() { if (redo.Count==0) return; Command c=redo.Pop(); Create(c); undo.Push(c); SaveBuild(); }
    Vector3Int WorldToGrid(Vector3 p) => new Vector3Int(Mathf.RoundToInt(p.x/cellSize),Mathf.RoundToInt(p.y/cellSize),Mathf.RoundToInt(p.z/cellSize));
    Vector3 GridToWorld(Vector3Int p) => new Vector3(p.x,p.y,p.z)*cellSize;
    bool Valid(Vector3Int p) {
        var occupied = new HashSet<Vector3Int>();
        foreach (var item in placed) {
            if (item == null) continue;
            foreach (var cell in PlacementValidator.Cells(item.pieceId, item.gridPosition, item.quarterTurns))
                occupied.Add(cell);
        }
        return PlacementValidator.Validate(SelectedPieceId, p, QuarterTurns, occupied, out _);
    }
    void Place(Vector3Int grid) { if(!Valid(grid))return; var c=new Command{id=SelectedPieceId,grid=grid,turns=QuarterTurns}; Create(c); undo.Push(c); redo.Clear(); SaveBuild(); }
    void Create(Command c) { var go=ModularPieceFactory.Create(c.id,c.grid,c.turns,cellSize,buildRoot); placed.Add(go.GetComponent<BuildPiece>()); }
    void RemoveAt(Vector3Int grid) { for(int i=placed.Count-1;i>=0;i--) if(placed[i]&&placed[i].gridPosition==grid){Destroy(placed[i].gameObject);placed.RemoveAt(i);return;} }
    void RefreshGhost() {
        if(ghost) Destroy(ghost);
        ghost=ModularPieceFactory.Create(SelectedPieceId,Vector3Int.zero,0,cellSize,buildRoot);
        ghost.name="PlacementPreview";
        foreach (var col in ghost.GetComponentsInChildren<Collider>()) col.enabled=false;
        var renderer = ghost.GetComponentInChildren<Renderer>();
        if (renderer != null) SetGhostMaterial(renderer, new Color(.2f,.85f,.4f,.45f));
        ghost.SetActive(BuildMode);
    }
    static void SetGhostMaterial(Renderer renderer, Color color) {
        var material = renderer.material;
        material.shader = Shader.Find("Standard");
        material.SetFloat("_Mode", 3f);
        material.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
        material.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        material.SetInt("_ZWrite", 0);
        material.DisableKeyword("_ALPHATEST_ON");
        material.EnableKeyword("_ALPHABLEND_ON");
        material.DisableKeyword("_ALPHAPREMULTIPLY_ON");
        material.renderQueue = 3000;
        material.color = color;
    }
}
