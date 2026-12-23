"""Probe AnimGraph slot nodes, camera accessors, and montage factory APIs."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7D " + str(msg)[:1400])


abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
graph = b.find_graph(abp, "AnimGraph")
log("graph dir=" + ",".join([n for n in dir(graph) if not n.startswith("_")][:80]))
for meth in ["get_nodes", "nodes", "get_graph_nodes"]:
    log("has " + meth + "=" + str(hasattr(graph, meth)))

# iterate objects named like slot
count = 0
for obj in u.ObjectIterator(u.AnimGraphNode_Slot):
    path = obj.get_path_name()
    if "ABP_Unarmed" in path or "ABP_NPCLocomotion" in path:
        slot = None
        try:
            slot = obj.get_editor_property("node").get_editor_property("slot_name")
        except Exception as exc:
            slot = repr(exc)
        log("SLOT " + path + " " + str(slot))
        count += 1
log("slot count=" + str(count))

# any slot nodes in project
all_slots = 0
for obj in u.ObjectIterator(u.AnimGraphNode_Slot):
    all_slots += 1
    if all_slots <= 20:
        try:
            slot = obj.get_editor_property("node").get_editor_property("slot_name")
        except Exception:
            slot = "?"
        log("ANYSLOT " + obj.get_path_name() + " " + str(slot))
log("all slots=" + str(all_slots))

cls = a.load_blueprint_class("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = u.get_default_object(cls)
log("camera_boom attr=" + str(getattr(cdo, "camera_boom", "missing")))
try:
    log("get boom=" + str(cdo.get_editor_property("CameraBoom")))
except Exception as exc:
    log("get boom fail " + repr(exc))
try:
    comps = cdo.get_components_by_class(u.SpringArmComponent)
    log("spring comps=" + str(len(comps)))
    for c in comps:
        log("  spring " + c.get_name())
except Exception as exc:
    log("spring fail " + repr(exc))
try:
    comps = cdo.get_components_by_class(u.CameraComponent)
    log("cam comps=" + str(len(comps)))
    for c in comps:
        log("  cam " + c.get_name())
except Exception as exc:
    log("cam fail " + repr(exc))

# montage factory
log("has AnimMontageFactory=" + str(hasattr(u, "AnimMontageFactory")))
log("has InputActionFactory=" + str(hasattr(u, "InputAction_Factory") or hasattr(u, "InputActionFactory")))
log("factory dir=" + ",".join([n for n in dir(u) if "Factory" in n and ("Input" in n or "Anim" in n or "Montage" in n or "Blueprint" in n)][:40]))

# character tick
log("tick enabled=" + str(cdo.get_editor_property("primary_actor_tick").get_editor_property("b_start_with_tick_enabled") if hasattr(cdo.get_editor_property("primary_actor_tick"), "get_editor_property") else cdo.get_editor_property("primary_actor_tick")))

# pedestrian parent
ped = a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian")
log("ped parent=" + str(ped.get_super_class().get_name() if hasattr(ped, "get_super_class") else ped))

log("done")
