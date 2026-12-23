"""Sample live PIE pedestrians and traffic drivers. Does not stop play."""
import unreal as u

def log(msg):
    u.log("PIESAMP " + str(msg))

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
log("in_play=" + str(level.is_in_play_in_editor()) + " world=" + str(world))
if not world:
    raise RuntimeError("no PIE world")

ped_cls = u.EditorAssetLibrary.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian")
car_cls = u.EditorAssetLibrary.load_blueprint_class("/Game/Traffic/BP_TrafficCar")
silver_cls = u.EditorAssetLibrary.load_blueprint_class("/Game/Vehicles/BP_Silverline")
peds = u.GameplayStatics.get_all_actors_of_class(world, ped_cls)
cars = u.GameplayStatics.get_all_actors_of_class(world, car_cls)
silvers = u.GameplayStatics.get_all_actors_of_class(world, silver_cls)
player = u.GameplayStatics.get_player_pawn(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)) + " silver=" + str(len(silvers)) + " pawn=" + str(player.get_class().get_name() if player else None))

moving = 0
idle = 0
should_true = 0
should_false = 0
for i, ped in enumerate(list(peds)[:12]):
    mesh = ped.get_editor_property("mesh")
    vel = ped.get_velocity()
    speed = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    anim = mesh.get_anim_instance()
    gs = None
    sm = None
    if anim:
        try:
            gs = anim.get_editor_property("ground_speed")
        except Exception as exc:
            gs = "FAIL " + repr(exc)
        try:
            sm = anim.get_editor_property("should_move")
        except Exception as exc:
            sm = "FAIL " + repr(exc)
    if speed > 8.0:
        moving += 1
    else:
        idle += 1
    if sm is True:
        should_true += 1
    elif sm is False:
        should_false += 1
    log(
        "PED "
        + str(i)
        + " speed="
        + str(round(speed, 1))
        + " gs="
        + str(gs)
        + " should="
        + str(sm)
        + " anim="
        + str(mesh.get_editor_property("anim_class"))
        + " mode="
        + str(mesh.get_editor_property("animation_mode"))
        + " mesh="
        + str(mesh.get_editor_property("skeletal_mesh_asset"))
        + " talking="
        + str(ped.get_editor_property("talking"))
        + " react="
        + str(ped.get_editor_property("reaction_code"))
    )
log("PEDSUMMARY moving=" + str(moving) + " idle=" + str(idle) + " shouldT=" + str(should_true) + " shouldF=" + str(should_false))

for i, car in enumerate(list(cars)[:8]):
    comps = car.get_components_by_class(u.SkeletalMeshComponent)
    drivers = [c for c in comps if c.get_name() != "Mesh" and "SportsCar" not in str(c.get_editor_property("skeletal_mesh_asset"))]
    log("CAR " + str(i) + " comps=" + str(len(comps)) + " loc=" + str(car.get_actor_location()) + " speed=" + str(car.get_velocity()))
    for driver in drivers:
        rel = driver.get_editor_property("relative_location")
        rot = driver.get_editor_property("relative_rotation")
        scale = driver.get_editor_property("relative_scale3d")
        try:
            coll = driver.get_collision_enabled()
        except Exception as exc:
            coll = "FAIL " + repr(exc)
        anim_asset = None
        try:
            anim_asset = driver.get_editor_property("animation_data")
        except Exception:
            pass
        head = None
        try:
            head = driver.get_socket_location("head")
        except Exception as exc:
            head = "FAIL " + repr(exc)
        car_loc = car.get_actor_location()
        log(
            "DRIVER car="
            + str(i)
            + " rel="
            + str(rel)
            + " rot="
            + str(rot)
            + " scale="
            + str(scale)
            + " coll="
            + str(coll)
            + " mode="
            + str(driver.get_editor_property("animation_mode"))
            + " mesh="
            + str(driver.get_editor_property("skeletal_mesh_asset"))
            + " head="
            + str(head)
            + " carz="
            + str(round(car_loc.z, 1))
            + " playing="
            + str(driver.is_playing())
        )

# Player mesh anim still assigned
if player and player.get_class().get_name().startswith("BP_ThirdPersonCharacter"):
    pmesh = player.get_editor_property("mesh")
    log("PLAYER anim=" + str(pmesh.get_editor_property("anim_class")) + " mode=" + str(pmesh.get_editor_property("animation_mode")))

# Screenshot
try:
    path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixPie.png"
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
    log("SHOT requested " + path)
except Exception as exc:
    log("SHOT FAIL " + repr(exc))

log("done")
