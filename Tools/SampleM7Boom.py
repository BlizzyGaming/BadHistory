import unreal as u
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
boom = pawn.get_editor_property("camera_boom")
u.log("M7BM arm=" + str(boom.get_editor_property("target_arm_length")))
try:
    u.log("M7BM collision=" + str(boom.get_editor_property("do_collision_test")))
except Exception as exc:
    u.log("M7BM collision fail " + repr(exc))
cam = pawn.get_editor_property("follow_camera")
u.log("M7BM cam=" + str(cam.get_world_location() if cam else None))
