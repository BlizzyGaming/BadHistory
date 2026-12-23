"""Inspect camera components, sockets, AnimBP slots, HUD class, audio, and materials."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7B " + str(msg)[:1400])


char_cls = a.load_blueprint_class("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = u.get_default_object(char_cls)
log("CHAR comps")
try:
    comps = cdo.get_components_by_class(u.ActorComponent)
    for comp in comps:
        log("  " + comp.get_name() + " " + comp.get_class().get_name())
        if "Camera" in comp.get_class().get_name() or "Spring" in comp.get_class().get_name() or "Boom" in comp.get_name():
            for prop in ["target_arm_length", "socket_offset", "target_offset", "field_of_view", "relative_location", "relative_rotation", "b_use_pawn_control_rotation", "b_enable_camera_lag", "camera_lag_speed"]:
                try:
                    log("    " + prop + "=" + str(comp.get_editor_property(prop)))
                except Exception:
                    pass
except Exception as exc:
    log("COMPERR " + repr(exc))

mesh = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
log("num_sockets=" + str(mesh.num_sockets()))
for i in range(mesh.num_sockets()):
    sock = mesh.get_socket_by_index(i)
    log("sock " + str(i) + " " + str(sock.get_editor_property("socket_name") if sock else None) + " bone=" + str(sock.get_editor_property("bone_name") if sock else None))

skel = mesh.get_editor_property("skeleton")
log("skel sockets=" + str(skel.num_sockets() if hasattr(skel, "num_sockets") else "na"))
try:
    for i in range(skel.num_sockets()):
        sock = skel.get_socket_by_index(i)
        log("skelsock " + str(sock.get_editor_property("socket_name")) + " bone=" + str(sock.get_editor_property("bone_name")))
except Exception as exc:
    log("SKELSOCKERR " + repr(exc))

# bones via mesh
try:
    names = mesh.get_editor_property("skeleton").get_editor_property("bone_tree")
    log("bonetree type " + str(type(names)))
except Exception as exc:
    log("BONE TREE " + repr(exc))

# AnimBP graphs
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
try:
    graphs = b.get_all_graphs(abp) if hasattr(b, "get_all_graphs") else []
    log("ABP graphs attr=" + str(hasattr(b, "get_all_graphs")))
except Exception as exc:
    log("GRAPHERR " + repr(exc))
log("BLE dir graphs=" + ",".join([n for n in dir(b) if "graph" in n.lower() or "anim" in n.lower()][:50]))

# Try reading AnimGraph via DSL
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for gname in ["AnimGraph", "EventGraph", ""]:
    try:
        dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", gname, False)).get_editor_property("dsl")
        log("ABP read '" + gname + "' len=" + str(len(dsl or "")) + " head=" + str((dsl or "")[:200]))
    except Exception as exc:
        log("ABP read fail " + gname + " " + repr(exc))

npcabp = "/Game/Pedestrians/ABP_NPCLocomotion"
try:
    dsl = d.call_method("Read", (npcabp, "AnimGraph", False)).get_editor_property("dsl")
    log("NPC AnimGraph len=" + str(len(dsl or "")) + " " + str((dsl or "")[:400]))
except Exception as exc:
    log("NPC AnimGraph fail " + repr(exc))

# HUD / game mode
for path in ["/Game/Pedestrians/BP_CityMode", "/Game/Vehicles/BP_VegasMode", "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"]:
    cls = a.load_blueprint_class(path)
    cdo = u.get_default_object(cls)
    for prop in ["hud_class", "default_pawn_class", "player_controller_class"]:
        try:
            log(path + " " + prop + "=" + str(cdo.get_editor_property(prop)))
        except Exception as exc:
            log(path + " " + prop + " err " + repr(exc))

# Audio and materials
for folder in ["/Game/Vehicles/Audio", "/Game/LasVegas/Materials", "/Game/Characters/Mannequins", "/Niagara/DefaultAssets", "/Engine/EngineSounds"]:
    try:
        assets = a.list_assets(folder, True, False)
        log("LIST " + folder + " " + str(len(assets)))
        for p in assets[:40]:
            log("  " + p)
    except Exception as exc:
        log("LISTERR " + folder + " " + repr(exc))

# Character movement defaults
try:
    move = cdo.get_editor_property("character_movement")
    log("walk=" + str(move.get_editor_property("max_walk_speed")))
    log("orient=" + str(move.get_editor_property("orient_rotation_to_movement")))
    log("use_ctrl_yaw=" + str(cdo.get_editor_property("use_controller_rotation_yaw")))
except Exception as exc:
    log("MOVEERR " + repr(exc))

# Silverline enter snippet already dumped
log("done")
