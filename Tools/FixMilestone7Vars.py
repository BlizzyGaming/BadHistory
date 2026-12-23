"""Repair Milestone 7 variable names that were split on spaces, then re-read graphs."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("M7V " + str(msg))


def names_of(path):
    bp = a.load_asset(path)
    for meth in ["list_member_variable_names", "get_blueprint_variable_names"]:
        if hasattr(b, meth):
            try:
                return [str(x) for x in getattr(b, meth)(bp)]
            except Exception as exc:
                log(meth + " fail " + repr(exc))
    return []


def add_var(path, name, kind):
    bp = a.load_asset(path)
    existing = names_of(path)
    if name in existing:
        log("have " + path + " " + name)
        return
    typed = b.get_basic_type_by_name(kind)
    b.add_member_variable(bp, name, typed)
    try:
        b.set_blueprint_variable_instance_editable(bp, name, True)
    except Exception:
        pass
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    log("added " + path + " " + name)


log("BLE " + ",".join([n for n in dir(b) if "var" in n.lower() or "member" in n.lower()]))
for path in [
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatTestArea",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Pedestrians/BP_Population",
]:
    log(path + " vars=" + ",".join(names_of(path)))
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
    log(path + " dsl=" + str(len(dsl or "")))

add_var("/Game/Combat/BP_CombatFX", "LifeLeft", "float")
log("done")
