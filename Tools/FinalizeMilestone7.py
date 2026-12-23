"""Set combat defaults, compile Milestone 7 Blueprints, and confirm key graph markers."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("M7F " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


# pedestrian health defaults
ped = read("/Game/Pedestrians/BP_Pedestrian")
log("ped health init=" + str("MaxHealth" in ped) + " director=" + str("BP_CombatDirector" in ped) + " dead=" + str("bDead" in ped))
if "(set `self.MaxHealth` 60.0)" not in ped:
    ped = ped.replace("(set `self.NpcRole` 0)", "(set `self.NpcRole` 0)\n  (set `self.MaxHealth` 60.0)\n  (set `self.Health` 60.0)", 1)
    bp = a.load_asset("/Game/Pedestrians/BP_Pedestrian")
    d.call_method("Write", ("/Game/Pedestrians/BP_Pedestrian", ped, ""))
    log("ped health patched compile=" + str(b.compile_blueprint(bp)))
    a.save_loaded_asset(bp, False)

# hostile defaults
hostile_bp = a.load_asset("/Game/Combat/BP_HostileNPC")
hostile_cls = a.load_blueprint_class("/Game/Combat/BP_HostileNPC")
hostile = u.get_default_object(hostile_cls)
hostile.modify()
try:
    hostile.set_editor_property("auto_possess_ai", u.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
except Exception as exc:
    log("auto possess skip " + repr(exc))
mesh = hostile.get_editor_property("mesh")
mesh.set_editor_property("skeletal_mesh_asset", a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"))
mesh.set_editor_property("anim_class", a.load_blueprint_class("/Game/Pedestrians/ABP_NPCLocomotion"))
mesh.set_editor_property("animation_mode", u.AnimationMode.ANIMATION_BLUEPRINT)
a.save_loaded_asset(hostile_bp, False)

pop = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Population"))
try:
    pop.set_editor_property("vehicle_damage", 16.0)
    a.save_loaded_asset(a.load_asset("/Game/Pedestrians/BP_Population"), False)
except Exception as exc:
    log("vehicle damage skip " + repr(exc))

paths = [
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Combat/BP_CombatTestArea",
    "/Game/Combat/BP_HostileNPC",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Vehicles/BP_Silverline",
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
]
ok = True
for path in paths:
    bp = a.load_asset(path)
    status = b.compile_blueprint(bp)
    dsl = read(path)
    log("compile " + path.split("/")[-1] + "=" + str(status) + " len=" + str(len(dsl)))
    if not status:
        ok = False
    a.save_loaded_asset(bp, False)

char = read("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
log("char move=" + str("IA_Move" in char) + " attack=" + str("IA_Attack" in char) + " health=" + str("MaxHealth" in char))
hud = read("/Game/Pedestrians/BP_StreetHUD")
log("hud health=" + str("HEALTH" in hud) + " talk=" + str("Press E" in hud or "Caption" in hud))
log("all_ok=" + str(ok))
