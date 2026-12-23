"""Find a runtime spawn API and dump live fire/shot state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.log("M7P world=" + str(world))
names = [n for n in dir(u.GameplayStatics) if "spawn" in n.lower() or "begin_deferred" in n.lower()]
u.log("M7P statics=" + ",".join(names))
if world:
    wnames = [n for n in dir(world) if "spawn" in n.lower()]
    u.log("M7P worldspawn=" + ",".join(wnames))
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7P loaded=" + str(char.loaded_ammo) + " slot=" + str(char.weapon_slot))
    c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
    d = u.get_default_object(c)
    dsl = d.call_method("Read", ("/Game/Combat/BP_CombatShot", "", False)).get_editor_property("dsl") or ""
    u.log("M7P shotdsl life014=" + str("0.14" in dsl) + " query2=" + str("TraceTypeQuery2" in dsl) + " query1=" + str("TraceTypeQuery1" in dsl) + " len=" + str(len(dsl)))
    cdsl = d.call_method("Read", ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "", False)).get_editor_property("dsl") or ""
    u.log("M7P chardsl shot=" + str("BP_CombatShot" in cdsl) + " cone=" + str("0.94" in cdsl))
