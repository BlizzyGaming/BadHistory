"""Dump possession, input, and combat gate state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7CS no game world")
else:
    pc = u.GameplayStatics.get_player_controller(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7CS pc=" + str(pc.get_class().get_name() if pc else None) + " pawn=" + str(pawn.get_class().get_name() if pawn else None) + " char=" + str(char.get_class().get_name() if char else None))
    if char:
        u.log("M7CS controlled=" + str(char.is_player_controlled()) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered) + " reloading=" + str(char.reloading) + " equipping=" + str(char.equipping) + " next=" + str(getattr(char, "next_attack", None)) + " now=" + str(u.GameplayStatics.get_time_seconds(world)))
        u.log("M7CS loc=" + str(char.get_actor_location()) + " hidden=" + str(char.is_hidden()))
    u.log("M7CS done")
