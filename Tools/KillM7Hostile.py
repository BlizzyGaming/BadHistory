"""Teleport near an armed hostile and apply lethal combat damage."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7KILL no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    target = None
    for h in hostiles:
        if h.armed and not h.dead:
            target = h
            break
    if not target:
        u.log("M7KILL no armed hostile")
    else:
        loc = target.get_actor_location()
        char.set_actor_location(u.Vector(loc.x - 280.0, loc.y, loc.z + 20.0), False, True)
        try:
            target.call_method("ApplyCombatDamage", (80.0, 2))
            u.log("M7KILL called ApplyCombatDamage")
        except Exception as exc:
            u.log("M7KILL call fail " + repr(exc))
            try:
                target.apply_combat_damage(80.0, 2)
                u.log("M7KILL python apply")
            except Exception as exc2:
                u.log("M7KILL apply fail " + repr(exc2))
        u.log("M7KILL hostile hp=" + str(target.health) + " dead=" + str(target.dead) + " loc=" + str(target.get_actor_location()))
