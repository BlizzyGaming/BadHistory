"""PIE: compare requested/actual velocity after input release and inspect both hands in gun space."""
import unreal as u

w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p = u.GameplayStatics.get_player_character(w, 0)
pc = u.GameplayStatics.get_player_controller(w, 0)
m = p.mesh
move = p.character_movement

def log(s):
    u.log("ARMcheck " + str(s))

def key(k, down):
    u.SystemLibrary.execute_console_command(w, "Input." + ("+" if down else "-") + "key " + k + " true", None)

def xyz(v):
    return tuple(round(a, 1) for a in (v.x, v.y, v.z))

def hands():
    g = p.gun_mesh
    tf = g.get_world_transform()
    for side in "lr":
        points = [xyz(u.MathLibrary.inverse_transform_location(tf, m.get_socket_location(b + side)))
                  for b in ("hand_", "HandGrip_", "index_01_", "middle_01_", "middle_03_", "thumb_03_")]
        r = m.get_socket_rotation("hand_" + side)
        log((p.weapon_slot, side, points, "rot", tuple(round(x,1) for x in (r.pitch,r.yaw,r.roll))))
    log((p.weapon_slot, "weapon", str(g.get_world_rotation()),"root",p.is_playing_root_motion()))

def sample(what):
    log((p.weapon_slot,what,xyz(p.get_actor_location()),xyz(p.get_velocity()),xyz(move.get_current_acceleration()),
         p.get_editor_property("bRunning"),p.is_playing_root_motion(),p.get_editor_property("HoldAnimState")))

def test():
    for k in ("W","LeftControl","RightMouseButton","LeftMouseButton","H","R"):
        key(k,False)
    yield 3
    for slot in (1,2,3,4):
        # Open pavement: an obstacle would make an unwanted root-motion
        # translation look like a successful stop.
        pc.set_control_rotation(u.Rotator(0,0,90))
        p.set_actor_location(u.Vector(-1530,-8100,110),False,True)
        p.set_actor_rotation(u.Rotator(0,0,90),False)
        p.call_method("SelectWeapon",(slot,))
        yield 7
        sample("idle")
        hands()
        key("W",True)
        yield 6
        sample("walk")
        key("W",False)
        yield 3
        sample("release")
        yield 5
        sample("rest")
        key("LeftControl",True)
        yield 2
        sample("ctrl only")
        key("W",True)
        yield 5
        sample("run")
        key("LeftControl",False)
        yield 4
        sample("walk2")
        key("W",False)
        yield 4
        sample("release2")
        yield 4
        sample("rest2")
    log("done")

def start(steps):
    due = 0
    def tick(dt):
        nonlocal due
        try:
            if not u.SystemLibrary.is_valid(p):
                raise StopIteration
            now = u.GameplayStatics.get_time_seconds(w)
            if now >= due:
                due = now + next(steps)*0.30
        except BaseException as exc:
            u.unregister_slate_post_tick_callback(handle)
            if u.SystemLibrary.is_valid(p):
                for k in ("W","LeftControl","RightMouseButton"):
                    key(k,False)
            if not isinstance(exc, StopIteration):
                raise
    handle = u.register_slate_post_tick_callback(tick)

if __name__ in ("__main__", "builtins"):
    start(test())
