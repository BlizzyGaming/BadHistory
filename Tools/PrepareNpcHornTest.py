"""Create a stopped-car horn, exit, and talk-again playtest."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("HORN " + str(msg))


probe_path = "/Game/Developers/WalkerQA/TEMP_Horn"
if a.does_asset_exist(probe_path):
    a.delete_asset(probe_path)
factory = u.BlueprintFactory()
factory.set_editor_property("parent_class", u.Actor)
bp = u.AssetToolsHelpers.get_asset_tools().create_asset("TEMP_Horn", "/Game/Developers/WalkerQA", u.Blueprint, factory)
a.save_loaded_asset(bp)

source = r'''(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.Delay` 2.4)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_ThirdPersonPlayerController_C Pawn" null)
  (`Actor.K2_TeleportTo` (`GameplayStatics.GetPlayerPawn` 0) (-1100.0 -3000.0 117.0) (struct))
  (`KismetSystemLibrary.Delay` 0.25)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key F true" null)
  (`KismetSystemLibrary.Delay` 0.25)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_ThirdPersonPlayerController_C Pawn" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key F true" null)
  (bind best (`GameplayStatics.GetActorOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
  (if (`KismetSystemLibrary.IsValid` best)
    (`Actor.K2_SetActorTransform` (`GameplayStatics.GetPlayerPawn` 0) (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation` best) (0.0 -780.0 20.0)) (struct :`Yaw` 90.0) (1.0 1.0 1.0)) false true)
    (`PrimitiveComponent.SetPhysicsLinearVelocity` (cast `PrimitiveComponent` (`self.K2_GetRootComponent` (`GameplayStatics.GetPlayerPawn` 0)) :!pure true) (0.0 0.0 0.0) false "None"))
  (`KismetSystemLibrary.Delay` 0.35)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_Pedestrian_C ReactionCode" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key H true" null)
  (`KismetSystemLibrary.Delay` 0.22)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_Pedestrian_C ReactionCode" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key H true" null)
  (`KismetSystemLibrary.Delay` 0.35)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_Pedestrian_C ReactionCode" null)
  (`PrimitiveComponent.SetPhysicsLinearVelocity` (cast `PrimitiveComponent` (`self.K2_GetRootComponent` (`GameplayStatics.GetPlayerPawn` 0)) :!pure true) (0.0 0.0 0.0) false "None")
  (`KismetSystemLibrary.Delay` 0.35)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key F true" null)
  (`KismetSystemLibrary.Delay` 0.3)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_ThirdPersonPlayerController_C Pawn" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key F true" null)
  (if (`KismetSystemLibrary.IsValid` best)
    (`Actor.K2_TeleportTo` (`GameplayStatics.GetPlayerPawn` 0) (+ (`self.K2_GetActorLocation` best) (0.0 -190.0 12.0)) (struct)))
  (`KismetSystemLibrary.Delay` 0.45)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_Population_C Caption" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key E true" null)
  (`KismetSystemLibrary.Delay` 0.22)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_Population_C Caption" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "getall BP_Pedestrian_C Talking" null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key E true" null))
'''

result = d.call_method("Write", (probe_path, source, ""))
canonical = result.get_editor_property("dsl")
open(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\TEMP_Horn.txt", "w", encoding="utf8").write(canonical)
b.compile_blueprint(a.load_asset(probe_path))
assert a.save_loaded_asset(a.load_asset(probe_path), False)
log("probe " + str(len(canonical)))

u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
if a.does_asset_exist("/Game/Developers/WalkerQA/Horn"):
    a.delete_asset("/Game/Developers/WalkerQA/Horn")
world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
actors.spawn_actor_from_class(a.load_blueprint_class(probe_path), u.Vector())
saved = u.EditorLoadingAndSavingUtils.save_map(world, "/Game/Developers/WalkerQA/Horn")
log("save_map " + str(saved))
assert saved
u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
log("restored prototype")
