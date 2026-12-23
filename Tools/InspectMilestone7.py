"""Dump character, HUD, input, NPC, traffic, sockets, and combat-related assets for Milestone 7."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M7I " + str(msg)[:1200])


def dump(path, name):
    if not a.does_asset_exist(path):
        log("MISSING " + path)
        return
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
    (out / name).write_text(dsl or "", encoding="utf8")
    bp = a.load_asset(path)
    try:
        vars_ = [str(x) for x in b.get_blueprint_variable_names(bp)]
    except Exception as exc:
        vars_ = ["ERR " + repr(exc)]
    log(name + " len=" + str(len(dsl or "")) + " vars=" + ",".join(vars_[:80]))


for path, name in [
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "M7_Character.txt"),
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController", "M7_Controller.txt"),
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "M7_GameMode.txt"),
    ("/Game/Pedestrians/BP_CityMode", "M7_CityMode.txt"),
    ("/Game/Pedestrians/BP_StreetHUD", "M7_StreetHUD.txt"),
    ("/Game/Pedestrians/BP_Population", "M7_Population.txt"),
    ("/Game/Pedestrians/BP_Pedestrian", "M7_Pedestrian.txt"),
    ("/Game/Pedestrians/ABP_NPCLocomotion", "M7_NPCLocomotion.txt"),
    ("/Game/Vehicles/BP_Silverline", "M7_Silverline.txt"),
    ("/Game/Vehicles/BP_VegasMode", "M7_VegasMode.txt"),
    ("/Game/Vehicles/BP_DriveHUD", "M7_DriveHUD.txt"),
    ("/Game/Traffic/BP_TrafficCar", "M7_TrafficCar.txt"),
    ("/Game/Traffic/BP_TrafficManager", "M7_TrafficManager.txt"),
    ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "M7_ABP_Unarmed.txt"),
]:
    dump(path, name)

# Input mappings
for path in [
    "/Game/Input/IMC_Default",
    "/Game/Input/IMC_MouseLook",
    "/Game/Input/Actions/IA_Jump",
    "/Game/Input/Actions/IA_Move",
    "/Game/Input/Actions/IA_Look",
    "/Game/Input/Actions/IA_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_Default",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook",
]:
    if not a.does_asset_exist(path):
        log("NOINPUT " + path)
        continue
    obj = a.load_asset(path)
    log("INPUT " + path + " class=" + obj.get_class().get_name())
    try:
        log("  value_type=" + str(obj.get_editor_property("value_type")))
    except Exception:
        pass
    try:
        data = obj.get_editor_property("default_key_mappings")
        mappings = data.get_editor_property("mappings")
        for mapping in mappings:
            action = mapping.get_editor_property("action")
            key = mapping.get_editor_property("key")
            an = action.get_name() if action else "None"
            try:
                kn = str(key.get_editor_property("key_name"))
            except Exception:
                kn = str(key)
            log("  map " + an + " -> " + kn)
    except Exception as exc:
        log("  maperr " + repr(exc))

# Mesh sockets
for mesh_path in [
    "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
    "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple",
    "/Game/Characters/Mannequins/Meshes/SK_Mannequin",
]:
    mesh = a.load_asset(mesh_path)
    if not mesh:
        log("NOMESH " + mesh_path)
        continue
    log("MESH " + mesh_path + " class=" + mesh.get_class().get_name())
    try:
        sockets = mesh.get_editor_property("sockets")
        log("  sockets=" + str(len(sockets) if sockets else 0))
        if sockets:
            for s in sockets:
                log("  sock " + str(s.get_editor_property("socket_name")))
    except Exception as exc:
        log("  sockerr " + repr(exc))
    try:
        skel = mesh.get_editor_property("skeleton")
        log("  skeleton=" + str(skel.get_path_name() if skel else None))
        if skel:
            try:
                ss = skel.get_editor_property("sockets")
                log("  skelsockets=" + str(len(ss) if ss else 0))
                if ss:
                    for s in ss:
                        log("  skelsock " + str(s.get_editor_property("socket_name")))
            except Exception as exc:
                log("  skelsockerr " + repr(exc))
    except Exception as exc:
        log("  skelerr " + repr(exc))

# Character CDO camera/mesh
char_cls = a.load_blueprint_class("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = u.get_default_object(char_cls)
log("CHAR mesh=" + str(cdo.get_editor_property("mesh").get_skeletal_mesh_asset() if hasattr(cdo.get_editor_property("mesh"), "get_skeletal_mesh_asset") else cdo.get_editor_property("mesh")))
try:
    meshc = cdo.get_editor_property("mesh")
    log("CHAR anim=" + str(meshc.get_editor_property("anim_class")))
    log("CHAR relrot=" + str(meshc.get_editor_property("relative_rotation")))
    log("CHAR relloc=" + str(meshc.get_editor_property("relative_location")))
except Exception as exc:
    log("CHAR mesherr " + repr(exc))

# Available engine audio/fx
for p in [
    "/Engine/EngineSounds/1kSineTonePing",
    "/Engine/VREditor/Sounds/UI/Click_on_Button",
    "/Engine/EditorSounds/Notifications/CompileSuccess_Cue",
    "/Game/StarterContent/Audio",
    "/Engine/BasicShapes/Cube",
    "/Engine/BasicShapes/Cylinder",
    "/Engine/BasicShapes/Sphere",
    "/Niagara/DefaultAssets",
]:
    log("ASSET " + p + " exists=" + str(a.does_asset_exist(p) or a.does_directory_exist(p)))

# List Content folders
for folder in ["/Game", "/Game/Characters", "/Game/Pedestrians", "/Game/Traffic", "/Game/Vehicles", "/Game/Input"]:
    try:
        assets = a.list_assets(folder, True, False)
        log("LIST " + folder + " count=" + str(len(assets)))
    except Exception as exc:
        log("LISTERR " + folder + " " + repr(exc))

# Current map
try:
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    log("MAP " + str(world.get_path_name() if world else None))
except Exception as exc:
    log("MAPERR " + repr(exc))

# Anim montage / slot check
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("ABP class=" + str(abp.get_class().get_name() if abp else None))

# Bone names
mesh = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
try:
    skel = mesh.get_editor_property("skeleton")
    bones = u.AnimationLibrary.get_bone_names(skel) if hasattr(u, "AnimationLibrary") else []
    log("BONES " + ",".join([str(x) for x in bones[:80]]))
except Exception as exc:
    log("BONEERR " + repr(exc))
    try:
        log("SKELDIR " + ",".join([n for n in dir(mesh) if "bone" in n.lower() or "socket" in n.lower()][:40]))
    except Exception:
        pass

log("done")
