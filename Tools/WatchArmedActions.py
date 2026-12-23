"""PIE side views. Move with A perpendicular to the camera, not via character transforms."""
from pathlib import Path
import unreal as u

w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p = u.GameplayStatics.get_player_character(w,0)
pc = u.GameplayStatics.get_player_controller(w,0)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))

def command(s):
    u.SystemLibrary.execute_console_command(w,s,None)

def key(k,on):
    command("Input."+("+" if on else "-")+"key "+k+" true")

def shot(name):
    g = p.gun_mesh
    delta = (g.get_socket_location("LeftGrip")-p.mesh.get_socket_location("HandGrip_L")).length()
    u.log(f"ARMA {p.weapon_slot} {name} v={p.get_velocity().length():.1f} palm={delta:.1f} aim={p.aiming} reload={p.reloading} ammo={p.loaded_ammo}")
    u.AutomationLibrary.take_high_res_screenshot(960,540,str(out/f"Action{p.weapon_slot}_{name}.png"))

def run():
    command("FOV 40")
    for slot in range(globals().get("FIRST_SLOT",1),5):
        pc.set_control_rotation(u.Rotator(0,-5,180))
        p.set_actor_location(u.Vector(-1530,-8100,110),False,True)
        p.set_actor_rotation(u.Rotator(0,0,90),False)
        p.call_method("SelectWeapon",(slot,))
        yield 6
        assert p.weapon_slot == slot and not p.holstered
        key("A",True)
        yield 4
        shot("walk")
        yield 3
        key("LeftControl",True)
        yield 4
        shot("run")
        yield 3
        key("LeftControl",False)
        key("A",False)
        yield 4
        key("RightMouseButton",True)
        yield 3
        shot("aim")
        yield 3
        u.GameplayStatics.set_global_time_dilation(w,0.22)
        key("LeftMouseButton",True)
        yield 0.4
        key("LeftMouseButton",False)
        shot("fire")
        yield 0.65
        key("RightMouseButton",False)
        u.GameplayStatics.set_global_time_dilation(w,1.0)
        yield 3
        key("R",True)
        yield 2
        key("R",False)
        shot("reload")
        yield 8
        for _ in range(10):
            if not p.reloading:
                break
            yield 1
        assert not p.reloading
    u.log("ARMA done")

steps = run()
due = 0
def tick(dt):
    global due
    try:
        if not u.SystemLibrary.is_valid(p):
            raise StopIteration
        now = u.GameplayStatics.get_time_seconds(w)
        if now >= due:
            due = now + next(steps)*0.30
    except BaseException as err:
        u.unregister_slate_post_tick_callback(handle)
        if u.SystemLibrary.is_valid(p):
            u.GameplayStatics.set_global_time_dilation(w,1.0)
            command("FOV 0")
            for k in ("A","LeftControl","RightMouseButton","LeftMouseButton","R"):
                key(k,False)
        if not isinstance(err,StopIteration):
            raise
handle = u.register_slate_post_tick_callback(tick)
