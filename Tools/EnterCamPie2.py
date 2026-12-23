"""Possess a Silverline in PIE and enable vehicle look mappings."""
import unreal as u

def log(msg):
    u.log("CAMENTER2 " + str(msg)[:1200])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("no PIE world")

pc = u.GameplayStatics.get_player_controller(world, 0)
player = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn before=" + str(player.get_class().get_name() if player else None))
log("PC keys=" + ",".join([n for n in dir(pc) if "key" in n.lower() or "inject" in n.lower() or "possess" in n.lower()]))

silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
car = silvers[0]
for candidate in silvers:
    try:
        log("CAR can_enter=" + str(candidate.get_editor_property("can_enter")) + " loc=" + str(candidate.get_actor_location()))
    except Exception as exc:
        log("CAR FAIL " + repr(exc))
    car = candidate if candidate.get_actor_location().y < -2000.0 else car

if player and player.get_class().get_name().startswith("BP_ThirdPersonCharacter"):
    door = car.get_actor_location() + car.get_actor_right_vector() * -145.0 + u.Vector(0.0, 0.0, 90.0)
    player.set_actor_location(door, False, True)
    log("moved player to door can_enter=" + str(car.get_editor_property("can_enter")))

# Possess the existing vehicle pawn so camera and driving can be tested.
character = player if player and player.get_class().get_name().startswith("BP_ThirdPersonCharacter") else None
if character:
    character.set_actor_hidden_in_game(True)
    character.set_actor_enable_collision(False)
    try:
        character.get_editor_property("character_movement").disable_movement()
    except Exception as exc:
        log("disable move FAIL " + repr(exc))
pc.possess(car)

subsystem = None
for getter in [
    lambda: u.SubsystemBlueprintLibrary.get_local_player_subsystem(pc, u.EnhancedInputLocalPlayerSubsystem),
    lambda: pc.get_local_player().get_subsystem(u.EnhancedInputLocalPlayerSubsystem),
]:
    try:
        subsystem = getter()
        if subsystem:
            break
    except Exception as exc:
        log("subsystem try FAIL " + repr(exc))
log("subsystem=" + str(subsystem))

default_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
mouse_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
if subsystem:
    for args in [
        (default_imc, 10),
        (mouse_imc, 10),
    ]:
        try:
            subsystem.add_mapping_context(*args)
        except Exception as exc:
            try:
                subsystem.add_mapping_context(args[0], args[1], u.ModifyContextOptions())
            except Exception as exc2:
                log("map FAIL " + repr(exc) + " / " + repr(exc2))
    log("has default=" + str(subsystem.has_mapping_context(default_imc)) + " mouse=" + str(subsystem.has_mapping_context(mouse_imc)))

pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn after=" + str(pawn.get_class().get_name() if pawn else None))
arm = car.get_editor_property("back_spring_arm")
log("arm=" + str(arm.get_editor_property("relative_rotation")))
try:
    car.get_editor_property("vehicle_movement_component").set_handbrake_input(False)
except Exception as exc:
    log("handbrake FAIL " + repr(exc))
log("done")
