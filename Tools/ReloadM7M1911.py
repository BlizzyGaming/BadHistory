"""Reload the M1911 and report ammo."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None}

def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    if state["n"] == 1:
        if char.weapon_slot != 1:
            char.call_method("SelectWeapon", (1,))
        u.log("M7RL pre ammo=" + str(char.loaded_ammo) + "/" + str(char.reserve_ammo) + " reloading=" + str(char.reloading) + " slot=" + str(char.weapon_slot))
        u.SystemLibrary.execute_console_command(w, "Input.+key R true", None)
    if state["n"] == 4:
        u.SystemLibrary.execute_console_command(w, "Input.-key R true", None)
        u.log("M7RL pressed reloading=" + str(char.reloading) + " ammo=" + str(char.loaded_ammo))
    if state["n"] in (10, 16, 22):
        u.log("M7RL t" + str(state["n"]) + " reloading=" + str(char.reloading) + " ammo=" + str(char.loaded_ammo) + "/" + str(char.reserve_ammo))
    if state["n"] >= 24 and state["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
        state["handle"] = None
        u.log("M7RL done")

state["handle"] = u.register_slate_post_tick_callback(tick)
