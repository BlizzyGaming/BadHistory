"""Inspect the AnimBP Control Rig node and mannequin rig controls."""
import unreal as u

def log(msg):
    u.log("M7CR " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = None
for g in abp.get_animation_graphs():
    if g.get_name() == "AnimGraph":
        anim = g
        break
nodes = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)
node = nodes[0]
inner = node.get_editor_property("node")
for prop in ["control_rig_class", "default_control_rig_class", "control_rig_asset_reference", "control_rig"]:
    try:
        log(prop + "=" + str(inner.get_editor_property(prop)))
    except Exception as exc:
        log(prop + " fail " + repr(exc))
try:
    d = inner.to_dict()
    log("inner dict keys=" + ",".join([str(k) for k in d.keys()]))
    for k, v in d.items():
        log(" inner." + str(k) + "=" + str(v)[:300])
except Exception as exc:
    log("dict fail " + repr(exc))

for path in [
    "/Game/Characters/Mannequins/Rigs/CR_Mannequin_Body",
    "/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK",
    "/Game/Characters/Mannequins/Rigs/CR_Mannequin_Procedural",
]:
    rig = u.EditorAssetLibrary.load_asset(path)
    hier = rig.get_hierarchy()
    log("hier " + path + "=" + str(hier))
    try:
        keys = hier.get_all_keys() if hasattr(hier, "get_all_keys") else []
        log(" keys=" + str(len(keys)))
        for k in keys:
            name = str(k)
            if "hand" in name.lower() or "arm" in name.lower() or "ik" in name.lower() or "ctrl" in name.lower() or "weapon" in name.lower():
                log("  " + name)
    except Exception as exc:
        log(" keys fail " + repr(exc))
        log(" hier dir=" + ",".join([n for n in dir(hier) if not n.startswith("_")][:60]))

# IKRigController remaining methods
log("ikctrl rest=" + ",".join([n for n in dir(u.IKRigController) if not n.startswith("_")][80:]))
log("limb solver=" + str(u.IKRigLimbSolver))
log("limb dir=" + ",".join([n for n in dir(u.IKRigLimbSolver) if not n.startswith("_")][:40]))
log("done")
