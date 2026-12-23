import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for p in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Pedestrians/BP_Population",
]:
    dsl = d.call_method("Read", (p, "", False)).get_editor_property("dsl")
    open(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\\" + p.split("/")[-1] + "_now.txt", "w", encoding="utf8").write(dsl)
    u.log("READ " + p + " " + str(len(dsl)))

ped = u.get_default_object(u.EditorAssetLibrary.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
for n in ["npc_role", "pause_min", "pause_max", "look_range"]:
    try:
        u.log("PED " + n + "=" + str(ped.get_editor_property(n)))
    except Exception as e:
        u.log("PED " + n + " FAIL " + repr(e))
route = u.get_default_object(u.EditorAssetLibrary.load_blueprint_class("/Game/Pedestrians/BP_WalkRoute"))
for n in ["min_spawn_distance", "view_spawn_distance"]:
    try:
        u.log("ROUTE " + n + "=" + str(route.get_editor_property(n)))
    except Exception as e:
        u.log("ROUTE " + n + " FAIL " + repr(e))
pop = u.get_default_object(u.EditorAssetLibrary.load_blueprint_class("/Game/Pedestrians/BP_Population"))
for n in ["talk_duration", "prompt_range", "talk_leave_range"]:
    try:
        u.log("POP " + n + "=" + str(pop.get_editor_property(n)))
    except Exception as e:
        u.log("POP " + n + " FAIL " + repr(e))
