"""Add walk/run movement variables using the pin-type path that worked before."""
import unreal as u

def log(msg):
    u.log("M7MV " + str(msg))

bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bel = u.BlueprintEditorLibrary
cdo = u.get_default_object(bp.generated_class())

def has_prop(name):
    for candidate in (name, name.lower(), name[0].lower() + name[1:]):
        try:
            cdo.get_editor_property(candidate)
            return candidate
        except Exception:
            pass
    # snake_case guesses
    snake = ""
    for i, ch in enumerate(name):
        if ch.isupper() and i:
            snake += "_"
        snake += ch.lower()
    try:
        cdo.get_editor_property(snake)
        return snake
    except Exception:
        return None

log("pin dir=" + ",".join([n for n in dir(u.EdGraphPinType()) if not n.startswith("_")]))
log("bel=" + ",".join([n for n in dir(bel) if "var" in n.lower() or "type" in n.lower() or "pin" in n.lower()]))

specs = [
    ("WalkSpeed", "real", 300.0),
    ("RunSpeed", "real", 600.0),
    ("AimWalkSpeed", "real", 180.0),
    ("bRunning", "bool", False),
    ("HoldAnimState", "int", 0),
]

for name, category, default in specs:
    existing = has_prop(name)
    if existing:
        log("exists " + name + " as " + existing)
        continue
    added = False
    if hasattr(bp, "add_member_variable"):
        try:
            bp.add_member_variable(name, "float" if category == "real" else category, False, False, str(default))
            log("bp add " + name)
            added = True
        except Exception as exc:
            log("bp add " + name + " fail " + repr(exc)[:140])
    if not added:
        try:
            pin = u.EdGraphPinType()
            for prop, val in [
                ("PinCategory", category),
                ("pin_category", category),
                ("PinSubCategory", "double" if category == "real" else ""),
            ]:
                try:
                    pin.set_editor_property(prop, val)
                    log("pin set " + prop + "=" + val)
                except Exception as exc:
                    log("pin set " + prop + " fail " + repr(exc)[:80])
            try:
                pin.pin_category = category
                log("pin attr category")
            except Exception as exc:
                log("pin attr fail " + repr(exc)[:80])
            bel.add_member_variable(bp, name, pin)
            log("bel pin add " + name)
            added = True
        except Exception as exc:
            log("bel pin add " + name + " fail " + repr(exc)[:160])
    if not added:
        raise RuntimeError("failed " + name)

bel.compile_blueprint(bp)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
cdo = u.get_default_object(bp.generated_class())
for name, category, default in specs:
    existing = has_prop(name)
    log("after " + name + " prop=" + str(existing))
    if existing:
        try:
            cdo.set_editor_property(existing, default)
            log("  default=" + str(cdo.get_editor_property(existing)))
        except Exception as exc:
            log("  default fail " + repr(exc)[:100])
log("done")
