import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary

paths = [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_Weapon_M1911",
    "/Game/Combat/BP_Weapon_Revolver",
    "/Game/Combat/BP_Weapon_Shotgun",
    "/Game/Combat/BP_Weapon_Rifle",
    "/Game/Pedestrians/BP_Population",
]

for path in paths:
    bp = a.load_asset(path)
    ok = b.compile_blueprint(bp) if bp else False
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    name = path.split("/")[-1]
    (out / (name + "_m7state.txt")).write_text(dsl, encoding="utf8")
    vars_ = []
    try:
        vars_ = [str(x) for x in b.list_member_variable_names(bp)]
    except Exception:
        vars_ = []
    u.log("M7S " + name + " compile=" + str(ok) + " len=" + str(len(dsl)) + " vars=" + ",".join(vars_[:40]))

assets = [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
    "/Game/Combat/Weapons/Materials/M_M1911",
    "/Game/Combat/Weapons/Materials/M_Revolver",
    "/Game/Combat/Weapons/Materials/M_Rifle",
    "/Game/Combat/Weapons/Materials/M_ShotgunMetal",
    "/Game/Combat/Weapons/Materials/M_ShotgunWood",
    "/Game/Combat/Audio/SA_Weapon",
    "/Game/Combat/Audio/SC_Weapon",
]
for path in assets:
    u.log("M7S asset " + path + " " + str(a.does_asset_exist(path)))

for mesh_path in [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
]:
    mesh = a.load_asset(mesh_path)
    sockets = []
    try:
        sockets = [str(s) for s in mesh.get_editor_property("sockets")]
    except Exception as e:
        sockets = ["err " + str(e)]
    mats = []
    try:
        for i, sm in enumerate(mesh.get_editor_property("static_materials")):
            mat = sm.get_editor_property("material_interface")
            mats.append(str(i) + ":" + (mat.get_path_name() if mat else "None"))
    except Exception as e:
        mats = ["err " + str(e)]
    u.log("M7S mesh " + mesh_path + " sockets=" + str(sockets) + " mats=" + str(mats))

u.log("M7S dump complete")
