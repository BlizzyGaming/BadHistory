"""Inspect vehicle look input, camera defaults, and visible sphere sources."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved")


def log(msg):
    u.log("CAMSPH " + str(msg)[:900])


# Input assets
for path in [
    "/Game/VehicleTemplate/Input/Actions/IA_LookAround",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_Default",
    "/Game/Input/Actions/IA_Look",
    "/Game/Input/Actions/IA_MouseLook",
    "/Game/Input/IMC_MouseLook",
    "/Game/Input/IMC_Default",
]:
    exists = a.does_asset_exist(path)
    log("ASSET " + path + " exists=" + str(exists))
    if not exists:
        continue
    obj = a.load_asset(path)
    log("  class=" + str(obj.get_class().get_name()))
    for prop in ["value_type", "action_description", "consume_input", "trigger_when_paused"]:
        try:
            log("  " + prop + "=" + str(obj.get_editor_property(prop)))
        except Exception:
            pass
    try:
        mappings = obj.get_editor_property("mappings")
        log("  mappings=" + str(len(mappings)))
        for mapping in mappings:
            try:
                action = mapping.get_editor_property("action")
                key = mapping.get_editor_property("key")
                log("  MAP action=" + str(action) + " key=" + str(key))
                try:
                    mods = mapping.get_editor_property("modifiers")
                    log("    modifiers=" + str(mods))
                except Exception:
                    pass
            except Exception as exc:
                log("  MAP FAIL " + repr(exc) + " " + str(mapping))
    except Exception as exc:
        log("  mappings FAIL " + repr(exc))

# Vehicle camera defaults
for path in [
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Traffic/BP_TrafficCar",
]:
    cls = a.load_blueprint_class(path)
    cdo = u.get_default_object(cls)
    log("PAWN " + path)
    for prop in ["use_controller_rotation_pitch", "use_controller_rotation_yaw", "use_controller_rotation_roll"]:
        try:
            log("  " + prop + "=" + str(cdo.get_editor_property(prop)))
        except Exception as exc:
            log("  " + prop + " FAIL " + repr(exc))
    for arm_name in ["back_spring_arm", "BackSpringArm", "spring_arm"]:
        try:
            arm = cdo.get_editor_property(arm_name)
            log("  arm " + arm_name + "=" + str(arm))
            if arm:
                for p in [
                    "use_pawn_control_rotation",
                    "inherit_pitch",
                    "inherit_yaw",
                    "inherit_roll",
                    "b_enable_camera_lag",
                    "do_collision_test",
                    "relative_rotation",
                    "target_arm_length",
                ]:
                    try:
                        log("    " + p + "=" + str(arm.get_editor_property(p)))
                    except Exception:
                        pass
        except Exception:
            pass

# Read live graphs
for path in [
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_TrafficLane",
    "/Game/Traffic/BP_StopSign",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Pedestrians/BP_WalkRoute",
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_camsph.txt")).write_text(dsl, encoding="utf8")
    log("READ " + path + " len=" + str(len(dsl)))
    for token in ["IA_LookAround", "LookAround", "Pitch", "Sphere", "SetVisibility", "Hidden", "Lane", "Debug"]:
        if token in dsl:
            log("  has " + token)

# Traffic actor defaults
for path in [
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_TrafficLane",
    "/Game/Traffic/BP_StopSign",
    "/Game/Traffic/BP_TrafficManager",
]:
    cdo = u.get_default_object(a.load_blueprint_class(path))
    log("ACTOR " + path)
    for prop in ["hidden", "actor_hidden_in_game"]:
        try:
            log("  " + prop + "=" + str(cdo.get_editor_property(prop)))
        except Exception:
            pass
    try:
        comps = cdo.get_components_by_class(u.ActorComponent)
        log("  comps=" + str(len(comps)))
        for comp in comps:
            extra = ""
            try:
                extra += " vis=" + str(comp.get_editor_property("visible"))
            except Exception:
                pass
            try:
                extra += " hidden=" + str(comp.get_editor_property("hidden_in_game"))
            except Exception:
                pass
            try:
                extra += " mesh=" + str(comp.get_editor_property("static_mesh"))
            except Exception:
                pass
            log("  COMP " + comp.get_name() + " " + comp.get_class().get_name() + extra)
    except Exception as exc:
        log("  comps FAIL " + repr(exc))

# Level actors that look like spheres
world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
log("LEVEL actors=" + str(len(actors)))
sphere_hits = 0
for actor in actors:
    label = actor.get_actor_label()
    cls = actor.get_class().get_name()
    mesh_name = ""
    try:
        smc = actor.get_component_by_class(u.StaticMeshComponent)
        if smc and smc.static_mesh:
            mesh_name = smc.static_mesh.get_name()
    except Exception:
        pass
    if "Sphere" in mesh_name or "sphere" in label.lower() or "Light" in label or "Traffic" in cls:
        sphere_hits += 1
        if sphere_hits <= 40:
            loc = actor.get_actor_location()
            log("LVL " + label + " cls=" + cls + " mesh=" + mesh_name + " loc=" + str(loc))
log("LVL sphere-like=" + str(sphere_hits))
log("done")
