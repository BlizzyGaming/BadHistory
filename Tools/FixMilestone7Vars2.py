"""Add any Milestone 7 variables that failed to create on the first pass."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7V2 " + str(msg))


def names_of(path):
    bp = a.load_asset(path)
    return [str(x) for x in b.list_member_variable_names(bp)]


def add_var(path, name, kind):
    existing = names_of(path)
    short = [n.split(".")[-1] for n in existing]
    if name in existing or name in short:
        log("have " + name)
        return
    bp = a.load_asset(path)
    if kind in ("float", "int", "bool", "string"):
        typed = b.get_basic_type_by_name(kind)
    elif kind == "vector":
        typed = b.get_struct_type(u.Vector.static_struct())
    elif kind == "actor":
        typed = b.get_object_reference_type(u.Actor.static_class())
    else:
        typed = b.get_basic_type_by_name("float")
    try:
        b.add_member_variable(bp, name, typed)
        b.set_blueprint_variable_instance_editable(bp, name, True)
        log("added " + path.split("/")[-1] + " " + name)
    except Exception as exc:
        log("FAIL " + name + " " + repr(exc))
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)


needed = {
    "/Game/Combat/BP_Weapon": [("SlotIndex", "int"), ("Category", "int")],
    "/Game/Combat/BP_HostileNPC": [("NpcRole", "int"), ("WeaponSlot", "int"), ("Personality", "int"), ("Difficulty", "int")],
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter": [
        ("MaxHealth", "float"), ("Health", "float"), ("NextAttack", "float"), ("ComboUntil", "float"),
        ("ReloadUntil", "float"), ("EquipUntil", "float"), ("HitUntil", "float"), ("DeadUntil", "float"),
        ("DamageFlash", "float"), ("AimAlpha", "float"), ("RecoilPitch", "float"),
        ("Loaded1", "int"), ("Reserve1", "int"), ("Loaded2", "int"), ("Reserve2", "int"),
        ("Loaded3", "int"), ("Reserve3", "int"), ("Loaded4", "int"), ("Reserve4", "int"),
        ("LastDamageTime", "float"),
    ],
    "/Game/Pedestrians/BP_Pedestrian": [("LastDamageTime", "float")],
    "/Game/Combat/BP_HostileNPC": [
        ("NpcRole", "int"), ("WeaponSlot", "int"), ("Personality", "int"), ("Difficulty", "int"),
        ("LastDamageTime", "float"),
    ],
}

for path, items in needed.items():
    for name, kind in items:
        add_var(path, name, kind)
    custom = [n for n in names_of(path) if not n.startswith("/Script/") and not n.startswith("/Game/")]
    log(path.split("/")[-1] + " custom=" + ",".join(custom))

log("done")
