"""Dump CombatFX defaults and available spawn helpers."""
import unreal as u

cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
cdo = u.get_default_object(cls)
u.log("M7FD class=" + str(cls))
for name in ["life_left", "life", "left", "flash_mesh"]:
    try:
        u.log("M7FD " + name + "=" + str(cdo.get_editor_property(name)))
    except Exception as exc:
        u.log("M7FD " + name + " err " + repr(exc))
helpers = []
for obj_name in ["EditorActorSubsystem", "EditorLevelLibrary", "GameplayStatics"]:
    obj = getattr(u, obj_name, None)
    if obj:
        helpers.append(obj_name + ":" + ",".join([n for n in dir(obj) if "spawn" in n.lower()]))
u.log("M7FD helpers=" + " | ".join(helpers))
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.log("M7FD pie=" + str(bool(world)))
if world:
    try:
        eas = u.get_editor_subsystem(u.EditorActorSubsystem)
        u.log("M7FD eas=" + str(eas))
        char = u.GameplayStatics.get_player_character(world, 0)
        loc = char.get_actor_location() + u.Vector(0.0, 0.0, 80.0)
        spawned = eas.spawn_actor_from_class(cls, loc)
        u.log("M7FD eas_spawn=" + str(spawned))
    except Exception as exc:
        u.log("M7FD eas_err " + repr(exc))
    fx = u.GameplayStatics.get_all_actors_of_class(world, cls)
    u.log("M7FD fx=" + str(len(fx)))
u.log("M7FD done")
