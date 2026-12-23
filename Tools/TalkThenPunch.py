"""Start a conversation, punch, and report whether talking stopped."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TI no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
    talking = [p for p in peds if p.talking]
    u.log("M7TI talking_before=" + str(len(talking)) + " holstered=" + str(char.holstered if char else None))
    u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    u.log("M7TI punched")
