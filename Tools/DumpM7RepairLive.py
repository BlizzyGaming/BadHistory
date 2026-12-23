"""Dump live repair values and re-read the edited Blueprints."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0) if world else None
if pawn:
    move = pawn.get_editor_property("character_movement")
    u.log("M7DL pawn slot=" + str(pawn.get_editor_property("weapon_slot")) + " walk=" + str(pawn.get_editor_property("WalkSpeed")) + " run=" + str(pawn.get_editor_property("RunSpeed")) + " aim=" + str(pawn.get_editor_property("AimWalkSpeed")) + " running=" + str(pawn.get_editor_property("bRunning")) + " max=" + str(move.get_editor_property("max_walk_speed")) + " dmg=" + str(pawn.get_editor_property("weapon_damage")))
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
if world:
    peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
    hosts = list(u.GameplayStatics.get_all_actors_of_class(world, host_cls))
    if peds:
        u.log("M7DL ped0 hp=" + str(peds[0].get_editor_property("health")) + " max=" + str(peds[0].get_editor_property("max_health")))
    if hosts:
        u.log("M7DL host0 hp=" + str(hosts[0].get_editor_property("health")) + " max=" + str(hosts[0].get_editor_property("max_health")) + " dead=" + str(hosts[0].get_editor_property("dead")))
    u.log("M7DL peds=" + str(len(peds)) + " hosts=" + str(len(hosts)))

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for path, name in (
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.BP_ThirdPersonCharacter", "BP_ThirdPersonCharacter_m7repair.txt"),
    ("/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian", "BP_Pedestrian_m7repair.txt"),
    ("/Game/Combat/BP_HostileNPC.BP_HostileNPC", "BP_HostileNPC_m7repair.txt"),
):
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / name).write_text(dsl, encoding="utf8")
    u.log("M7DL dumped " + name + " len=" + str(len(dsl)))
mesh = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun")
sock = mesh.find_socket("LeftGrip") if mesh else None
u.log("M7DL shotgun LeftGrip=" + str(sock.relative_location if sock else None))
u.log("M7DL done")
