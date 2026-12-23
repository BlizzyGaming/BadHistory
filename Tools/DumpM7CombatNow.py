import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary

paths = [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_Weapon",
]
for path in paths:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    name = path.split("/")[-1]
    (out / (name + "_m7c.txt")).write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    vars_ = []
    try:
        vars_ = [str(x) for x in b.list_member_variable_names(bp)]
    except Exception:
        vars_ = []
    u.log("M7C dump " + name + " len=" + str(len(dsl)) + " vars=" + ",".join(vars_[:50]))

# sockets and ABP
mesh = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
for sock_name in ["HandGrip_R", "HandGrip_L", "weapon_r", "weapon_l", "hand_r", "hand_l"]:
    try:
        sock = mesh.find_socket(sock_name)
        u.log("M7C sock " + sock_name + " " + str(bool(sock)))
        if sock:
            u.log("M7C sockloc " + sock_name + " " + str(sock.get_editor_property("relative_location")) + " " + str(sock.get_editor_property("relative_rotation")) + " bone=" + str(sock.get_editor_property("bone_name")))
    except Exception as exc:
        u.log("M7C sock fail " + sock_name + " " + repr(exc))

for gun in ["SM_M1911", "SM_Revolver", "SM_Shotgun", "SM_Rifle"]:
    sm = a.load_asset("/Game/Combat/Weapons/Meshes/" + gun)
    box = sm.get_bounding_box()
    socks = []
    for sn in ["Muzzle", "LeftGrip", "Grip"]:
        try:
            s = sm.find_socket(sn)
            socks.append(sn + "=" + (str(s.get_editor_property("relative_location")) if s else "none"))
        except Exception as exc:
            socks.append(sn + " err")
    u.log("M7C gun " + gun + " min=" + str(box.min) + " max=" + str(box.max) + " " + ",".join(socks))

# schema probes
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for node in [
    "KismetSystemLibrary.LineTraceSingle",
    "KismetSystemLibrary.LineTraceSingleByChannel",
    "GameplayStatics.BreakHitResult",
    "GameplayStatics.SpawnDecalAtLocation",
    "GameplayStatics.SpawnDecalAttached",
    "GameplayStatics.SpawnEmitterAtLocation",
    "GameplayStatics.SpawnEmitterAttached",
    "KismetMathLibrary.FindLookAtRotation",
    "KismetMathLibrary.MakeRotFromX",
    "KismetMathLibrary.MakeRotFromZ",
    "PrimitiveComponent.SetVectorParameterValueOnMaterials",
    "DecalComponent.SetFadeOut",
    "AnimInstance.PlaySlotAnimationAsDynamicMontage",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7C schema " + node + " " + str(schema).replace("\n", " ")[:420])
    except Exception as exc:
        u.log("M7C schema fail " + node + " " + str(exc)[:200])

u.log("M7C niagara=" + str(hasattr(u, "NiagaraSystem")))
u.log("M7C cascade=" + str(a.does_asset_exist("/Game/Combat/FX")))
u.log("M7C done")
