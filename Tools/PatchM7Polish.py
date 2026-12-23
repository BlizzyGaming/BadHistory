"""Wire realistic weapons, spatial audio, ragdoll death, and body cleanup."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
tools = u.AssetToolsHelpers.get_asset_tools()


def log(msg):
    u.log("M7P " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    (out / (path.split("/")[-1] + "_m7p_src.txt")).write_text(source or "", encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7p.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def add_vars(path, groups):
    bp = a.load_asset(path)
    existing = set()
    try:
        existing = set(str(x) for x in b.list_member_variable_names(bp))
    except Exception:
        existing = set()
    type_map = {
        "bool": b.get_basic_type_by_name("bool"),
        "int": b.get_basic_type_by_name("int"),
        "float": b.get_basic_type_by_name("float"),
        "staticmesh": b.get_object_reference_type(u.StaticMesh.static_class()),
        "sound": b.get_object_reference_type(u.SoundBase.static_class()),
        "atten": b.get_object_reference_type(u.SoundAttenuation.static_class()),
        "conc": b.get_object_reference_type(u.SoundConcurrency.static_class()),
        "material": b.get_object_reference_type(u.MaterialInterface.static_class()),
        "static": b.get_object_reference_type(u.StaticMeshComponent.static_class()),
        "name": b.get_basic_type_by_name("name"),
    }
    for kind, names in groups.items():
        typed = type_map[kind]
        for name in names.split():
            if name in existing:
                continue
            try:
                b.add_member_variable(bp, name, typed)
                b.set_blueprint_variable_instance_editable(bp, name, True)
            except Exception as exc:
                log("var skip " + path + " " + name + " " + repr(exc))
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)


def create_child(name, parent_path):
    path = "/Game/Combat/" + name
    if not a.does_asset_exist(path):
        factory = u.BlueprintFactory()
        factory.set_editor_property("parent_class", a.load_blueprint_class(parent_path))
        bp = tools.create_asset(name, "/Game/Combat", u.Blueprint, factory)
        a.save_loaded_asset(bp)
        log("created " + path)
    return path


def set_defaults(path, values):
    bp = a.load_asset(path)
    cls = a.load_blueprint_class(path)
    cdo = u.get_default_object(cls)
    cdo.modify()
    for key, value in values.items():
        assigned = False
        for candidate in (key, "".join([part.capitalize() for part in key.split("_")]), key.replace("_", "")):
            try:
                cdo.set_editor_property(candidate, value)
                assigned = True
                break
            except Exception:
                continue
        if not assigned:
            log("default skip " + path + " " + key)
    a.save_loaded_asset(bp, False)


def must_replace(text, old, new, label):
    if old not in text:
        raise RuntimeError("missing snippet " + label)
    return text.replace(old, new)


def play(sound, volume="0.85", pitch="1.0"):
    return (
        '(`GameplayStatics.PlaySoundAtLocation` "' + sound + '" (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) '
        + volume + " " + pitch + ' 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self null)'
    )


# Raise muzzle sockets onto the barrels.
for name, z in (("SM_Shotgun", 9.2), ("SM_Rifle", 8.4), ("SM_M1911", 10.6), ("SM_Revolver", 12.4)):
    mesh = a.load_asset("/Game/Combat/Weapons/Meshes/" + name)
    sock = mesh.find_socket("Muzzle") if mesh else None
    if sock:
        loc = sock.get_editor_property("relative_location")
        sock.set_editor_property("relative_location", u.Vector(loc.x, loc.y, z))
        a.save_loaded_asset(mesh, False)
        log("muzzle z " + name + "=" + str(z))

# --- Weapon data architecture ---
add_vars("/Game/Combat/BP_Weapon", {
    "staticmesh": "WeaponMesh",
    "material": "WeaponMaterial WeaponMaterialB",
    "sound": "FireSound FireSoundFar ReloadSound ReloadSoundB EmptySound EquipSound HolsterSound",
    "atten": "FireAttenuation",
    "conc": "FireConcurrency",
    "float": "MuzzleForward GripPitch GripYaw GripRoll HolsterX HolsterY HolsterZ",
    "name": "GripSocket MuzzleSocket",
})
weapon_defs = {
    "BP_Weapon_M1911": {
        "weapon_mesh": a.load_asset("/Game/Combat/Weapons/Meshes/SM_M1911"),
        "weapon_material": a.load_asset("/Game/Combat/Weapons/Materials/M_M1911"),
        "fire_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Fire_Near"),
        "fire_sound_far": a.load_asset("/Game/Combat/Audio/SW_M1911_Fire_Far"),
        "reload_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Reload"),
        "reload_sound_b": a.load_asset("/Game/Combat/Audio/SW_M1911_ReloadSlide"),
        "empty_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Empty"),
        "equip_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Equip"),
        "holster_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Holster"),
        "fire_attenuation": a.load_asset("/Game/Combat/Audio/SA_Weapon"),
        "fire_concurrency": a.load_asset("/Game/Combat/Audio/SC_Weapon"),
        "muzzle_forward": 16.8,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
    "BP_Weapon_Revolver": {
        "weapon_mesh": a.load_asset("/Game/Combat/Weapons/Meshes/SM_Revolver"),
        "weapon_material": a.load_asset("/Game/Combat/Weapons/Materials/M_Revolver"),
        "fire_sound": a.load_asset("/Game/Combat/Audio/SW_Revolver_Fire_Near"),
        "fire_sound_far": a.load_asset("/Game/Combat/Audio/SW_Revolver_Fire_Far"),
        "reload_sound": a.load_asset("/Game/Combat/Audio/SW_Revolver_Reload"),
        "reload_sound_b": a.load_asset("/Game/Combat/Audio/SW_Revolver_ReloadClose"),
        "empty_sound": a.load_asset("/Game/Combat/Audio/SW_Revolver_Empty"),
        "equip_sound": a.load_asset("/Game/Combat/Audio/SW_Revolver_Equip"),
        "holster_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Holster"),
        "fire_attenuation": a.load_asset("/Game/Combat/Audio/SA_Weapon"),
        "fire_concurrency": a.load_asset("/Game/Combat/Audio/SC_Weapon"),
        "muzzle_forward": 30.6,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
    "BP_Weapon_Shotgun": {
        "weapon_mesh": a.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun"),
        "weapon_material": a.load_asset("/Game/Combat/Weapons/Materials/M_ShotgunMetal"),
        "weapon_material_b": a.load_asset("/Game/Combat/Weapons/Materials/M_ShotgunWood"),
        "fire_sound": a.load_asset("/Game/Combat/Audio/SW_Shotgun_Fire_Near"),
        "fire_sound_far": a.load_asset("/Game/Combat/Audio/SW_Shotgun_Fire_Far"),
        "reload_sound": a.load_asset("/Game/Combat/Audio/SW_Shotgun_Reload"),
        "reload_sound_b": a.load_asset("/Game/Combat/Audio/SW_Shotgun_ReloadPump"),
        "empty_sound": a.load_asset("/Game/Combat/Audio/SW_Shotgun_Empty"),
        "equip_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Equip"),
        "holster_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Holster"),
        "fire_attenuation": a.load_asset("/Game/Combat/Audio/SA_Weapon"),
        "fire_concurrency": a.load_asset("/Game/Combat/Audio/SC_Weapon"),
        "muzzle_forward": 61.6,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
    "BP_Weapon_Rifle": {
        "weapon_mesh": a.load_asset("/Game/Combat/Weapons/Meshes/SM_Rifle"),
        "weapon_material": a.load_asset("/Game/Combat/Weapons/Materials/M_Rifle"),
        "fire_sound": a.load_asset("/Game/Combat/Audio/SW_Rifle_Fire_Near"),
        "fire_sound_far": a.load_asset("/Game/Combat/Audio/SW_Rifle_Fire_Far"),
        "reload_sound": a.load_asset("/Game/Combat/Audio/SW_Rifle_Reload"),
        "reload_sound_b": a.load_asset("/Game/Combat/Audio/SW_Rifle_ReloadIn"),
        "empty_sound": a.load_asset("/Game/Combat/Audio/SW_Rifle_Empty"),
        "equip_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Equip"),
        "holster_sound": a.load_asset("/Game/Combat/Audio/SW_M1911_Holster"),
        "fire_attenuation": a.load_asset("/Game/Combat/Audio/SA_Weapon"),
        "fire_concurrency": a.load_asset("/Game/Combat/Audio/SC_Weapon"),
        "muzzle_forward": 61.9,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
}
for name, values in weapon_defs.items():
    path = create_child(name, "/Game/Combat/BP_Weapon")
    b.compile_blueprint(a.load_asset(path))
    set_defaults(path, values)

# --- Character ---
char = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
add_vars(char, {
    "static": "GunMesh",
    "float": "ReloadSoundAt",
    "bool": "ReloadSoundPlayed",
})
dsl = read(char)
if "SW_M1911_Fire_Near" in dsl and "GunMesh" in dsl:
    log("character already patched")
else:
        dsl = must_replace(
        dsl,
        "  (`SceneComponent.SetVisibility` _returnvalue_2 false false))",
        """  (`SceneComponent.SetVisibility` _returnvalue_2 false false)
      (bind _returnvalue_3 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
      (set `self.GunMesh` _returnvalue_3)
      (`StaticMeshComponent.SetStaticMesh` _returnvalue_3 "/Game/Combat/Weapons/Meshes/SM_M1911.SM_M1911")
      (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_3 "NoCollision")
      (`PrimitiveComponent.SetMaterial` _returnvalue_3 0 "/Game/Combat/Weapons/Materials/M_M1911.M_M1911")
      (`SceneComponent.SetVisibility` _returnvalue_3 false false))""",
        "char begin gunmesh",
    )
    dsl = must_replace(
        dsl,
        """      (`SceneComponent.SetVisibility` (`self.GunBody`) false false)
          (`SceneComponent.SetVisibility` (`self.GunBarrel`) false false))""",
        """      (`SceneComponent.SetVisibility` (`self.GunBody`) false false)
          (`SceneComponent.SetVisibility` (`self.GunBarrel`) false false)
          (`SceneComponent.SetVisibility` (`self.GunMesh`) false false))""",
        "char unarmed hide",
    )
    old_draw = """      (`SceneComponent.SetVisibility` (`self.GunBody`) true false)
          (`SceneComponent.SetVisibility` (`self.GunBarrel`) true false)
          (`SceneComponent.K2_AttachToComponent` (`self.GunBody`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
          (`SceneComponent.K2_AttachToComponent` (`self.GunBarrel`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
          (`SceneComponent.SetRelativeScale3D` (`self.GunBody`) (`KismetMathLibrary.SelectVector` (0.28 0.045 0.08) (`KismetMathLibrary.SelectVector` (0.34 0.05 0.09) (`KismetMathLibrary.SelectVector` (0.2 0.045 0.09) (0.16 0.04 0.08) (== Slot 2)) (== Slot 3)) (== Slot 4)))
          (`SceneComponent.SetRelativeScale3D` (`self.GunBarrel`) (`KismetMathLibrary.SelectVector` (0.035 0.035 0.42) (`KismetMathLibrary.SelectVector` (0.04 0.04 0.28) (`KismetMathLibrary.SelectVector` (0.03 0.03 0.16) (0.028 0.028 0.12) (== Slot 2)) (== Slot 3)) (== Slot 4)))
          (`SceneComponent.K2_SetRelativeLocation` (`self.GunBarrel`) (8.0 0.0 2.0) false true)"""
    new_draw = """      (`SceneComponent.SetVisibility` (`self.GunBody`) false false)
          (`SceneComponent.SetVisibility` (`self.GunBarrel`) false false)
          (`SceneComponent.SetVisibility` (`self.GunMesh`) true false)
          (if (== Slot 1)
            (`StaticMeshComponent.SetStaticMesh` (`self.GunMesh`) "/Game/Combat/Weapons/Meshes/SM_M1911.SM_M1911")
            (`PrimitiveComponent.SetMaterial` (`self.GunMesh`) 0 "/Game/Combat/Weapons/Materials/M_M1911.M_M1911")
            """ + play("/Game/Combat/Audio/SW_M1911_Equip.SW_M1911_Equip", "0.65") + """)
          (if (== Slot 2)
            (`StaticMeshComponent.SetStaticMesh` (`self.GunMesh`) "/Game/Combat/Weapons/Meshes/SM_Revolver.SM_Revolver")
            (`PrimitiveComponent.SetMaterial` (`self.GunMesh`) 0 "/Game/Combat/Weapons/Materials/M_Revolver.M_Revolver")
            """ + play("/Game/Combat/Audio/SW_Revolver_Equip.SW_Revolver_Equip", "0.65") + """)
          (if (== Slot 3)
            (`StaticMeshComponent.SetStaticMesh` (`self.GunMesh`) "/Game/Combat/Weapons/Meshes/SM_Shotgun.SM_Shotgun")
            (`PrimitiveComponent.SetMaterial` (`self.GunMesh`) 0 "/Game/Combat/Weapons/Materials/M_ShotgunMetal.M_ShotgunMetal")
            (`PrimitiveComponent.SetMaterial` (`self.GunMesh`) 1 "/Game/Combat/Weapons/Materials/M_ShotgunWood.M_ShotgunWood")
            """ + play("/Game/Combat/Audio/SW_M1911_Equip.SW_M1911_Equip", "0.65") + """)
          (if (== Slot 4)
            (`StaticMeshComponent.SetStaticMesh` (`self.GunMesh`) "/Game/Combat/Weapons/Meshes/SM_Rifle.SM_Rifle")
            (`PrimitiveComponent.SetMaterial` (`self.GunMesh`) 0 "/Game/Combat/Weapons/Materials/M_Rifle.M_Rifle")
            (`PrimitiveComponent.SetMaterial` (`self.GunMesh`) 1 "/Game/Combat/Weapons/Materials/M_Rifle.M_Rifle")
            """ + play("/Game/Combat/Audio/SW_M1911_Equip.SW_M1911_Equip", "0.65") + """)
          (`SceneComponent.K2_AttachToComponent` (`self.GunMesh`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
          (`SceneComponent.SetRelativeScale3D` (`self.GunMesh`) (1.0 1.0 1.0))
          (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (`KismetMathLibrary.SelectVector` (4.0 2.0 -1.0) (`KismetMathLibrary.SelectVector` (-10.0 2.0 -1.0) (`KismetMathLibrary.SelectVector` (1.0 2.0 -1.0) (2.0 2.0 -1.0) (== Slot 2)) (== Slot 3)) (== Slot 4)) false true)
          (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) false true)"""
    dsl = must_replace(dsl, old_draw, new_draw, "char draw weapon")
    dsl = must_replace(
        dsl,
        '(`GameplayStatics.PlaySound2D` "/Engine/EngineSounds/1kSineTonePing.1kSineTonePing" 0.4 1.4 0.0 null self false)',
        """(if (== (`self.WeaponSlot`) 1)
              """ + play("/Game/Combat/Audio/SW_M1911_Empty.SW_M1911_Empty", "0.8") + """
              (elif (== (`self.WeaponSlot`) 2)
                """ + play("/Game/Combat/Audio/SW_Revolver_Empty.SW_Revolver_Empty", "0.8") + """
                (elif (== (`self.WeaponSlot`) 3)
                  """ + play("/Game/Combat/Audio/SW_Shotgun_Empty.SW_Shotgun_Empty", "0.8") + """
                  (else
                    """ + play("/Game/Combat/Audio/SW_Rifle_Empty.SW_Rifle_Empty", "0.8") + "))))",
        "char empty",
    )
    dsl = must_replace(
        dsl,
        '(`GameplayStatics.PlaySound2D` "/Game/Vehicles/Audio/Skid.Skid" 0.7 1.15 0.0 null self false)',
        """(if (== (`self.WeaponSlot`) 1)
                  """ + play("/Game/Combat/Audio/SW_M1911_Fire_Near.SW_M1911_Fire_Near", "1.0", "(`KismetMathLibrary.RandomFloatInRange` 0.96 1.05)") + """
                  (elif (== (`self.WeaponSlot`) 2)
                    """ + play("/Game/Combat/Audio/SW_Revolver_Fire_Near.SW_Revolver_Fire_Near", "1.0", "(`KismetMathLibrary.RandomFloatInRange` 0.96 1.05)") + """
                    (elif (== (`self.WeaponSlot`) 3)
                      """ + play("/Game/Combat/Audio/SW_Shotgun_Fire_Near.SW_Shotgun_Fire_Near", "1.0", "(`KismetMathLibrary.RandomFloatInRange` 0.96 1.04)") + """
                      (else
                        """ + play("/Game/Combat/Audio/SW_Rifle_Fire_Near.SW_Rifle_Fire_Near", "1.0", "(`KismetMathLibrary.RandomFloatInRange` 0.97 1.04)") + "))))",
        "char fire",
    )
    dsl = must_replace(
        dsl,
        '(`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (+ (`self.K2_GetActorLocation`) (* (`self.GetActorForwardVector`) 80.0)) (0.0 0.0 55.0))) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        '(`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle")) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        "char muzzle",
    )
    dsl = must_replace(
        dsl,
        """      (`GameplayStatics.PlaySound2D` "/Engine/VREditor/Sounds/UI/Click_on_Button.Click_on_Button" 0.45 1.0 0.0 null self false))))""",
        """      (set `self.ReloadSoundPlayed` false)
          (set `self.ReloadSoundAt` (+ (`GameplayStatics.GetTimeSeconds`) (* (`self.ReloadTime`) 0.45)))
          (if (== (`self.WeaponSlot`) 1)
            """ + play("/Game/Combat/Audio/SW_M1911_ReloadOut.SW_M1911_ReloadOut", "0.75") + """
            (elif (== (`self.WeaponSlot`) 2)
              """ + play("/Game/Combat/Audio/SW_Revolver_ReloadOpen.SW_Revolver_ReloadOpen", "0.75") + """
              (elif (== (`self.WeaponSlot`) 3)
                """ + play("/Game/Combat/Audio/SW_Shotgun_ReloadShell.SW_Shotgun_ReloadShell", "0.75") + """
                (else
                  """ + play("/Game/Combat/Audio/SW_Rifle_ReloadOut.SW_Rifle_ReloadOut", "0.75") + ")))))))",
        "char reload start",
    )
    dsl = must_replace(
        dsl,
        """        (`SceneComponent.K2_AttachToComponent` (`self.GunBody`) (`self.Mesh`) "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
            (`SceneComponent.K2_AttachToComponent` (`self.GunBarrel`) (`self.Mesh`) "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
            (`SceneComponent.K2_SetRelativeLocation` (`self.GunBody`) (8.0 12.0 8.0) false true)
            (`SceneComponent.K2_SetRelativeLocation` (`self.GunBarrel`) (8.0 12.0 16.0) false true)""",
        """        (`SceneComponent.SetVisibility` (`self.GunBody`) false false)
            (`SceneComponent.SetVisibility` (`self.GunBarrel`) false false)
            (`SceneComponent.SetVisibility` (`self.GunMesh`) true false)
            (`SceneComponent.K2_AttachToComponent` (`self.GunMesh`) (`self.Mesh`) "pelvis" "KeepRelative" "KeepRelative" "KeepRelative" false)
            (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (10.0 12.0 2.0) false true)
            (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` 0.0 80.0 90.0) false true)
            """ + play("/Game/Combat/Audio/SW_M1911_Holster.SW_M1911_Holster", "0.6"),
        "char holster",
    )
    dsl = must_replace(
        dsl,
        """      (if (and (`self.Reloading`) (>= _returnvalue (`self.ReloadUntil`)))
            (set `self.Reloading` false)""",
        """      (if (and (`self.Reloading`) (not (`self.ReloadSoundPlayed`)) (>= _returnvalue (`self.ReloadSoundAt`)))
            (set `self.ReloadSoundPlayed` true)
            (if (== (`self.WeaponSlot`) 1)
              """ + play("/Game/Combat/Audio/SW_M1911_ReloadIn.SW_M1911_ReloadIn", "0.75") + """
              (elif (== (`self.WeaponSlot`) 2)
                """ + play("/Game/Combat/Audio/SW_Revolver_Reload.SW_Revolver_Reload", "0.75") + """
                (elif (== (`self.WeaponSlot`) 3)
                  """ + play("/Game/Combat/Audio/SW_Shotgun_Reload.SW_Shotgun_Reload", "0.75") + """
                  (else
                    """ + play("/Game/Combat/Audio/SW_Rifle_ReloadIn.SW_Rifle_ReloadIn", "0.75") + """)))))
          (if (and (`self.Reloading`) (>= _returnvalue (`self.ReloadUntil`)))
            (set `self.Reloading` false)
            (if (== (`self.WeaponSlot`) 1)
              """ + play("/Game/Combat/Audio/SW_M1911_ReloadSlide.SW_M1911_ReloadSlide", "0.7") + """
              (elif (== (`self.WeaponSlot`) 2)
                """ + play("/Game/Combat/Audio/SW_Revolver_ReloadClose.SW_Revolver_ReloadClose", "0.7") + """
                (elif (== (`self.WeaponSlot`) 3)
                  """ + play("/Game/Combat/Audio/SW_Shotgun_ReloadPump.SW_Shotgun_ReloadPump", "0.7") + """
                  (else
                    """ + play("/Game/Combat/Audio/SW_Rifle_Reload.SW_Rifle_Reload", "0.7") + "))))",
        "char reload tick",
    )
    write(char, dsl)

# --- Hostile ---
hostile = "/Game/Combat/BP_HostileNPC"
add_vars(hostile, {
    "float": "RagdollAt",
    "bool": "bRagdoll",
})
dsl = read(hostile)
dsl = must_replace(
    dsl,
    """    (`StaticMeshComponent.SetStaticMesh` _returnvalue "/Engine/BasicShapes/Cube.Cube")
    (`SceneComponent.SetRelativeScale3D` _returnvalue (0.18 0.04 0.08))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
    (`SceneComponent.K2_AttachToComponent` _returnvalue (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)))""",
    """    (`StaticMeshComponent.SetStaticMesh` _returnvalue "/Game/Combat/Weapons/Meshes/SM_M1911.SM_M1911")
    (`SceneComponent.SetRelativeScale3D` _returnvalue (1.0 1.0 1.0))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue 0 "/Game/Combat/Weapons/Materials/M_M1911.M_M1911")
    (`SceneComponent.K2_AttachToComponent` _returnvalue (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
    (`SceneComponent.K2_SetRelativeLocation` _returnvalue (2.0 2.0 -1.0) false true)))""",
    "hostile gun mesh",
)
dsl = must_replace(
    dsl,
    """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision"))))""",
    """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
      (set `self.Reloading` false)
      (set `self.bRagdoll` false)
      (set `self.RagdollAt` (+ _returnvalue 0.92))
      (`self.SetActorTickInterval` 0.05))))""",
    "hostile death",
)
dsl = must_replace(
    dsl,
    """          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload.MM_Pistol_Reload" "DefaultSlot" 0.1 0.15 1.0 1 0.0 0.0))""",
    """          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload.MM_Pistol_Reload" "DefaultSlot" 0.1 0.15 1.0 1 0.0 0.0)
          """ + play("/Game/Combat/Audio/SW_M1911_Reload.SW_M1911_Reload", "0.7") + ")",
    "hostile reload sound",
)
dsl = must_replace(
    dsl,
    """          (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_4))
          (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_4)))""",
    """          (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_4))
          (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_4))
          """ + play("/Game/Combat/Audio/SW_M1911_ReloadSlide.SW_M1911_ReloadSlide", "0.65") + ")",
    "hostile reload complete",
)
dsl = must_replace(
    dsl,
    '(`GameplayStatics.PlaySound2D` "/Game/Vehicles/Audio/Skid.Skid" 0.55 1.0 0.0 null self false)',
    play("/Game/Combat/Audio/SW_M1911_Fire_Near.SW_M1911_Fire_Near", "0.95", "(`KismetMathLibrary.RandomFloatInRange` 0.96 1.05)"),
    "hostile fire sound",
)
dsl = must_replace(
    dsl,
    '(`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (+ (`self.K2_GetActorLocation`) (* (`self.GetActorForwardVector`) 70.0)) (0.0 0.0 50.0))) "AlwaysSpawn" "MultiplyWithRoot" self null)',
    '(`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle")) "AlwaysSpawn" "MultiplyWithRoot" self null)',
    "hostile muzzle",
)
dsl = must_replace(
    dsl,
    """        (`AIController.MoveToLocation` _asaicontroller (`self.HomePoint`) 60.0 true true true false null true)))))""",
    """        (`AIController.MoveToLocation` _asaicontroller (`self.HomePoint`) 60.0 true true true false null true))))
    (elif (`self.bDead`)
      (`Controller.StopMovement` (`self.GetController`))
      (if (and (not (`self.bRagdoll`)) (>= _returnvalue (`self.RagdollAt`)))
        (set `self.bRagdoll` true)
        (`SkeletalMeshComponent.Stop` (`self.Mesh`))
        (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
        (`PrimitiveComponent.SetCollisionEnabled` (`self.Mesh`) "QueryAndPhysics")
        (`SkeletalMeshComponent.SetAllBodiesSimulatePhysics` (`self.Mesh`) true)
        (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
        (`PrimitiveComponent.SetEnableGravity` (`self.Mesh`) true)
        (`PrimitiveComponent.SetLinearDamping` (`self.Mesh`) 0.7)
        (`PrimitiveComponent.SetAngularDamping` (`self.Mesh`) 1.6)
        (`PrimitiveComponent.WakeAllRigidBodies` (`self.Mesh`)))))""",
    "hostile ragdoll tick",
)
write(hostile, dsl)

# --- Pedestrian ---
ped = "/Game/Pedestrians/BP_Pedestrian"
add_vars(ped, {
    "float": "RagdollAt",
    "bool": "bRagdoll",
})
dsl = read(ped)
dsl = must_replace(
    dsl,
    """  (if (`self.bDead`)
    (`Controller.StopMovement` _asaicontroller)""",
    """  (if (`self.bDead`)
    (`Controller.StopMovement` _asaicontroller)
    (if (and (not (`self.bRagdoll`)) (>= _returnvalue (`self.RagdollAt`)))
      (set `self.bRagdoll` true)
      (`SkeletalMeshComponent.Stop` (`self.Mesh`))
      (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.Mesh`) "QueryAndPhysics")
      (`SkeletalMeshComponent.SetAllBodiesSimulatePhysics` (`self.Mesh`) true)
      (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
      (`PrimitiveComponent.SetEnableGravity` (`self.Mesh`) true)
      (`PrimitiveComponent.SetLinearDamping` (`self.Mesh`) 0.7)
      (`PrimitiveComponent.SetAngularDamping` (`self.Mesh`) 1.6)
      (`PrimitiveComponent.WakeAllRigidBodies` (`self.Mesh`))))""",
    "ped ragdoll tick",
)
dsl = must_replace(
    dsl,
    """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision"))))""",
    """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
      (set `self.Talking` false)
      (set `self.bRagdoll` false)
      (set `self.RagdollAt` (+ _returnvalue 0.95))
      (`self.SetActorTickInterval` 0.05))))""",
    "ped death",
)
write(ped, dsl)

# --- Director cleanup ---
director = "/Game/Combat/BP_CombatDirector"
add_vars(director, {
    "int": "MaxBodies DeadCount",
    "float": "MinBodyRange",
})
dsl = read(director)
dsl = must_replace(
    dsl,
    """  (if (<= (`self.CleanupRange`) 0.0)
    (set `self.CleanupRange` 4800.0)))""",
    """  (if (<= (`self.CleanupRange`) 0.0)
    (set `self.CleanupRange` 4800.0))
  (if (<= (`self.MaxBodies`) 0)
    (set `self.MaxBodies` 10))
  (if (<= (`self.MinBodyRange`) 0.0)
    (set `self.MinBodyRange` 1600.0)))""",
    "director defaults",
)
dsl = must_replace(
    dsl,
    """  (if (and (> (`self.DangerUntil`) 0.0) (>= (`GameplayStatics.GetTimeSeconds`) (`self.DangerUntil`)))
    (set `self.DangerKind` 0)))""",
    """  (set `self.DeadCount` 0)
  (bind _outactors_3 (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
  (for _array_element_3 _outactors_3
    (bind _asbp_hostile_npc_2 (cast `/Game/Combat/BP_HostileNPC` _array_element_3))
    (if (`/Game/Combat/BP_HostileNPC.bDead` _asbp_hostile_npc_2)
      (set `self.DeadCount` (+ (`self.DeadCount`) 1))
      (if (and (> (`self.DeadCount`) (`self.MaxBodies`)) (`KismetSystemLibrary.IsValid` _returnvalue) (> (`self.GetDistanceTo` _asbp_hostile_npc_2 _returnvalue) (`self.MinBodyRange`)) (not (`self.WasRecentlyRendered` _asbp_hostile_npc_2 1.2)))
        (`self.K2_DestroyActor` _asbp_hostile_npc_2))))
  (bind _outactors_4 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
  (for _array_element_4 _outactors_4
    (bind _asbp_pedestrian_2 (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_4))
    (if (`/Game/Pedestrians/BP_Pedestrian.bDead` _asbp_pedestrian_2)
      (set `self.DeadCount` (+ (`self.DeadCount`) 1))
      (if (and (> (`self.DeadCount`) (`self.MaxBodies`)) (`KismetSystemLibrary.IsValid` _returnvalue) (> (`self.GetDistanceTo` _asbp_pedestrian_2 _returnvalue) (`self.MinBodyRange`)) (not (`self.WasRecentlyRendered` _asbp_pedestrian_2 1.2)))
        (`self.K2_DestroyActor` _asbp_pedestrian_2))))
  (if (and (> (`self.DangerUntil`) 0.0) (>= (`GameplayStatics.GetTimeSeconds`) (`self.DangerUntil`)))
    (set `self.DangerKind` 0)))""",
    "director body cap",
)
write(director, dsl)

# --- WalkRoute: keep dead bodies ---
route = "/Game/Pedestrians/BP_WalkRoute"
dsl = read(route)
dsl = must_replace(
    dsl,
    """      (if (and (> (`self.GetDistanceTo` (`self.Resident`) _returnvalue) (`self.CullRange`)) (not (`self.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` _returnvalue_4 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` (`self.Resident`)))) 0.15))
        (`self.K2_DestroyActor` (`self.Resident`))
        (set `self.Resident` null))""",
    """      (if (and (> (`self.GetDistanceTo` (`self.Resident`) _returnvalue) (`self.CullRange`)) (not (`self.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` _returnvalue_4 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` (`self.Resident`)))) 0.15))
        (if (`/Game/Pedestrians/BP_Pedestrian.bDead` (`self.Resident`))
          (set `self.Resident` null)
          (else
            (`self.K2_DestroyActor` (`self.Resident`))
            (set `self.Resident` null))))""",
    "walkroute keep bodies",
)
write(route, dsl)

log("polish patch complete")
