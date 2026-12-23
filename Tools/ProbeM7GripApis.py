"""Probe socket, AnimGraph, Niagara, and weapon-mesh APIs for grip fixes."""
import unreal as u

def log(msg):
    u.log("M7API " + str(msg))

mesh = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Meshes/SM_M1911")
log("mesh=" + str(mesh))
log("mesh methods=" + ",".join([n for n in dir(mesh) if "sock" in n.lower() or "socket" in n.lower()]))
log("has StaticMeshSocket=" + str(hasattr(u, "StaticMeshSocket")))
log("has EditorStaticMeshLibrary=" + str(hasattr(u, "EditorStaticMeshLibrary")))
if hasattr(u, "EditorStaticMeshLibrary"):
    log("esml=" + ",".join([n for n in dir(u.EditorStaticMeshLibrary) if "sock" in n.lower() or "socket" in n.lower()]))
log("has StaticMeshEditorSubsystem=" + str(hasattr(u, "StaticMeshEditorSubsystem")))
if hasattr(u, "StaticMeshEditorSubsystem"):
    try:
        sub = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
        log("smes=" + ",".join([n for n in dir(sub) if "sock" in n.lower() or "socket" in n.lower()]))
    except Exception as exc:
        log("smes fail " + repr(exc))

# Niagara
log("has NiagaraSystem=" + str(hasattr(u, "NiagaraSystem")))
log("has NiagaraFunctionLibrary=" + str(hasattr(u, "NiagaraFunctionLibrary")))
assets = u.EditorAssetLibrary.list_assets("/Game", True, False)
niagara = [p for p in assets if "Niagara" in p or "NS_" in p or "NE_" in p]
log("niagara count=" + str(len(niagara)))
for p in niagara[:20]:
    log("niagara " + p)

# AnimBP
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("abp=" + str(abp) + " class=" + str(abp.get_class().get_name() if abp else None))
if abp:
    log("abp methods=" + ",".join([n for n in dir(abp) if "anim" in n.lower() or "graph" in n.lower()][:40]))
    try:
        graphs = u.BlueprintEditorLibrary.get_all_graphs(abp) if hasattr(u.BlueprintEditorLibrary, "get_all_graphs") else []
        log("abp graphs=" + str(len(graphs)))
        for g in graphs:
            log("graph " + g.get_name() + " class=" + g.get_class().get_name())
    except Exception as exc:
        log("graphs fail " + repr(exc))

# Character components
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
try:
    names = u.BlueprintEditorLibrary.get_blueprint_variable_names(bp)
    log("char vars=" + ",".join([str(n) for n in names]))
except Exception as exc:
    log("char vars fail " + repr(exc))

# Physical materials
for p in [
    "/Game/Combat/Physics/PM_Concrete",
    "/Game/Combat/Physics/PM_Asphalt",
    "/Game/Combat/Physics/PM_Wood",
    "/Game/Combat/Physics/PM_Metal",
    "/Game/Combat/Physics/PM_Glass",
    "/Game/Combat/Physics/PM_Dirt",
    "/Game/Combat/Physics/PM_Flesh",
]:
    asset = u.EditorAssetLibrary.load_asset(p)
    if asset:
        try:
            log("pm " + p.split("/")[-1] + " surface=" + str(asset.get_editor_property("surface_type")))
        except Exception as exc:
            log("pm " + p + " fail " + repr(exc))
    else:
        log("pm missing " + p)

# Sample mesh vertices extremes for grip placement
for path in [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
]:
    m = u.EditorAssetLibrary.load_asset(path)
    try:
        lod = m.get_editor_property("render_data")
        log("render_data " + m.get_name() + "=" + str(lod))
    except Exception as exc:
        log("render_data fail " + m.get_name() + " " + repr(exc))
    try:
        desc = u.EditorStaticMeshLibrary.get_lod_screen_sizes(m) if hasattr(u, "EditorStaticMeshLibrary") else None
        log("lod " + m.get_name() + " " + str(desc))
    except Exception as exc:
        log("lod fail " + repr(exc))

log("done")
