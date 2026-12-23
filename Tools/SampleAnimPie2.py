"""Sample PIE locomotion bones, driver seating, and take closer screenshots."""
import unreal as u
import time

def log(msg):
    u.log("PIES2 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)) + " silver=" + str(len(silvers)))

moving = 0
idle = 0
should_match = 0
mismatch = 0
anim_ok = 0
for i, ped in enumerate(peds):
    mesh = ped.get_editor_property("mesh")
    vel = ped.get_velocity()
    speed = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    anim = mesh.get_anim_instance()
    gs = anim.get_editor_property("ground_speed") if anim else None
    sm = anim.get_editor_property("should_move") if anim else None
    anim_name = anim.get_class().get_name() if anim else None
    if anim_name and "NPCLocomotion" in anim_name:
        anim_ok += 1
    if speed > 8.0:
        moving += 1
    else:
        idle += 1
    expect = speed > 8.0
    if sm is expect or (sm is True and speed > 8.0) or (sm is False and speed <= 8.0):
        should_match += 1
    else:
        mismatch += 1
    if i < 10:
        log(
            "PED "
            + str(i)
            + " speed="
            + str(round(speed, 1))
            + " gs="
            + str(None if gs is None else round(gs, 1))
            + " should="
            + str(sm)
            + " anim="
            + str(anim_name)
            + " mesh="
            + str(mesh.get_skeletal_mesh_asset().get_name() if mesh.get_skeletal_mesh_asset() else None)
            + " talking="
            + str(ped.get_editor_property("talking"))
            + " react="
            + str(ped.get_editor_property("reaction_code"))
        )
log("PEDSUMMARY moving=" + str(moving) + " idle=" + str(idle) + " match=" + str(should_match) + " mismatch=" + str(mismatch) + " animok=" + str(anim_ok))

# Bone motion on a moving pedestrian
mover = None
for ped in peds:
    vel = ped.get_velocity()
    speed = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    if speed > 40.0:
        mover = ped
        break
if mover:
    mesh = mover.get_editor_property("mesh")
    foot1 = mesh.get_socket_location("foot_l")
    calf1 = mesh.get_socket_location("calf_l")
    log("MOVER start speed=" + str(mover.get_velocity()) + " foot=" + str(foot1) + " calf=" + str(calf1))
else:
    log("MOVER none")

seated = 0
clip = 0
for i, car in enumerate(cars):
    comps = car.get_components_by_class(u.SkeletalMeshComponent)
    driver = None
    for comp in comps:
        asset = comp.get_skeletal_mesh_asset()
        name = asset.get_name() if asset else ""
        if "Manny" in name or "Quinn" in name:
            driver = comp
            break
    if not driver:
        log("CAR " + str(i) + " NO DRIVER comps=" + str(len(comps)))
        continue
    rel = driver.get_editor_property("relative_location")
    rot = driver.get_editor_property("relative_rotation")
    scale = driver.get_editor_property("relative_scale3d")
    try:
        coll = str(driver.get_collision_enabled())
    except Exception as exc:
        coll = repr(exc)
    head = driver.get_socket_location("head")
    pelvis = driver.get_socket_location("pelvis")
    car_loc = car.get_actor_location()
    head_above = head.z - car_loc.z
    pelvis_above = pelvis.z - car_loc.z
    playing = driver.is_playing()
    mode = str(driver.get_editor_property("animation_mode"))
    if head_above < 125.0 and pelvis_above < 80.0:
        seated += 1
    if head_above > 130.0:
        clip += 1
    if i < 8:
        log(
            "DRIVER "
            + str(i)
            + " rel="
            + str(rel)
            + " rot="
            + str(rot)
            + " scale="
            + str(scale)
            + " coll="
            + coll
            + " mode="
            + mode
            + " playing="
            + str(playing)
            + " headAbove="
            + str(round(head_above, 1))
            + " pelvisAbove="
            + str(round(pelvis_above, 1))
            + " carSpeed="
            + str(round((car.get_velocity().x ** 2 + car.get_velocity().y ** 2) ** 0.5, 1))
        )
log("DRIVER SUMMARY seated=" + str(seated) + " clip=" + str(clip) + " cars=" + str(len(cars)))

# Move player near a car and a pedestrian for screenshots
if cars:
    car = cars[0]
    loc = car.get_actor_location()
    player.set_actor_location(u.Vector(loc.x - 280.0, loc.y - 220.0, loc.z + 90.0), False, True)
    look = u.KismetMathLibrary.find_look_at_rotation(player.get_actor_location(), loc)
    player.set_actor_rotation(u.Rotator(0.0, look.yaw, 0.0), False)
    log("TELEPORT near car " + str(loc))

try:
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixCar.png")
    log("SHOT car requested")
except Exception as exc:
    log("SHOT car FAIL " + repr(exc))

log("done")
