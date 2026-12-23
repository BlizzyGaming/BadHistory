"""Dump ABP_Unarmed, vehicle bounds, mesh tick flags, and sit-asset search."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("ANIM2 " + str(msg))


dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "", False)).get_editor_property("dsl")
(out / "ABP_Unarmed_now.txt").write_text(dsl or "", encoding="utf8")
log("ABP len " + str(len(dsl or "")))

abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("ABP class " + str(abp.get_class().get_name()))
for prop in ["target_skeleton", "parent_class", "blueprint_type"]:
    try:
        log("ABP " + prop + "=" + str(abp.get_editor_property(prop)))
    except Exception as exc:
        log("ABP " + prop + " FAIL " + repr(exc))

try:
    gen = abp.generated_class()
    cdo = u.get_default_object(gen)
    log("ABP CDO " + str(cdo))
    for name in ["GroundSpeed", "Speed", "Direction", "ShouldMove", "IsFalling", "Velocity"]:
        try:
            log("ABPVAR " + name + "=" + str(cdo.get_editor_property(name)))
        except Exception as exc:
            log("ABPVAR " + name + " FAIL " + repr(exc))
except Exception as exc:
    log("ABP CDO FAIL " + repr(exc))

ped = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
mesh = ped.get_editor_property("mesh")
for prop in [
    "pause_anims",
    "no_skeleton_update",
    "component_use_fixed_skel_bounds",
    "visibility_based_anim_tick_option",
    "enable_update_rate_optimizations",
    "propagate_curves_to_followers",
    "disable_post_process_blueprint",
    "anim_class",
    "animation_mode",
    "override_materials",
]:
    try:
        log("PEDMESH " + prop + "=" + str(mesh.get_editor_property(prop)))
    except Exception as exc:
        log("PEDMESH " + prop + " FAIL " + repr(exc))
try:
    tick = mesh.get_editor_property("primary_component_tick")
    log("PEDTICK " + str(tick))
    for prop in ["start_with_tick_enabled", "tick_even_when_paused", "allow_tick_on_dedicated_server"]:
        try:
            log("PEDTICK " + prop + "=" + str(tick.get_editor_property(prop)))
        except Exception as exc:
            log("PEDTICK " + prop + " FAIL " + repr(exc))
except Exception as exc:
    log("PEDTICK FAIL " + repr(exc))

player = u.get_default_object(a.load_blueprint_class("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"))
pmesh = player.get_editor_property("mesh")
try:
    tick = pmesh.get_editor_property("primary_component_tick")
    log("PLAYERTICK start=" + str(tick.get_editor_property("start_with_tick_enabled")))
except Exception as exc:
    log("PLAYERTICK FAIL " + repr(exc))

car_mesh = a.load_asset("/Game/Vehicles/SportsCar/SKM_SportsCar")
try:
    bounds = car_mesh.get_bounds()
    log("CARBOUNDS origin=" + str(bounds.origin) + " extent=" + str(bounds.box_extent) + " radius=" + str(bounds.sphere_radius))
except Exception as exc:
    log("CARBOUNDS FAIL " + repr(exc))
try:
    box = car_mesh.get_bounding_box()
    log("CARBOX " + str(box))
except Exception as exc:
    log("CARBOX FAIL " + repr(exc))
try:
    imported = car_mesh.get_imported_bounds()
    log("CARIMPORT " + str(imported))
except Exception as exc:
    log("CARIMPORT FAIL " + repr(exc))

manny = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
try:
    bounds = manny.get_bounds()
    log("MANNYBOUNDS origin=" + str(bounds.origin) + " extent=" + str(bounds.box_extent))
except Exception as exc:
    log("MANNYBOUNDS FAIL " + repr(exc))

# Engine/plugin sit search
registry = u.AssetRegistryHelpers.get_asset_registry()
found = []
for root in ["/Game", "/Engine", "/ControlRig", "/IKRig"]:
    try:
        assets = registry.get_assets_by_path(root, True)
    except Exception:
        continue
    for asset in assets:
        name = str(asset.asset_name).lower()
        if any(key in name for key in ["sit", "driv", "seat"]):
            found.append(str(asset.package_name))
log("SITFOUND " + str(len(found)))
for item in found[:60]:
    log("SIT " + item)

# Animation creation APIs
for name in [
    "AnimSequenceFactory",
    "AnimBlueprintFactory",
    "PoseAssetFactory",
    "AnimationBlueprintLibrary",
    "AnimPoseExtensions",
    "AnimationLibrary",
    "ControlRigBlueprintFactory",
]:
    log("API " + name + "=" + str(hasattr(u, name)))

# Bone names
try:
    skel = a.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin")
    log("SKEL bones via skeleton")
    if hasattr(skel, "get_editor_property"):
        pass
except Exception as exc:
    log("SKEL FAIL " + repr(exc))

# List unarmed blend space
bs = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run")
log("BS " + str(bs))
try:
    log("BS skeleton " + str(bs.get_editor_property("skeleton")))
except Exception as exc:
    log("BS skeleton FAIL " + repr(exc))

log("done")
