"""Compute reload ammo transfer inside the completion branch so reserve is consumed."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
old = '''      (if (and (`self.Reloading`) (>= _returnvalue (`self.ReloadUntil`)))
        (set `self.Reloading` false)
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_2))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_2))'''
new = '''      (if (and (`self.Reloading`) (>= _returnvalue (`self.ReloadUntil`)))
        (set `self.Reloading` false)
        (bind _take (`KismetMathLibrary.Min` (- (`self.MagSize`) (`self.LoadedAmmo`)) (`self.ReserveAmmo`)))
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _take))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _take))'''
if old not in dsl:
    u.log("M7R reload block missing")
    u.log(dsl[dsl.find("Reloading"):dsl.find("Reloading") + 500] if "Reloading" in dsl else "no reloading")
else:
    dsl = dsl.replace(old, new, 1)
    bp = a.load_asset(path)
    d.call_method("Write", (path, dsl, ""))
    status = b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    live = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    u.log("M7R compile=" + str(status) + " take=" + str("_take" in live) + " reserve_sub=" + str("ReserveAmmo" in live))

fx_path = "/Game/Combat/BP_CombatFX"
fx = d.call_method("Read", (fx_path, "", False)).get_editor_property("dsl") or ""
if "(set `self.LifeLeft` 0.1)" in fx:
    fx = fx.replace("(set `self.LifeLeft` 0.1)", "(set `self.LifeLeft` 0.18)", 1)
    bp = a.load_asset(fx_path)
    d.call_method("Write", (fx_path, fx, ""))
    u.log("M7R fx compile=" + str(b.compile_blueprint(bp)))
    a.save_loaded_asset(bp, False)
else:
    u.log("M7R fx life already updated or missing")
