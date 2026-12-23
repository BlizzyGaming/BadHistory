"""Equip shotgun and start the left-hand IK tick driver."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7AK no pie")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pawn.call_method("SelectWeapon", (3,))
    u.log("M7AK shotgun slot=" + str(pawn.get_editor_property("weapon_slot")))
    exec(open(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\Tools\TickM7LeftHandIK.py", encoding="utf-8").read())
