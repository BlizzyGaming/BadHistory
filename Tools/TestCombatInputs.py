"""Inject combat inputs and sample resulting player/NPC state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7T no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    local_player = None
    for obj in u.ObjectIterator(u.LocalPlayer):
        if obj and "Default__" not in obj.get_name():
            local_player = obj
            break
    subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem) if local_player else None
    u.log("M7T subsystem=" + str(bool(subsystem)))

    def inject(path):
        action = u.EditorAssetLibrary.load_asset(path)
        if not action:
            action = u.load_asset(path)
        if subsystem and action:
            subsystem.inject_input_vector_for_action(action, u.Vector(1.0, 0.0, 0.0), [], [])
            u.log("M7T injected " + path.split("/")[-1])
        else:
            u.log("M7T inject failed " + path)

    # punch while unarmed
    inject("/Game/Combat/Input/IA_Attack")
    u.log("M7T after punch slot=" + str(char.weapon_slot) + " combo=" + str(char.combo_index) + " holstered=" + str(char.holstered))

    # block
    inject("/Game/Combat/Input/IA_Aim")
    u.log("M7T after aim/block blocking=" + str(char.blocking) + " aiming=" + str(char.aiming))

    # equip handgun
    inject("/Game/Combat/Input/IA_Weapon2")
    u.log("M7T after weapon2 slot=" + str(char.weapon_slot) + " name=" + str(char.weapon_name) + " loaded=" + str(char.loaded_ammo) + " reserve=" + str(char.reserve_ammo) + " holstered=" + str(char.holstered) + " dmg=" + str(char.weapon_damage) + " range=" + str(char.weapon_range))

    gun_visible = False
    try:
        body = char.gun_body
        gun_visible = bool(body and body.is_visible())
        u.log("M7T gun body visible=" + str(gun_visible) + " attach=" + str(body.get_attach_socket_name() if body else None) + " loc=" + str(body.get_editor_property("relative_location") if body else None))
    except Exception as exc:
        u.log("M7T gun err " + repr(exc))

    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for h in hostiles:
        u.log("M7T hostile slot=" + str(h.weapon_slot) + " armed=" + str(h.armed) + " hp=" + str(h.health) + " ammo=" + str(h.loaded_ammo) + " loc=" + str(h.get_actor_location()) + " dead=" + str(h.dead))

    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    flee = 0
    codes = {}
    for p in peds:
        codes[p.reaction_code] = codes.get(p.reaction_code, 0) + 1
        if p.reaction_code > 1:
            flee += 1
    u.log("M7T ped codes=" + str(codes) + " flee=" + str(flee) + " sample hp=" + str(peds[0].health if peds else None) + " max=" + str(peds[0].max_health if peds else None))
    u.log("M7T done")
