"""Inspect AnimGraph pose order and TwoBoneIK length behavior."""
import unreal as u

def log(msg):
    u.log("M7AO " + str(msg))

# Stop? keep pie for live bones, but AnimGraph inspect needs editor asset. Try load.
abp = u.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("abp=" + str(abp))
if abp:
    bel = u.BlueprintEditorLibrary
    anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
    for cls_name in ["AnimGraphNode_Slot", "AnimGraphNode_ControlRig", "AnimGraphNode_Root", "AnimGraphNode_LocalToComponentSpace", "AnimGraphNode_ComponentToLocalSpace", "AnimGraphNode_TwoBoneIK"]:
        cls = getattr(u, cls_name, None)
        if not cls:
            log("no class " + cls_name)
            continue
        nodes = anim.get_graph_nodes_of_class(cls)
        for n in nodes:
            log(cls_name + " " + n.get_name())
            for p in bel.list_all_pins(n):
                linked = []
                try:
                    for lp in p.list_connected_pins():
                        linked.append(str(lp.get_pin_name()) + "@" + lp.get_owning_node().get_name())
                except Exception as exc:
                    linked.append("linkfail " + repr(exc)[:40])
                log("  " + str(p.get_pin_name()) + " -> " + ",".join(linked))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    log("live hand_l=" + str(mesh.get_socket_location("hand_l")))
    # Try a one-shot bone space check of current goal vs hand
    rig = None
    for obj in u.ObjectIterator(u.ControlRig):
        if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
            rig = obj
            break
    if rig:
        hier = rig.get_hierarchy()
        for name, typ in [("hand_l", u.RigElementType.BONE), ("LeftHandGoal", u.RigElementType.CONTROL)]:
            key = u.RigElementKey()
            key.set_editor_property("type", typ)
            key.set_editor_property("name", name)
            try:
                log("rig " + name + "=" + str(hier.get_global_transform(key, True)))
            except Exception as exc:
                log("rig " + name + " fail " + repr(exc)[:100])
log("done")
