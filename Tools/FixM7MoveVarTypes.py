"""Correct movement variable types after the empty pin-type add."""
import unreal as u

def log(msg):
    u.log("M7VT " + str(msg))

bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bel = u.BlueprintEditorLibrary
log("names=" + ",".join([str(n) for n in bel.list_member_variable_names(bp)]))

for type_name in ["float", "real", "double", "Float", "bool", "Bool", "int", "integer"]:
    try:
        t = bel.get_basic_type_by_name(type_name)
        log("basic " + type_name + "=" + str(t) + " text=" + str(bel.pin_type_to_text(t) if hasattr(bel, "pin_type_to_text") else ""))
    except Exception as exc:
        log("basic " + type_name + " fail " + repr(exc)[:120])

for name in ["WalkSpeed", "RunSpeed", "AimWalkSpeed", "bRunning", "HoldAnimState", "CharacterHandlingStyle", "WeaponDamage"]:
    try:
        t = bel.get_member_variable_type(bp, name)
        log("current " + name + "=" + str(bel.pin_type_to_text(t)))
    except Exception as exc:
        log("current " + name + " fail " + repr(exc)[:120])

fixes = [
    ("WalkSpeed", "real"),
    ("RunSpeed", "real"),
    ("AimWalkSpeed", "real"),
    ("bRunning", "bool"),
    ("HoldAnimState", "int"),
]
for name, type_name in fixes:
    changed = False
    for candidate in [type_name, "float" if type_name == "real" else type_name, "double" if type_name == "real" else type_name]:
        try:
            t = bel.get_basic_type_by_name(candidate)
            bel.change_member_variable_type(bp, name, t)
            log("changed " + name + " to " + candidate)
            changed = True
            break
        except Exception as exc:
            log("change " + name + " " + candidate + " fail " + repr(exc)[:140])
    if not changed:
        log("UNCHANGED " + name)

bel.compile_blueprint(bp)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
cdo = u.get_default_object(bp.generated_class())
for name, default in [("WalkSpeed", 300.0), ("RunSpeed", 600.0), ("AimWalkSpeed", 180.0), ("bRunning", False), ("HoldAnimState", 0)]:
    try:
        cdo.set_editor_property(name, default)
        log("default " + name + "=" + str(cdo.get_editor_property(name)))
    except Exception as exc:
        log("default " + name + " fail " + repr(exc)[:140])
    try:
        t = bel.get_member_variable_type(bp, name)
        log("final " + name + "=" + str(bel.pin_type_to_text(t)))
    except Exception as exc:
        log("final " + name + " fail " + repr(exc)[:100])
log("done")
