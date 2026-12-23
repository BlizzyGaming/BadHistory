"""Find LocalPlayer accessors available in this editor Python build."""
import unreal as u

def log(msg):
    u.log("CAMLP " + str(msg)[:1200])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
gi = u.GameplayStatics.get_game_instance(world)
log("GI " + ",".join([n for n in dir(gi) if "local" in n.lower() or "player" in n.lower()]))
log("WORLD " + ",".join([n for n in dir(world) if "local" in n.lower() or "player" in n.lower()]))
log("PC " + ",".join([n for n in dir(pc) if "local" in n.lower() or "player" in n.lower()]))
log("U " + ",".join([n for n in dir(u) if "local_player" in n.lower() or "LocalPlayer" in n]))
for name in ["GameplayStatics", "GameInstance", "World"]:
    cls = getattr(u, name, None)
    if cls:
        log(name + " " + ",".join([n for n in dir(cls) if "local" in n.lower() or "player" in n.lower()][:40]))
log("done")
