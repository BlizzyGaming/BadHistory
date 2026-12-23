"""Close driver-window screenshot and a forced flee animation sample."""
import unreal as u

def log(msg):
    u.log("PIES6 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)))

# Hide the player so the cabin is easier to see
try:
    player.set_actor_hidden_in_game(True)
except Exception as exc:
    log("hide player FAIL " + repr(exc))

car = None
for candidate in cars:
    speed = (candidate.get_velocity().x ** 2 + candidate.get_velocity().y ** 2) ** 0.5
    if speed < 80.0:
        car = candidate
        break
if car is None and cars:
    car = cars[0]

if car:
    comps = car.get_components_by_class(u.SkeletalMeshComponent)
    driver = None
    for comp in comps:
        asset = comp.get_skeletal_mesh_asset()
        name = asset.get_name() if asset else ""
        if "Manny" in name or "Quinn" in name:
            driver = comp
            break
    loc = car.get_actor_location()
    right = car.get_actor_right_vector()
    fwd = car.get_actor_forward_vector()
    if driver:
        head = driver.get_socket_location("head")
        log("DRIVERVIS hidden=" + str(driver.get_editor_property("hidden_in_game")) + " visible=" + str(driver.is_visible()) + " head=" + str(head) + " mesh=" + str(driver.get_skeletal_mesh_asset().get_name()))
        stand = u.Vector(head.x - right.x * 140.0, head.y - right.y * 140.0, head.z + 10.0)
        player.set_actor_location(stand, False, True)
        look = u.MathLibrary.find_look_at_rotation(player.get_actor_location(), head)
        player.set_actor_rotation(u.Rotator(0.0, look.yaw, 0.0), False)
        if pc:
            pc.set_control_rotation(look)
        log("WINDOW stand=" + str(stand) + " look=" + str(look))
    try:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixWindow.png")
        log("SHOT window requested")
    except Exception as exc:
        log("SHOT window FAIL " + repr(exc))

# Force one pedestrian into a flee reaction and raise speed
if peds:
    ped = peds[0]
    ped.set_editor_property("reaction_code", 3)
    ped.set_editor_property("react_until", u.GameplayStatics.get_time_seconds(world) + 4.0)
    move = ped.get_editor_property("character_movement")
    move.set_editor_property("max_walk_speed", 510.0)
    dest = ped.get_actor_location() + u.Vector(800.0, 0.0, 0.0)
    controller = ped.get_controller()
    if controller:
        controller.move_to_location(dest, 30.0, False, True, True, False, None, True)
    log("FLEE forced on " + str(ped.get_name()))

log("done")
