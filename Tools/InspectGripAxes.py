"""PIE: compare the solved arm with the source pose at the same point in the idle cycle."""
import unreal as u

w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p = u.GameplayStatics.get_player_character(w,0)
m = p.mesh
def measure(tag):
    tr = m.get_socket_transform
    upper,lower,wrist = [tr(b,u.RelativeTransformSpace.RTS_ACTOR) for b in ("upperarm_l","lowerarm_l","hand_l")]
    def local(t,v):
        return u.MathLibrary.inverse_transform_location(t,v.translation)
    u.log("ARMAX "+str((tag,upper.rotation.rotator(),lower.rotation.rotator(),wrist.rotation.rotator(),
                        local(upper,lower),local(upper,wrist),local(lower,wrist),
                        local(tr("hand_r",u.RelativeTransformSpace.RTS_ACTOR),wrist))))
    g = p.gun_mesh.get_world_transform()
    u.log("ARMAX contact "+str([str(u.MathLibrary.inverse_transform_location(g,m.get_socket_location(b))) for b in
         ("HandGrip_L","hand_l","index_01_l","index_03_l","middle_01_l","middle_03_l","thumb_03_l")]))

def run():
    for slot in (3,4):
        p.call_method("SelectWeapon",(slot,))
        yield 6
        measure("solved")
        p.set_editor_property("left_hand_ik",0.0)
        yield 3
        measure("source")
        p.set_editor_property("left_hand_ik",1.0)
        yield 3
    u.log("ARMAX done")
steps = run()
delay = 0
def tick(dt):
    global delay
    delay -= 1
    if delay <= 0:
        try:
            delay = next(steps)
        except BaseException as err:
            u.unregister_slate_post_tick_callback(handle)
            if not isinstance(err,StopIteration):
                raise
handle = u.register_slate_post_tick_callback(tick)
