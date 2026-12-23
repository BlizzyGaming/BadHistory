"""Play-only closeups and stop tests. Uses the actual weapon number keys and physical movement input."""
from pathlib import Path
import unreal as u

w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(w,0)
p = u.GameplayStatics.get_player_character(w,0)
m = p.mesh
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))

def cmd(s):
    u.SystemLibrary.execute_console_command(w,s,None)

def key(name,down):
    cmd("Input." + ("+" if down else "-") + "key " + name + " true")

def reset():
    if not u.SystemLibrary.is_valid(p):
        return
    for k in ("W","LeftControl","RightMouseButton","LeftMouseButton","R","H","Two","Three","Four","Five"):
        key(k,False)
    cmd("FOV 0")

def sample(tag):
    g = p.gun_mesh
    wrist = m.get_socket_location("hand_l")
    rot = m.get_socket_rotation("hand_l")
    contact = (g.get_socket_location("LeftGrip")-m.get_socket_location("HandGrip_L")).length()
    err = (g.get_socket_location("SupportWrist")-wrist).length() if p.weapon_slot>=3 else -1
    grip = (g.get_socket_location("Grip")-m.get_socket_location("HandGrip_R")).length()
    pos = p.get_actor_location()
    u.log("ARMP %d %s v=%.1f xy=%.1f,%.1f run=%s root=%s mode=%d grip=%.1f palm=%.1f ik=%.1f rot=%.0f/%.0f/%.0f aim=%s ammo=%d reload=%s holster=%s" % (
        p.weapon_slot,tag,p.get_velocity().length(),pos.x,pos.y,p.get_editor_property("bRunning"),
        p.is_playing_root_motion(),p.get_editor_property("HoldAnimState"),grip,contact,err,
        rot.pitch,rot.yaw,rot.roll,p.aiming,p.loaded_ammo,p.reloading,p.holstered))
    assert not p.is_playing_root_motion(),tag
    assert p.get_editor_property("bRunning") == (tag in ("run","resume")),tag
    expected = {"aim":180,"walk":300,"run":600,"resume":600,"walk2":300,
                "fire":300,"loaded":300,"reload":300,"holster":300,"draw":300,"switch":300}
    assert abs(p.get_velocity().length()-expected.get(tag,0))<1,tag

def capture(tag):
    sample(tag)
    assert p.gun_mesh.get_attach_parent() == m
    u.AutomationLibrary.take_high_res_screenshot(1200,675,str(out/f"Hands{p.weapon_slot}_{tag}.png"))

def setup(yaw):
    pc.set_control_rotation(u.Rotator(0,-3,yaw))
    p.set_actor_location(u.Vector(-1530,-8100,110),False,True)
    p.set_actor_rotation(u.Rotator(),False)

def play():
    reset()
    yield 3
    for i,k in enumerate(("Two","Three","Four","Five"),1):
        setup(100)
        key(k,True)
        yield 2
        key(k,False)
        yield 4
        assert p.weapon_slot == i and not p.holstered
        cmd("FOV 36")
        yield 3
        capture("left")
        yield 3
        pc.set_control_rotation(u.Rotator(0,-14,145))
        yield 3
        capture("front")
        yield 3
        cmd("FOV 0")
        setup(90)
        key("W",True)
        yield 5
        sample("walk")
        key("LeftControl",True)
        yield 5
        sample("run")
        key("RightMouseButton",True)
        yield 4
        sample("aim")
        key("RightMouseButton",False)
        yield 4
        sample("resume")
        key("LeftControl",False)
        yield 3
        sample("walk2")
        key("W",False)
        yield 4
        sample("stop")
        stopped = p.get_actor_location()
        key("LeftControl",True)
        yield 4
        sample("still")
        assert (p.get_actor_location()-stopped).length()<0.1
        key("LeftControl",False)
        setup(90)
        key("W",True)
        yield 4
        before = p.loaded_ammo
        key("LeftMouseButton",True)
        yield 2
        key("LeftMouseButton",False)
        sample("fire")
        assert p.loaded_ammo < before
        yield 3
        key("R",True)
        yield 2
        key("R",False)
        sample("reload")
        assert p.reloading
        yield 10
        sample("loaded")
        assert not p.reloading and p.loaded_ammo==before
        key("H",True)
        yield 2
        key("H",False)
        sample("holster")
        assert p.holstered
        yield 2
        key("H",True)
        yield 2
        key("H",False)
        yield 4
        sample("draw")
        assert not p.holstered and p.weapon_slot==i
        next_key = ("Three","Four","Five","Two")[i-1]
        key(next_key,True)
        yield 2
        key(next_key,False)
        yield 4
        sample("switch")
        assert p.weapon_slot == i%4+1
        key("W",False)
        yield 5
        sample("after_switch")
    u.log("ARMP done")

steps = play()
due = 0
def tick(dt):
    global due
    try:
        if not u.SystemLibrary.is_valid(p):
            raise StopIteration
        now = u.GameplayStatics.get_time_seconds(w)
        if now >= due:
            # Wait in gameplay time so foreground PIE doesn't sample before
            # equip, acceleration, reload and montage transitions can finish.
            due = now + next(steps)*0.30
    except BaseException as e:
        u.unregister_slate_post_tick_callback(handle)
        reset()
        if not isinstance(e,StopIteration):
            raise
handle = u.register_slate_post_tick_callback(tick)
