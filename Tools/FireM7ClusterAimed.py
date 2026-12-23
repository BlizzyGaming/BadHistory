"""Place two civilians, aim at the left one, fire, and confirm only that actor is damaged."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "a": None, "b": None}
SHOT = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_ClusterFire.png"
try:
    SHOT = SHOTPATH
except NameError:
    pass


def log(msg):
    u.log("M7CA " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    char = u.GameplayStatics.get_player_character(w, 0)
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fxs = list(u.GameplayStatics.get_all_actors_of_class(w, fx_cls))
    shots = list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls))
    log(tag + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
    for fx in fxs[:6]:
        log(tag + " fx loc=" + str(fx.get_actor_location()) + " mode=" + str(fx.fx_mode) + " blood=" + str(fx.blood_level) + " life=" + str(fx.life_left))
    for p in (state["a"], state["b"]):
        if p:
            log(tag + " " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(p.wound_count))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    if state["n"] == 1:
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        state["a"] = living[0]
        state["b"] = living[1]
        for p in (state["a"], state["b"]):
            try:
                p.character_movement.disable_movement()
            except Exception:
                pass
    if state["n"] in (4, 8, 12):
        cam_loc = cam.get_camera_location()
        fwd = cam.get_camera_rotation().get_forward_vector()
        right = cam.get_camera_rotation().get_right_vector()
        chest = cam_loc + fwd * 520.0
        z = char.get_actor_location().z
        state["a"].set_actor_location(u.Vector(chest.x - right.x * 70.0, chest.y - right.y * 70.0, z), False, True)
        state["b"].set_actor_location(u.Vector(chest.x + right.x * 70.0, chest.y + right.y * 70.0, z), False, True)
        look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["a"].get_actor_location() + u.Vector(0, 0, 42))
        pc.set_control_rotation(look)
    if state["n"] == 14:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
        log("fired")
    if state["n"] == 16:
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
