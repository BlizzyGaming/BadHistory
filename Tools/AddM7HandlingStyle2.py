"""Add CharacterHandlingStyle using a Blueprint pin type if the simple add failed."""
import unreal as u

def log(msg):
    u.log("M7HS " + str(msg))

bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bel = u.BlueprintEditorLibrary
log("bel vars=" + ",".join([n for n in dir(bel) if "var" in n.lower() or "member" in n.lower() or "pin" in n.lower()]))

# Existing variable check via generated class.
try:
    cdo = u.get_default_object(bp.generated_class())
    log("existing=" + str(cdo.get_editor_property("character_handling_style")))
except Exception as exc:
    log("existing fail " + repr(exc)[:120])

added = False
# Try several type spellings.
for typ in ["int", "integer", "Int", "byte"]:
    try:
        bel.add_member_variable(bp, "CharacterHandlingStyle", typ)
        log("bel add " + typ + " ok")
        added = True
        break
    except Exception as exc:
        log("bel add " + typ + " fail " + repr(exc)[:140])

if not added:
    try:
        pin = unreal.EdGraphPinType()
        log("pin dir=" + ",".join([n for n in dir(pin) if not n.startswith("_")][:40]))
        for prop, val in [
            ("pin_category", "int"),
            ("PinCategory", "int"),
        ]:
            try:
                pin.set_editor_property(prop, val)
                log("pin set " + prop)
            except Exception as exc:
                log("pin set " + prop + " fail " + repr(exc)[:80])
        try:
            bel.add_member_variable(bp, "CharacterHandlingStyle", pin)
            log("bel pin add ok")
            added = True
        except Exception as exc:
            log("bel pin add fail " + repr(exc)[:160])
    except Exception as exc:
        log("pin type fail " + repr(exc)[:120])

if not added and hasattr(bp, "add_member_variable"):
    try:
        bp.add_member_variable("CharacterHandlingStyle", "int", False, False, "0")
        log("bp add ok")
        added = True
    except Exception as exc:
        log("bp add fail " + repr(exc)[:120])

u.BlueprintEditorLibrary.compile_blueprint(bp)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
try:
    cdo = u.get_default_object(bp.generated_class())
    log("cdo=" + str(cdo.get_editor_property("character_handling_style")))
except Exception as exc:
    log("cdo fail " + repr(exc)[:120])
log("done added=" + str(added))
