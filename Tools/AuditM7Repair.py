"""Audit player movement, input mappings, weapon hold, and NPC health."""
import unreal as u

def log(msg):
    u.log("M7AU " + str(msg))

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
log("in_play=" + str(level.is_in_play_in_editor()))

# Character CDO movement
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
log("char bp=" + str(bp))
if bp:
    cdo = u.get_default_object(bp.generated_class())
    move = cdo.get_editor_property("character_movement")
    log("cdo max_walk_speed=" + str(move.get_editor_property("max_walk_speed")))
    log("cdo max_walk_speed_crouched=" + str(move.get_editor_property("max_walk_speed_crouched")))
    log("cdo max_acceleration=" + str(move.get_editor_property("max_acceleration")))
    log("cdo orient=" + str(move.get_editor_property("orient_rotation_to_movement")))
    for prop in ["walk_speed", "run_speed", "sprint", "running", "is_running", "move_speed", "armed_speed"]:
        try:
            log("cdo " + prop + "=" + str(cdo.get_editor_property(prop)))
        except Exception:
            pass
    try:
        names = [str(n) for n in u.BlueprintEditorLibrary.list_member_variable_names(bp)]
        log("char vars=" + ",".join(names))
    except Exception as exc:
        log("char vars fail " + repr(exc)[:120])

# Input mapping contexts
for path in [
    "/Game/Input/IMC_Default",
    "/Game/Input/IMC_MouseLook",
    "/Game/Combat/Input/IMC_Combat",
]:
    imc = u.EditorAssetLibrary.load_asset(path)
    log("imc " + path + "=" + str(imc))
    if not imc:
        continue
    try:
        mappings = imc.get_editor_property("mappings")
        log("  mappings=" + str(len(mappings)))
        for m in mappings:
            action = m.get_editor_property("action")
            key = m.get_editor_property("key")
            log("  " + str(action.get_name() if action else None) + " -> " + str(key))
    except Exception as exc:
        log("  mappings fail " + repr(exc)[:160])
        try:
            log("  dir=" + ",".join([n for n in dir(imc) if "map" in n.lower() or "action" in n.lower()][:30]))
        except Exception:
            pass

# Pedestrian / hostile health
for path in ["/Game/Pedestrians/BP_Pedestrian", "/Game/Combat/BP_HostileNPC"]:
    asset = u.EditorAssetLibrary.load_asset(path)
    if asset:
        cdo = u.get_default_object(asset.generated_class())
        for prop in ["health", "max_health"]:
            try:
                log(path + " " + prop + "=" + str(cdo.get_editor_property(prop)))
            except Exception as exc:
                log(path + " " + prop + " fail " + repr(exc)[:80])

# Available hold anims
for folder in [
    "/Game/Characters/Mannequins/Anims/Pistol",
    "/Game/Characters/Mannequins/Anims/Rifle",
    "/Game/Characters/Mannequins/Anims/Pistol/Walk",
    "/Game/Characters/Mannequins/Anims/Pistol/Jog",
    "/Game/Characters/Mannequins/Anims/Rifle/Walk",
    "/Game/Characters/Mannequins/Anims/Rifle/Jog",
    "/Game/Characters/Mannequins/Anims/Unarmed/Walk",
    "/Game/Characters/Mannequins/Anims/Unarmed/Jog",
]:
    try:
        assets = u.EditorAssetLibrary.list_assets(folder, False, False)
        log("anims " + folder + "=" + ",".join([a.split("/")[-1] for a in assets[:40]]))
    except Exception as exc:
        log("anims " + folder + " fail " + repr(exc)[:80])

log("done")
