"""Capture actual rendered editor views of the saved Strip without modifying the level."""
import unreal as u
from pathlib import Path
out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"Strip76"
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
play=u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
assert "L_Strip_1976" in (editor.get_game_world() if play else editor.get_editor_world()).get_path_name()
if play:
    w=editor.get_game_world()
    pc=u.GameplayStatics.get_player_controller(w,0)
    pawn=pc.get_pawn() if hasattr(pc,"get_pawn") else pc.get_controlled_pawn()
    assert isinstance(pawn,u.Character)
    origin=pawn.get_actor_transform()
    view=pc.get_control_rotation()
    hidden=pawn.get_editor_property("hidden")
    pawn.character_movement.disable_movement()
    pawn.set_actor_hidden_in_game(True)
views=globals().get("cameras",[
    ("Comet",(-12,-54,2.1),10,20),
    ("Boulevard",(-6,-99,2.5),7,77),
    ("Mariposa",(8,-47,2),10,164),
    ("Cardenal",(-6,2,2.4),10,128),
    ("Court",(35,108,2.5),6,-108),
    ("Mesa",(-7,10,2.5),17,44),
    ("Overlook",(-13,-14,2),13,40),
    ("Overview",(-62,-158,68),-24,64)])
def run():
    for label,xyz,pitch,yaw in views:
        if play:
            pawn.set_actor_location(u.Vector(*[v*100 for v in xyz]),False,True)
            pc.set_control_rotation(u.Rotator(0,pitch,yaw))
        else:
            editor.set_level_viewport_camera_info(u.Vector(*[100*v for v in xyz]),u.Rotator(0,pitch,yaw))
        yield 7
        u.AutomationLibrary.take_high_res_screenshot(1440,810,str(out/(label+".png")))
        u.log("S76 shot "+label)
        yield 4
    u.log("S76 views done")
steps=run()
wait=0
def tick(dt):
    global wait
    wait-=1
    if wait<=0:
        try:
            wait=next(steps)
        except BaseException as err:
            u.unregister_slate_post_tick_callback(handle)
            if play and u.SystemLibrary.is_valid(pawn):
                pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
                pawn.set_actor_transform(origin,False,True)
                pawn.set_actor_hidden_in_game(hidden)
                pc.set_control_rotation(view)
            if not isinstance(err,StopIteration):raise
handle=u.register_slate_post_tick_callback(tick)
