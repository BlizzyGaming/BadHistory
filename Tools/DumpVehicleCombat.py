"""Dump possessed pawn and stored character weapon state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7VC no game world")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    chars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.BP_ThirdPersonCharacter_C"))
    u.log("M7VC pawn=" + str(pawn.get_class().get_name() if pawn else None) + " chars=" + str(len(chars)))
    if pawn:
        u.log("M7VC pawnloc=" + str(pawn.get_actor_location()) + " speed=" + str(round(pawn.get_velocity().length(), 1)))
        boom = None
        try:
            boom = pawn.get_component_by_class(u.SpringArmComponent)
        except Exception:
            boom = None
        if boom:
            rot = boom.get_editor_property("relative_rotation")
            u.log("M7VC boom pitch=" + str(rot.pitch) + " yaw=" + str(rot.yaw))
    for char in chars:
        try:
            u.log("M7VC char slot=" + str(char.weapon_slot) + " name=" + str(char.weapon_name) + " holstered=" + str(char.holstered) + " loaded=" + str(char.loaded_ammo) + " reserve=" + str(char.reserve_ammo) + " hidden=" + str(char.is_hidden()))
        except Exception as exc:
            u.log("M7VC char err " + repr(exc) + " slot=" + str(getattr(char, "weapon_slot", None)) + " loaded=" + str(getattr(char, "loaded_ammo", None)))
    u.log("M7VC done")
