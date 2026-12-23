"""Add CharacterHandlingStyle so later characters can use unique weapon handling."""
import unreal as u

bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bel = u.BlueprintEditorLibrary
added = False
for meth in ["add_member_variable"]:
    if hasattr(bel, meth):
        try:
            getattr(bel, meth)(bp, "CharacterHandlingStyle", "int")
            added = True
            u.log("M7HS bel add ok")
        except Exception as exc:
            u.log("M7HS bel add fail " + repr(exc)[:160])
if not added:
    try:
        u.log("M7HS bel dir=" + ",".join([n for n in dir(bel) if "variable" in n.lower() or "member" in n.lower()]))
    except Exception:
        pass
try:
    cdo = u.get_default_object(bp.generated_class())
    u.log("M7HS cdo=" + str(cdo.get_editor_property("character_handling_style")))
except Exception as exc:
    u.log("M7HS cdo fail " + repr(exc)[:120])
u.BlueprintEditorLibrary.compile_blueprint(bp)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.log("M7HS done")
