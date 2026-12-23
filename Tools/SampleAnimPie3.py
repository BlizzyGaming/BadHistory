"""Second PIE sample for walk-cycle bone motion, flee speed, and nearby screenshots."""
import unreal as u

def log(msg):
    u.log("PIES3 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)))

mover = None
flee = None
talker = None
for ped in peds:
    vel = ped.get_velocity()
    speed = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    react = ped.get_editor_property("reaction_code")
    talking = ped.get_editor_property("talking")
    anim = ped.get_editor_property("mesh").get_anim_instance()
    sm = anim.get_editor_property("should_move") if anim else None
    gs = anim.get_editor_property("ground_speed") if anim else None
    if mover is None and speed > 40.0:
        mover = ped
    if flee is None and (react >= 2 or speed > 220.0):
        flee = ped
        log("FLEE react=" + str(react) + " speed=" + str(round(speed, 1)) + " gs=" + str(gs) + " should=" + str(sm))
    if talking:
        talker = ped
        log("TALK speed=" + str(round(speed, 1)) + " should=" + str(sm) + " gs=" + str(gs))

if mover:
    mesh = mover.get_editor_property("mesh")
    foot = mesh.get_socket_location("foot_l")
    calf = mesh.get_socket_location("calf_l")
    thigh = mesh.get_socket_location("thigh_l")
    log("MOVER foot=" + str(foot) + " calf=" + str(calf) + " thigh=" + str(thigh) + " speed=" + str(round((mover.get_velocity().x ** 2 + mover.get_velocity().y ** 2) ** 0.5, 1)))
    # Place player near the walker
    loc = mover.get_actor_location()
    player.set_actor_location(u.Vector(loc.x + 180.0, loc.y - 220.0, loc.z + 20.0), False, True)
    look = u.MathLibrary.find_look_at_rotation(player.get_actor_location(), loc)
    player.set_actor_rotation(u.Rotator(0.0, look.yaw, 0.0), False)
    try:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixWalk.png")
        log("SHOT walk requested")
    except Exception as exc:
        log("SHOT walk FAIL " + repr(exc))
else:
    log("MOVER none")

if cars:
    car = cars[0]
    loc = car.get_actor_location()
    # Side view of driver door
    player.set_actor_location(u.Vector(loc.x + 40.0, loc.y - 260.0, loc.z + 80.0), False, True)
    look = u.MathLibrary.find_look_at_rotation(player.get_actor_location(), u.Vector(loc.x, loc.y, loc.z + 70.0))
    player.set_actor_rotation(u.Rotator(0.0, look.yaw, 0.0), False)
    log("NEARCAR " + str(loc) + " speed=" + str(round((car.get_velocity().x ** 2 + car.get_velocity().y ** 2) ** 0.5, 1)))
    try:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixCar.png")
        log("SHOT car requested")
    except Exception as exc:
        log("SHOT car FAIL " + repr(exc))

# Reaction summary
reacts = {}
for ped in peds:
    code = int(ped.get_editor_property("reaction_code"))
    reacts[code] = reacts.get(code, 0) + 1
log("REACTS " + str(reacts))
log("player pawn=" + str(player.get_class().get_name()))
log("done")
