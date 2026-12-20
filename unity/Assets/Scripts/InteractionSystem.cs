using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

[Serializable] public class InteractionTarget {
 public string objectId, kind; public Vector3 anchor;
 public List<Vector3Int> approachCells = new List<Vector3Int>();
 public int capacity = 1; public bool enabled = true;
}
[Serializable] public class InteractionPlan {
 public string status, objectId, activity, animation, reason;
 public Vector3Int approachCell; public Vector3 anchor;
}
public sealed class InteractionSystem {
 static readonly Dictionary<string,string[]> Actions = new Dictionary<string,string[]> {
  {"sofa",new[]{"sit","sit_down"}},{"chair",new[]{"sit","sit_down"}},
  {"computer",new[]{"use_computer","type_at_desk"}},{"stove",new[]{"cook","cook_at_stove"}},
  {"plant",new[]{"garden","water_plant"}},{"garden_bed",new[]{"garden","garden"}},
  {"arcade",new[]{"play_arcade","play_arcade"}},{"workbench",new[]{"craft","workbench_use"}},
  {"bed",new[]{"rest","lie_down"}}
 };
 public InteractionPlan Plan(InteractionTarget item, ISet<Vector3Int> reachable,
  IDictionary<string,HashSet<string>> occupied=null, string avatarId="local_avatar") {
  occupied=occupied??new Dictionary<string,HashSet<string>>();
  InteractionPlan Fail(string s,string r)=>new InteractionPlan{status=s,objectId=item.objectId,reason=r};
  if(!item.enabled)return Fail("unavailable","Objet désactivé.");
  if(!Actions.TryGetValue(item.kind,out var action))return Fail("unsupported","Interaction non définie.");
  occupied.TryGetValue(item.objectId,out var users);
  if(users!=null&&!users.Contains(avatarId)&&users.Count>=Math.Max(1,item.capacity))
   return Fail("occupied","Toutes les places sont occupées.");
  var cells=item.approachCells.Where(reachable.Contains).OrderBy(c=>c.x).ThenBy(c=>c.y).ThenBy(c=>c.z).ToList();
  if(cells.Count==0)return Fail("blocked","Aucun point d'approche accessible.");
  return new InteractionPlan{status="ready",objectId=item.objectId,activity=action[0],
   animation=action[1],approachCell=cells[0],anchor=item.anchor,reason=""};
 }
 public string NextState(string state,InteractionPlan plan) {
  if(plan.status!="ready")return "idle";
  switch(state){case "idle":return "approaching";case "approaching":return "interacting";
   case "interacting":return "idle";default:return "idle";}
 }
}
