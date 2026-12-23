"""Re-equip the current weapon so the mesh reattaches after a bad live transform."""
import unreal as u

def log(msg):
    u.log("M7GR " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
slot = int(pawn.get_editor_property("weapon_slot"))
log("slot=" + str(slot))
try:
    pawn.call_method("SelectWeapon", (slot if slot > 0 else 1,))
    log("SelectWeapon called")
except Exception as exc:
    log("SelectWeapon fail " + repr(exc))
gun = pawn.get_editor_property("gun_mesh")
mesh = pawn.get_editor_property("mesh")
try:
    gun.k2_attach_to_component(mesh, "HandGrip_R", u.AttachmentRule.SNAP_TO_TARGET, u.AttachmentRule.SNAP_TO_TARGET, u.AttachmentRule.KEEP_RELATIVE, False)
    gun.set_editor_property("relative_location", u.Vector(1.4, 1.1, -0.6))
    gun.set_editor_property("relative_rotation", u.Rotator(0.0, 0.0, 0.0))
    gun.set_visibility(True, False)
    log("reattached")
except Exception as exc:
    log("reattach fail " + repr(exc))
log("gun world=" + str(gun.get_world_location()) + " rot=" + str(gun.get_world_rotation()))
log("rel loc=" + str(gun.get_editor_property("relative_location")) + " relrot=" + str(gun.get_editor_property("relative_rotation")))
log("fwd=" + str(gun.get_forward_vector()))
