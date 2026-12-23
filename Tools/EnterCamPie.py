"""Enter a Silverline in PIE and add vehicle look mapping contexts."""
import unreal as u

def log(msg):
    u.log("CAMENTER " + str(msg)[:1000])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("no PIE world")

pc = u.GameplayStatics.get_player_controller(world, 0)
player = u.GameplayStatics.get_player_pawn(world, 0)
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
if not silvers:
    raise RuntimeError("no Silverline")

car = min(silvers, key=lambda actor: (actor.get_actor_location() - player.get_actor_location()).length())
door = car.get_actor_location() + car.get_actor_right_vector() * -145.0 + u.Vector(0.0, 0.0, 80.0)
player.set_actor_location(door, False, False)
log("near car=" + str(car.get_actor_location()) + " player=" + str(player.get_actor_location()) + " dist=" + str(round((car.get_actor_location() - player.get_actor_location()).length(), 1)))

# Use the existing possess path rather than rewriting vehicle entry.
car.set_editor_property("driver", player)
player.get_editor_property("character_movement").disable_movement()
player.set_actor_hidden_in_game(True)
player.set_actor_enable_collision(False)
pc.possess(car)
car.get_editor_property("vehicle_movement_component").set_handbrake_input(False)

try:
    subsystem = u.SubsystemBlueprintLibrary.get_local_player_subystem(pc, u.EnhancedInputLocalPlayerSubsystem)
except Exception:
    subsystem = None
if subsystem is None:
    try:
        subsystem = pc.get_local_player().get_subsystem(u.EnhancedInputLocalPlayerSubsystem)
    except Exception as exc:
        log("subsystem FAIL " + repr(exc))
        subsystem = None
log("subsystem=" + str(subsystem))
if subsystem:
    default_imc = u.EditorAssetLibrary.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
    mouse_imc = u.EditorAssetLibrary.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
    try:
        subsystem.add_mapping_context(default_imc, 10)
        subsystem.add_mapping_context(mouse_imc, 10)
        log("mapped vehicle contexts")
    except Exception as exc:
        try:
            subsystem.add_mapping_context(default_imc, 10, u.ModifyContextOptions())
            subsystem.add_mapping_context(mouse_imc, 10, u.ModifyContextOptions())
            log("mapped vehicle contexts with options")
        except Exception as exc2:
            log("map FAIL " + repr(exc) + " / " + repr(exc2))
    log("has default=" + str(subsystem.has_mapping_context(default_imc)) + " mouse=" + str(subsystem.has_mapping_context(mouse_imc)))
    log("inject sig probe " + str(subsystem.inject_input_vector_for_action))
    log("cont sig probe " + str(subsystem.start_continuous_input_injection_for_action))

pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))
arm = car.get_editor_property("back_spring_arm")
log("arm=" + str(arm.get_editor_property("relative_rotation")))
log("done")
