"""Place the PIE camera on a driver and a walker, then sample flee speed."""
import unreal as u

def log(msg):
    u.log("PIES5 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)))

# Prefer a slow car so the driver stays in frame
chosen = None
for car in cars:
    speed = (car.get_velocity().x ** 2 + car.get_velocity().y ** 2) ** 0.5
    if chosen is None or speed < chosen[0]:
        chosen = (speed, car)
if chosen:
    car = chosen[1]
    loc = car.get_actor_location()
    right = car.get_actor_right_vector()
    # Driver sits on local -Y; stand on that side
    stand = u.Vector(loc.x - right.x * 220.0, loc.y - right.y * 220.0, loc.z + 90.0)
    player.set_actor_location(stand, False, True)
    look = u.MathLibrary.find_look_at_rotation(player.get_actor_location(), u.Vector(loc.x, loc.y, loc.z + 70.0))
    player.set_actor_rotation(u.Rotator(0.0, look.yaw, 0.0), False)
    if pc:
        pc.set_control_rotation(look)
    log("CARVIEW speed=" + str(round(chosen[0], 1)) + " loc=" + str(loc) + " stand=" + str(stand))
    try:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixDriver.png")
        log("SHOT driver requested")
    except Exception as exc:
        log("SHOT driver FAIL " + repr(exc))

fleeing = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    react = int(ped.get_editor_property("reaction_code"))
    anim = ped.get_editor_property("mesh").get_anim_instance()
    gs = float(anim.get_editor_property("ground_speed")) if anim else -1
    sm = anim.get_editor_property("should_move") if anim else None
    if react > 0 or speed > 220.0:
        fleeing += 1
        log("REACT ped react=" + str(react) + " speed=" + str(round(speed, 1)) + " gs=" + str(round(gs, 1)) + " should=" + str(sm) + " max=" + str(ped.get_editor_property("character_movement").get_editor_property("max_walk_speed")))
log("fleeing_or_reacting=" + str(fleeing))
log("done")
