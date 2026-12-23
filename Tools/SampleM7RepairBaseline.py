"""Sample current walk speed, health, and hold distances before repairs."""
import unreal as u

STATE = {"n": 0, "handle": None}

def log(msg):
    u.log("M7BL " + str(msg))

def sample(tag, world):
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    move = pawn.get_editor_property("character_movement")
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    vel = pawn.get_velocity().length()
    log(tag + " slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " aiming=" + str(pawn.get_editor_property("aiming")) + " max=" + str(move.get_editor_property("max_walk_speed")) + " vel=" + str(round(vel, 1)))
    if gun and gun.is_visible():
        log(tag + " Grip-HandGrip_R=" + str(round((gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length(), 2)) + " LeftGrip-hand_l=" + str(round((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length(), 2)) + " gun-hand_r=" + str(round((gun.get_world_location() - mesh.get_socket_location("hand_r")).length(), 2)))

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    n = STATE["n"]
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    if n == 8:
        sample("idle-unarmed", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
    if n == 28:
        sample("walk-unarmed", world)
        u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
    if n == 36:
        pawn.call_method("SelectWeapon", (1,))
    if n == 52:
        sample("idle-m1911", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
    if n == 72:
        sample("walk-m1911", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftControl true", None)
    if n == 90:
        sample("ctrl-m1911", world)
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftControl true", None)
    if n == 108:
        sample("after-ctrl-m1911", world)
        u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
    if n == 116:
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
        peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
        hosts = list(u.GameplayStatics.get_all_actors_of_class(world, host_cls))
        if peds:
            log("ped0 hp=" + str(peds[0].get_editor_property("health")) + " max=" + str(peds[0].get_editor_property("max_health")))
        if hosts:
            log("host0 hp=" + str(hosts[0].get_editor_property("health")) + " max=" + str(hosts[0].get_editor_property("max_health")))
        log("done")
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
