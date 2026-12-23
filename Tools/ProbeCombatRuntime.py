"""Probe PIE combat state, director, FX spawn, and live graph markers."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.log("M7PR in_play=" + str(level.is_in_play_in_editor()) + " world=" + str(bool(world)))

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)

def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""

char_dsl = read("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
ped_dsl = read("/Game/Pedestrians/BP_Pedestrian")
fx_dsl = read("/Game/Combat/BP_CombatFX")
hostile_dsl = read("/Game/Combat/BP_HostileNPC")
(out / "M7_Character_nowlive.txt").write_text(char_dsl, encoding="utf8")
(out / "M7_Pedestrian_nowlive.txt").write_text(ped_dsl, encoding="utf8")
u.log("M7PR los=" + str("LineOfSightTo" in char_dsl) + " sphere=" + str("SphereTraceSingle" in char_dsl) + " fxspawn=" + str(char_dsl.count("BP_CombatFX")))
u.log("M7PR danger_before_talk=" + str(ped_dsl.find("DangerUntil") < ped_dsl.find("self.Talking") if "self.Talking" in ped_dsl else False) + " combat_hold=" + str("CombatHold" in ped_dsl))
u.log("M7PR fxlife=" + str("0.45" in fx_dsl) + " hostile_fmax0=" + str("FMax` (- (`self.Health`) Amount) 0.0" in hostile_dsl or "FMax` (- (`self.Health`) Amount) 0.0)" in hostile_dsl))

if world:
    char = u.GameplayStatics.get_player_character(world, 0)
    now = u.GameplayStatics.get_time_seconds(world)
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    fx = u.GameplayStatics.get_all_actors_of_class(world, fx_cls)
    u.log("M7PR player loc=" + str(char.get_actor_location()) + " slot=" + str(char.weapon_slot) + " loaded=" + str(char.loaded_ammo) + " holstered=" + str(char.holstered) + " hp=" + str(char.health) + " dead=" + str(char.dead))
    u.log("M7PR directors=" + str(len(directors)) + " fx=" + str(len(fx)) + " now=" + str(now))
    for i, director in enumerate(directors):
        u.log("M7PR dir" + str(i) + " until=" + str(director.danger_until) + " kind=" + str(director.danger_kind) + " radius=" + str(director.danger_radius) + " point=" + str(director.danger_point))
    try:
        loc = char.get_actor_location() + u.Vector(80.0, 0.0, 55.0)
        spawned = u.GameplayStatics.begin_deferred_actor_spawn_from_class(
            world, fx_cls, u.Transform(location=loc), u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, char
        )
        if spawned:
            spawned = u.GameplayStatics.finish_spawning_actor(spawned, u.Transform(location=loc))
        fx2 = u.GameplayStatics.get_all_actors_of_class(world, fx_cls)
        u.log("M7PR py_spawn=" + str(bool(spawned)) + " fx_after=" + str(len(fx2)))
        if spawned:
            u.log("M7PR py_fx life=" + str(getattr(spawned, "life_left", "missing")) + " hidden=" + str(spawned.is_hidden()))
    except Exception as exc:
        u.log("M7PR py_spawn_err " + repr(exc))
    if directors:
        try:
            directors[0].call_method("ReportDanger", (char.get_actor_location(), 2, 2800.0))
            u.log("M7PR reported until=" + str(directors[0].danger_until) + " kind=" + str(directors[0].danger_kind))
        except Exception as exc:
            u.log("M7PR report_err " + repr(exc))
u.log("M7PR done")
