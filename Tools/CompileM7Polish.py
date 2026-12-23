import unreal as u
b = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary
for path in [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_Weapon_M1911",
    "/Game/Combat/BP_Weapon_Revolver",
    "/Game/Combat/BP_Weapon_Shotgun",
    "/Game/Combat/BP_Weapon_Rifle",
]:
    bp = a.load_asset(path)
    ok = b.compile_blueprint(bp) if bp else False
    u.log("COMPILE " + path + " " + str(ok))
