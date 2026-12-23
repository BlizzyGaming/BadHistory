"""Fire once and sample blood FX on the same and following ticks."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None}
SHOT = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_BloodHit.png"
try:
    SHOT = SHOTPATH
except NameError:
    pass


def log(msg):
    u.log("M7BL " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    char = u.GameplayStatics.get_player_character(w, 0)
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    fxs = list(u.GameplayStatics.get_all_actors_of_class(w, fx_cls))
    log(tag + " ammo=" + str(char.loaded_ammo) + " fx=" + str(len(fxs)))
    for fx in fxs[:8]:
        log(tag + " fx loc=" + str(fx.get_actor_location()) + " mode=" + str(fx.fx_mode) + " blood=" + str(fx.blood_level) + " life=" + str(fx.life_left))
    if state["target"]:
        t = state["target"]
        log(tag + " " + t.get_name() + " hp=" + str(t.health) + " wounds=" + str(t.wound_count) + " dead=" + str(t.dead))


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
        state["target"] = living[0]
        try:
            state["target"].character_movement.disable_movement()
        except Exception:
            pass
    if state["n"] in (4, 8, 12):
        cam_loc = cam.get_camera_location()
        fwd = cam.get_camera_rotation().get_forward_vector()
        chest = cam_loc + fwd * 480.0
        state["target"].set_actor_location(u.Vector(chest.x, chest.y, char.get_actor_location().z), False, True)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["target"].get_actor_location() + u.Vector(0, 0, 42)))
    if state["n"] == 14:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 15:
        sample("t15")
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT)
        log("shot " + SHOT)
    if state["n"] == 16:
        sample("t16")
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
    if state["n"] >= 18 and state["handle"] is not None:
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
