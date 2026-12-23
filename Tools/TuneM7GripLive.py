"""Live-tune the equipped weapon rotation and capture a side view."""
import unreal as u

def log(msg):
    u.log("M7GT " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
gun = pawn.get_editor_property("gun_mesh")
mesh = pawn.get_editor_property("mesh")
pc = u.GameplayStatics.get_player_controller(world, 0)

pitch = 0.0
yaw = 90.0
roll = 0.0
loc = (1.4, 1.1, -0.6)
shot = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_Tune.png"
cam_yaw = 78.0
try:
    pitch = PITCH
except NameError:
    pass
try:
    yaw = YAW
except NameError:
    pass
try:
    roll = ROLL
except NameError:
    pass
try:
    loc = LOC
except NameError:
    pass
try:
    shot = SHOT
except NameError:
    pass
try:
    cam_yaw = CAM_YAW
except NameError:
    pass

# Unreal Python Rotator is (roll, pitch, yaw).
rot = u.Rotator(roll, pitch, yaw)
log("constructed rot=" + str(rot))
try:
    gun.k2_attach_to_component(mesh, "HandGrip_R", u.AttachmentRule.SNAP_TO_TARGET, u.AttachmentRule.SNAP_TO_TARGET, u.AttachmentRule.KEEP_RELATIVE, False)
except Exception as exc:
    log("attach fail " + repr(exc))
try:
    gun.k2_set_relative_location(u.Vector(loc[0], loc[1], loc[2]), False, True)
    gun.k2_set_relative_rotation(rot, False, True)
except Exception as exc:
    log("k2 set fail " + repr(exc))
    gun.set_editor_property("relative_location", u.Vector(loc[0], loc[1], loc[2]))
    gun.set_editor_property("relative_rotation", rot)

fwd = pawn.get_actor_forward_vector()
gun_fwd = gun.get_forward_vector()
log("relrot=" + str(gun.get_editor_property("relative_rotation")) + " relloc=" + str(gun.get_editor_property("relative_location")))
log("gun world=" + str(gun.get_world_location()) + " worldrot=" + str(gun.get_world_rotation()))
log("gun fwd=" + str(gun_fwd) + " dot=" + str(gun_fwd.dot(fwd)))
log("muzzle=" + str(gun.get_socket_location("Muzzle")) + " grip=" + str(gun.get_socket_location("Grip")))
log("hand_r=" + str(mesh.get_socket_location("hand_r")) + " hand_l=" + str(mesh.get_socket_location("hand_l")))
log("LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
log("Grip-to-HandGrip_R=" + str((gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length()))

try:
    pc.set_control_rotation(u.Rotator(0.0, -8.0, cam_yaw))
    log("camera yaw " + str(cam_yaw))
except Exception as exc:
    log("camera fail " + repr(exc))

u.AutomationLibrary.take_high_res_screenshot(1920, 1080, shot)
log("shot " + shot)
