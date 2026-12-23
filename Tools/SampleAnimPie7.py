"""Sample flee speeds and capture a nearby walking pedestrian."""
import unreal as u

def log(msg):
    u.log("PIES7 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
try:
    player.set_actor_hidden_in_game(False)
except Exception:
    pass
log("peds=" + str(len(peds)))

walker = None
fast = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    react = int(ped.get_editor_property("reaction_code"))
    anim = ped.get_editor_property("mesh").get_anim_instance()
    gs = float(anim.get_editor_property("ground_speed")) if anim else -1.0
    sm = anim.get_editor_property("should_move") if anim else None
    max_speed = ped.get_editor_property("character_movement").get_editor_property("max_walk_speed")
    if speed > 220.0 or react > 0:
        fast += 1
        log("FAST react=" + str(react) + " speed=" + str(round(speed, 1)) + " gs=" + str(round(gs, 1)) + " should=" + str(sm) + " max=" + str(round(max_speed, 1)))
    if walker is None and speed > 80.0:
        walker = ped
log("fast_or_react=" + str(fast))

if walker:
    loc = walker.get_actor_location()
    stand = u.Vector(loc.x + 160.0, loc.y - 180.0, loc.z + 40.0)
    player.set_actor_location(stand, False, True)
    look = u.MathLibrary.find_look_at_rotation(player.get_actor_location(), loc)
    player.set_actor_rotation(u.Rotator(0.0, look.yaw, 0.0), False)
    if pc:
        pc.set_control_rotation(look)
    mesh = walker.get_editor_property("mesh")
    foot = mesh.get_socket_transform("foot_l", u.RelativeTransformSpace.RTS_ACTOR).translation
    log("WALK speed=" + str(round((walker.get_velocity().x ** 2 + walker.get_velocity().y ** 2) ** 0.5, 1)) + " foot=(" + str(round(foot.x, 1)) + "," + str(round(foot.y, 1)) + "," + str(round(foot.z, 1)) + ")")
    try:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AnimFixWalk.png")
        log("SHOT walk requested")
    except Exception as exc:
        log("SHOT walk FAIL " + repr(exc))
log("done")
