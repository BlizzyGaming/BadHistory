"""Inspect character camera SCS, AnimBP slot nodes, and movement defaults."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7C " + str(msg)[:1400])


bp = a.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
log("graphs=" + ",".join([str(x) for x in b.list_graph_names(bp)]))
try:
    scs = bp.get_editor_property("simple_construction_script")
    nodes = scs.get_all_nodes() if scs else []
    log("scs nodes=" + str(len(nodes)))
    for node in nodes:
        try:
            log("  scs " + str(node.get_variable_name()) + " " + str(node.get_editor_property("component_class")))
        except Exception as exc:
            log("  scs err " + repr(exc) + " " + str(node))
except Exception as exc:
    log("SCSERR " + repr(exc))

cls = a.load_blueprint_class("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = u.get_default_object(cls)
for name in ["CameraBoom", "camera_boom", "FollowCamera", "follow_camera", "Mesh", "CharacterMovement"]:
    try:
        log("prop " + name + "=" + str(cdo.get_editor_property(name)))
    except Exception as exc:
        log("prop " + name + " fail")

# inherited components via actor
try:
    log("cdo class=" + cdo.get_class().get_name())
    log("dir boom=" + str(hasattr(cdo, "camera_boom")))
except Exception:
    pass

move = cdo.get_editor_property("character_movement")
log("walk=" + str(move.get_editor_property("max_walk_speed")))
log("orient=" + str(move.get_editor_property("orient_rotation_to_movement")))
log("ctrl yaw=" + str(cdo.get_editor_property("use_controller_rotation_yaw")))
log("ctrl pitch=" + str(cdo.get_editor_property("use_controller_rotation_pitch")))

# Try SubobjectData
try:
    subsystem = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    handles = subsystem.k2_gather_subobject_data_for_blueprint(bp)
    log("subobjects=" + str(len(handles)))
    for handle in handles:
        data = subsystem.k2_find_subobject_data_from_handle(handle)
        try:
            obj = u.SubobjectDataBlueprintFunctionLibrary.get_object(data)
            log("  sub " + str(obj.get_name() if obj else None) + " " + str(obj.get_class().get_name() if obj else None))
            if obj and ("Camera" in obj.get_class().get_name() or "Spring" in obj.get_class().get_name()):
                for prop in ["target_arm_length", "socket_offset", "target_offset", "field_of_view", "relative_location", "b_use_pawn_control_rotation", "b_do_collision_test", "probe_size"]:
                    try:
                        log("    " + prop + "=" + str(obj.get_editor_property(prop)))
                    except Exception:
                        pass
        except Exception as exc:
            log("  suberr " + repr(exc))
except Exception as exc:
    log("SUBERR " + repr(exc))

# AnimBP graphs and slot
for path in ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "/Game/Pedestrians/ABP_NPCLocomotion"]:
    abp = a.load_asset(path)
    log(path + " graphs=" + ",".join([str(x) for x in b.list_graph_names(abp)]))
    graph = b.find_graph(abp, "AnimGraph")
    log("  animgraph=" + str(graph))
    if graph:
        try:
            nodes = graph.get_editor_property("nodes")
            log("  nodes=" + str(len(nodes)))
            for node in nodes:
                log("  node " + node.get_class().get_name() + " " + node.get_name())
                if "Slot" in node.get_class().get_name():
                    try:
                        n = node.get_editor_property("node")
                        log("    slot=" + str(n.get_editor_property("slot_name")))
                    except Exception as exc:
                        log("    sloterr " + repr(exc))
        except Exception as exc:
            log("  nodeserr " + repr(exc))

# montage slot
mont = a.load_asset("/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Fire_Montage")
log("fire montage=" + str(mont))
if mont:
    try:
        log("  slot tracks=" + str(mont.get_editor_property("slot_anim_tracks")))
    except Exception as exc:
        log("  mont err " + repr(exc))
    try:
        log("  skeleton=" + str(mont.get_editor_property("skeleton")))
    except Exception:
        pass

# Quinn sockets
q = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
log("quinn sockets=" + str(q.num_sockets()))
for i in range(q.num_sockets()):
    sock = q.get_socket_by_index(i)
    log("  qsock " + str(sock.get_editor_property("socket_name")) + " bone=" + str(sock.get_editor_property("bone_name")))

log("done")
