"""Find the PIE Enhanced Input subsystem and apply vehicle look mappings."""
import unreal as u

def log(msg):
    u.log("CAMIN " + str(msg)[:1200])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))
log("PC player props=" + ",".join([n for n in dir(pc) if "player" in n.lower() or "local" in n.lower() or "subsystem" in n.lower()]))

player = None
for name in ["player", "Player"]:
    try:
        player = pc.get_editor_property(name)
        log("player prop " + name + "=" + str(player))
        break
    except Exception as exc:
        log("player prop " + name + " FAIL " + repr(exc))

if player:
    log("player dir=" + ",".join([n for n in dir(player) if "sub" in n.lower() or "input" in n.lower() or "local" in n.lower()]))
    try:
        subsystem = player.get_subsystem(u.EnhancedInputLocalPlayerSubsystem)
        log("player.get_subsystem=" + str(subsystem))
    except Exception as exc:
        log("player.get_subsystem FAIL " + repr(exc))
        subsystem = None
else:
    subsystem = None

for name in dir(u):
    if "subsystem" in name.lower() and ("local" in name.lower() or "enhanced" in name.lower() or "input" in name.lower()):
        log("U " + name)

if subsystem is None:
    try:
        subsystem = u.get_engine_subsystem(u.EnhancedInputLocalPlayerSubsystem)
        log("engine subsystem=" + str(subsystem))
    except Exception as exc:
        log("engine subsystem FAIL " + repr(exc))

if subsystem:
    default_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
    mouse_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
    try:
        subsystem.add_mapping_context(default_imc, 10)
        subsystem.add_mapping_context(mouse_imc, 10)
    except Exception as exc:
        log("map FAIL " + repr(exc))
        try:
            subsystem.add_mapping_context(default_imc, 10, u.ModifyContextOptions())
            subsystem.add_mapping_context(mouse_imc, 10, u.ModifyContextOptions())
        except Exception as exc2:
            log("map2 FAIL " + repr(exc2))
    log("has default=" + str(subsystem.has_mapping_context(default_imc)) + " mouse=" + str(subsystem.has_mapping_context(mouse_imc)))
log("done")
