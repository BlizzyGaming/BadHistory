"""Inspect mouse-look mappings, spring-arm components, and sphere materials."""
import unreal as u

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("CAM2 " + str(msg)[:1000])


def dump_imc(path):
    imc = a.load_asset(path)
    log("IMC " + path + " dir=" + ",".join([n for n in dir(imc) if "map" in n.lower() or "default" in n.lower()][:30]))
    for prop in ["mappings", "default_key_mappings", "mapping_profile_overrides"]:
        try:
            val = imc.get_editor_property(prop)
            log("  " + prop + "=" + str(val)[:800])
        except Exception as exc:
            log("  " + prop + " FAIL " + repr(exc))
    try:
        data = imc.get_editor_property("default_key_mappings")
        mappings = data.get_editor_property("mappings") if data else []
        log("  default mappings count=" + str(len(mappings)))
        for mapping in mappings:
            action = mapping.get_editor_property("action")
            key = mapping.get_editor_property("key")
            log("  MAP " + str(action) + " <- " + str(key))
            try:
                log("    mods=" + str(mapping.get_editor_property("modifiers")))
            except Exception:
                pass
    except Exception as exc:
        log("  default mappings FAIL " + repr(exc))


for path in [
    "/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_Default",
    "/Game/Input/IMC_MouseLook",
    "/Game/Input/IMC_Default",
]:
    dump_imc(path)

# Spring arm via component list
for path in [
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
    "/Game/Vehicles/BP_Silverline",
]:
    cdo = u.get_default_object(a.load_blueprint_class(path))
    log("PAWN " + path)
    try:
        comps = cdo.get_components_by_class(u.ActorComponent)
        log("  comps=" + str(len(comps)))
        for comp in comps:
            log("  COMP " + comp.get_name() + " " + comp.get_class().get_name())
            if "SpringArm" in comp.get_class().get_name() or "Camera" in comp.get_class().get_name():
                for p in [
                    "use_pawn_control_rotation",
                    "inherit_pitch",
                    "inherit_yaw",
                    "inherit_roll",
                    "do_collision_test",
                    "relative_rotation",
                    "target_arm_length",
                    "b_enable_camera_lag",
                ]:
                    try:
                        log("    " + p + "=" + str(comp.get_editor_property(p)))
                    except Exception as exc:
                        log("    " + p + " FAIL " + repr(exc))
    except Exception as exc:
        log("  comps FAIL " + repr(exc))

# Sphere materials in the level
world = u.EditorLevelLibrary.get_editor_world()
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
counts = {}
gray = 0
for actor in actors:
    try:
        smc = actor.get_component_by_class(u.StaticMeshComponent)
    except Exception:
        smc = None
    if not smc or not smc.static_mesh:
        continue
    if smc.static_mesh.get_name() != "Sphere":
        continue
    label = actor.get_actor_label()
    counts[label] = counts.get(label, 0) + 1
    mat = None
    try:
        mat = smc.get_material(0)
    except Exception:
        pass
    mat_name = mat.get_name() if mat else "None"
    if mat_name in ("None", "WorldGridMaterial", "DefaultMaterial", "BasicShapeMaterial") or "Grid" in mat_name:
        gray += 1
        if gray <= 12:
            log("GRAY " + label + " mat=" + mat_name + " loc=" + str(actor.get_actor_location()) + " scale=" + str(actor.get_actor_scale3d()))
    elif counts[label] <= 1:
        log("SPHERE " + label + " mat=" + mat_name + " loc=" + str(actor.get_actor_location()))
log("SPHERE LABELS " + str(counts))
log("GRAYCOUNT " + str(gray))

# Schemas for camera edits
for bp, names in [
    ("/Game/Vehicles/BP_Silverline", [
        "SceneComponent.K2_AddLocalRotation",
        "SceneComponent.K2_SetRelativeRotation",
        "SceneComponent.RelativeRotation",
        "PlayerController.GetInputMouseDelta",
        "KismetMathLibrary.MakeRotator",
        "KismetMathLibrary.FClamp",
        "KismetMathLibrary.BreakRotator",
    ]),
    ("/Game/Traffic/BP_TrafficLight", [
        "SceneComponent.SetVisibility",
        "SceneComponent.SetHiddenInGame",
        "Actor.SetActorHiddenInGame",
        "StaticMeshComponent.SetStaticMesh",
    ]),
]:
    for name in names:
        try:
            schema = d.call_method("Schema", (bp, name))
            log("SCHEMA " + name + " " + str(schema)[:400])
        except Exception as exc:
            log("SCHEMA " + name + " FAIL " + repr(exc))

log("done")
