extends RefCounted
class_name InteractionSystem

const ACTIONS = {
 "sofa":["sit","sit_down"], "chair":["sit","sit_down"],
 "computer":["use_computer","type_at_desk"], "stove":["cook","cook_at_stove"],
 "plant":["garden","water_plant"], "garden_bed":["garden","garden"],
 "arcade":["play_arcade","play_arcade"], "workbench":["craft","workbench_use"],
 "bed":["rest","lie_down"]
}

func plan(item: Dictionary, reachable: Array, occupied: Dictionary = {},
        avatar_id: String = "local_avatar") -> Dictionary:
    var oid = item.get("object_id","")
    var kind = item.get("kind","")
    if not item.get("enabled",true):
        return _fail("unavailable",oid,"Objet désactivé.")
    if not ACTIONS.has(kind):
        return _fail("unsupported",oid,"Interaction non définie.")
    var users: Array = occupied.get(oid,[])
    if not users.has(avatar_id) and users.size() >= maxi(1,int(item.get("capacity",1))):
        return _fail("occupied",oid,"Toutes les places sont occupées.")
    var candidates = []
    for cell in item.get("approach_cells",[]):
        if reachable.has(cell): candidates.append(cell)
    if candidates.is_empty(): return _fail("blocked",oid,"Aucun point d'approche accessible.")
    candidates.sort_custom(func(a: Vector3i, b: Vector3i):
        if a.x != b.x: return a.x < b.x
        if a.y != b.y: return a.y < b.y
        return a.z < b.z)
    var action = ACTIONS[kind]
    return {"status":"ready","object_id":oid,"activity":action[0],
        "approach_cell":candidates[0],"anchor":item.get("anchor",Vector3.ZERO),
        "animation":action[1],"reason":""}

func next_state(current: String, plan_result: Dictionary) -> String:
    if plan_result.get("status") != "ready": return "idle"
    match current:
        "idle": return "approaching"
        "approaching": return "interacting"
        "interacting": return "idle"
        _: return "idle"

func _fail(status: String, oid: String, reason: String) -> Dictionary:
    return {"status":status,"object_id":oid,"activity":"","approach_cell":null,
        "anchor":null,"animation":null,"reason":reason}
