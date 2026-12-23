"""Place two civilians, fire the equipped weapon, and sample damage, FX, and a screenshot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None}
SHOT = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_FireNow.png"
try:
    SHOT = SHOTPATH
except NameError:
    pass


def log(msg):
    u.log("M7DT " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        log(tag + " no world")
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shots = list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls))
    fxs = list(u.GameplayStatics.get_all_actors_of_class(w, fx_cls))
    log(tag + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming) + " shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
    for s in shots[:8]:
        log(tag + " shot dmg=" + str(s.shot_damage) + " impact=" + str(s.impact_point) + " life=" + str(s.life_left))
    for fx in fxs[:6]:
        log(tag + " fx loc=" + str(fx.get_actor_location()) + " life=" + str(fx.life_left) + " mode=" + str(fx.fx_mode) + " blood=" + str(fx.blood_level))
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls):
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        if dist < 700.0:
            log(tag + " " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(p.wound_count) + " dist=" + str(round(dist, 1)))


def place_pair(w, char, pc):
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
    living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    origin = char.get_actor_location()
    fwd = char.get_actor_forward_vector()
    right = char.get_actor_right_vector()
    spots = [
        u.Vector(origin.x + fwd.x * 420.0 - right.x * 55.0, origin.y + fwd.y * 420.0 - right.y * 55.0, origin.z),
        u.Vector(origin.x + fwd.x * 420.0 + right.x * 55.0, origin.y + fwd.y * 420.0 + right.y * 55.0, origin.z),
    ]
    placed = []
    for i, p in enumerate(living[:2]):
        try:
            p.character_movement.disable_movement()
        except Exception:
            pass
        p.set_actor_location(spots[i], False, True)
        placed.append(p)
        log("placed " + p.get_name() + " hp=" + str(p.health) + " loc=" + str(p.get_actor_location()))
    if placed:
        chest = placed[0].get_actor_location() + u.Vector(0, 0, 42)
        cam = u.GameplayStatics.get_player_camera_manager(w, 0)
        look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest)
        pc.set_control_rotation(look)
    return placed


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    if state["n"] == 1:
        place_pair(w, char, pc)
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
    if state["n"] == 14:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
        log("fired")
    if state["n"] == 15:
        sample("hit")
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT)
        log("shot " + SHOT)
    if state["n"] == 18:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        sample("after")
    if state["n"] >= 22 and state["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
        log("done")


if not world:
    log("no world")
else:
    state["handle"] = u.register_slate_post_tick_callback(tick)
    log("armed")
