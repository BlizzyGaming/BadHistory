"""Dump runtime property names for combat PIE sampling."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7P no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    u.log("M7P pawn=" + str(pawn.get_class().get_name() if pawn else None))
    if char:
        names = [n for n in dir(char) if not n.startswith("_")]
        interesting = [n for n in names if any(k in n.lower() for k in ["health", "weapon", "ammo", "holst", "aim", "block", "dead", "reload", "combo", "combat"])]
        u.log("M7P char props=" + ",".join(interesting))
        for n in interesting:
            try:
                u.log("M7P char " + n + "=" + str(getattr(char, n)))
            except Exception as exc:
                u.log("M7P char " + n + " err " + repr(exc))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    u.log("M7P hostiles=" + str(len(hostiles)))
    if hostiles:
        h = hostiles[0]
        names = [n for n in dir(h) if not n.startswith("_")]
        interesting = [n for n in names if any(k in n.lower() for k in ["health", "weapon", "ammo", "armed", "dead", "reload", "detect", "attack"])]
        u.log("M7P hostile props=" + ",".join(interesting))
        for n in interesting:
            try:
                u.log("M7P hostile " + n + "=" + str(getattr(h, n)))
            except Exception as exc:
                u.log("M7P hostile " + n + " err " + repr(exc))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    u.log("M7P peds=" + str(len(peds)))
    if peds:
        p = peds[0]
        names = [n for n in dir(p) if not n.startswith("_")]
        interesting = [n for n in names if any(k in n.lower() for k in ["health", "dead", "react", "talk", "panic", "combat"])]
        u.log("M7P ped props=" + ",".join(interesting))
        for n in interesting:
            try:
                u.log("M7P ped " + n + "=" + str(getattr(p, n)))
            except Exception as exc:
                u.log("M7P ped " + n + " err " + repr(exc))
    u.log("M7P done")
