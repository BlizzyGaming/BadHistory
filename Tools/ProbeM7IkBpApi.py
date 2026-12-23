"""Probe Blueprint-callable Control Rig APIs for gameplay left-hand IK."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for node in [
    "ControlRig.FindControlRigs",
    "ControlRig.SetVariableFromString",
    "ControlRig.GetHierarchy",
    "RigHierarchy.SetGlobalTransform",
    "RigHierarchy.SetControlGlobalTransform",
    "ControlRigComponent.SetControlRig",
    "SkeletalMeshComponent.GetAnimInstance",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7IB " + node + " " + str(schema).replace("\n", " ")[:450])
    except Exception as exc:
        u.log("M7IB fail " + node + " " + str(exc)[:180])

# Live methods
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    try:
        found = u.ControlRig.find_control_rigs(mesh, u.ControlRig)
        u.log("M7IB found=" + str(found))
    except Exception as exc:
        u.log("M7IB find fail " + repr(exc)[:160])
        try:
            found = u.ControlRig.find_control_rigs(mesh)
            u.log("M7IB found2=" + str(found))
        except Exception as exc2:
            u.log("M7IB find2 fail " + repr(exc2)[:160])
u.log("M7IB done")
