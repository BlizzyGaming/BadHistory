"""List PIE actor classes and CityMode spawn state."""
import unreal as u

def log(msg):
    u.log("PIELIST " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
log("world=" + str(world))
actors = u.GameplayStatics.get_all_actors_of_class(world, u.Actor)
log("actors=" + str(len(actors)))
counts = {}
for actor in actors:
    name = actor.get_class().get_name()
    counts[name] = counts.get(name, 0) + 1
for name in sorted(counts):
    if any(key in name for key in ["Pedestrian", "Traffic", "Silver", "City", "Population", "Walk", "ThirdPerson", "Vehicle", "Mode"]):
        log("CLASS " + name + "=" + str(counts[name]))
log("unique=" + str(len(counts)))

# Try alternate world getters
try:
    worlds = u.EditorLevelLibrary.get_pie_worlds(False)
    log("pie_worlds=" + str(worlds))
except Exception as exc:
    log("pie_worlds FAIL " + repr(exc))

gm = u.GameplayStatics.get_game_mode(world)
log("gamemode=" + str(gm))
pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn) + " loc=" + str(pawn.get_actor_location() if pawn else None))
