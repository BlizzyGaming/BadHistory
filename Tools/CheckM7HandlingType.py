import unreal as u

bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bel = u.BlueprintEditorLibrary
try:
    u.log("M7HT type=" + str(bel.get_member_variable_type(bp, "CharacterHandlingStyle")))
except Exception as exc:
    u.log("M7HT type fail " + repr(exc)[:160])
try:
    u.log("M7HT text=" + str(bel.pin_type_to_text(bel.get_member_variable_type(bp, "CharacterHandlingStyle"))))
except Exception as exc:
    u.log("M7HT text fail " + repr(exc)[:160])
names = [str(n) for n in bel.list_member_variable_names(bp)]
u.log("M7HT has=" + str("CharacterHandlingStyle" in names))
