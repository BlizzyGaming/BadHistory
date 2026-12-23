"""Import licensed weapon meshes, PBR textures, materials, attenuation, and firearm audio."""
import unreal as u
from pathlib import Path

ROOT = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads")
AUDIO = ROOT / "sfx_ready"
a = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
ed = u.MaterialEditingLibrary


def log(msg):
    u.log("M7I " + str(msg))


def ensure_folder(path):
    if not a.does_directory_exist(path):
        a.make_directory(path)


def import_file(src, dest_path, dest_name):
    ensure_folder(dest_path)
    task = u.AssetImportTask()
    task.filename = str(src)
    task.destination_path = dest_path
    task.destination_name = dest_name
    task.replace_existing = True
    task.automated = True
    task.save = True
    tools.import_asset_tasks([task])
    asset_path = dest_path + "/" + dest_name
    asset = a.load_asset(asset_path)
    log("import " + dest_name + " ok=" + str(bool(asset)))
    return asset


def import_texture(src, dest_name, srgb=True, normal=False):
    tex = import_file(src, "/Game/Combat/Weapons/Textures", dest_name)
    if tex:
        try:
            tex.set_editor_property("srgb", srgb)
        except Exception:
            pass
        if normal:
            try:
                tex.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_NORMALMAP)
            except Exception:
                pass
        a.save_loaded_asset(tex, False)
    return tex


def make_pbr(name, albedo, normal, rough, metal, ao=None):
    folder = "/Game/Combat/Weapons/Materials"
    ensure_folder(folder)
    path = folder + "/" + name
    if a.does_asset_exist(path):
        mat = a.load_asset(path)
    else:
        mat = tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    # Recreate a simple PBR graph each run so imported textures stay wired.
    try:
        ed.delete_all_material_expressions(mat)
    except Exception:
        pass
    uv = ed.create_material_expression(mat, u.MaterialExpressionTextureCoordinate, -600, 0)
    if albedo:
        node = ed.create_material_expression(mat, u.MaterialExpressionTextureSample, -350, -180)
        node.set_editor_property("texture", albedo)
        ed.connect_material_expressions(uv, "", node, "UVs")
        ed.connect_material_property(node, "RGB", u.MaterialProperty.MP_BASE_COLOR)
    if normal:
        node = ed.create_material_expression(mat, u.MaterialExpressionTextureSample, -350, 40)
        node.set_editor_property("texture", normal)
        try:
            node.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        except Exception:
            pass
        ed.connect_material_expressions(uv, "", node, "UVs")
        ed.connect_material_property(node, "RGB", u.MaterialProperty.MP_NORMAL)
    if rough:
        node = ed.create_material_expression(mat, u.MaterialExpressionTextureSample, -350, 240)
        node.set_editor_property("texture", rough)
        try:
            node.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        except Exception:
            pass
        ed.connect_material_expressions(uv, "", node, "UVs")
        ed.connect_material_property(node, "R", u.MaterialProperty.MP_ROUGHNESS)
    if metal:
        node = ed.create_material_expression(mat, u.MaterialExpressionTextureSample, -350, 440)
        node.set_editor_property("texture", metal)
        try:
            node.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        except Exception:
            pass
        ed.connect_material_expressions(uv, "", node, "UVs")
        ed.connect_material_property(node, "R", u.MaterialProperty.MP_METALLIC)
    if ao:
        node = ed.create_material_expression(mat, u.MaterialExpressionTextureSample, -350, 640)
        node.set_editor_property("texture", ao)
        try:
            node.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        except Exception:
            pass
        ed.connect_material_expressions(uv, "", node, "UVs")
        ed.connect_material_property(node, "R", u.MaterialProperty.MP_AMBIENT_OCCLUSION)
    ed.recompile_material(mat)
    a.save_loaded_asset(mat, False)
    log("material " + name)
    return mat


def make_solid(name, color, roughness, metallic):
    folder = "/Game/Combat/Weapons/Materials"
    ensure_folder(folder)
    path = folder + "/" + name
    if a.does_asset_exist(path):
        mat = a.load_asset(path)
    else:
        mat = tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    try:
        ed.delete_all_material_expressions(mat)
    except Exception:
        pass
    col = ed.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -300, 0)
    col.set_editor_property("constant", u.LinearColor(color[0], color[1], color[2], 1.0))
    ed.connect_material_property(col, "", u.MaterialProperty.MP_BASE_COLOR)
    r = ed.create_material_expression(mat, u.MaterialExpressionConstant, -300, 140)
    r.set_editor_property("r", roughness)
    ed.connect_material_property(r, "", u.MaterialProperty.MP_ROUGHNESS)
    m = ed.create_material_expression(mat, u.MaterialExpressionConstant, -300, 240)
    m.set_editor_property("r", metallic)
    ed.connect_material_property(m, "", u.MaterialProperty.MP_METALLIC)
    ed.recompile_material(mat)
    a.save_loaded_asset(mat, False)
    log("solid " + name)
    return mat


def assign_mesh_material(mesh, mat):
    if not mesh or not mat:
        return
    try:
        mesh.set_material(0, mat)
    except Exception:
        try:
            mats = mesh.get_editor_property("static_materials")
            if mats:
                mats[0].set_editor_property("material_interface", mat)
                mesh.set_editor_property("static_materials", mats)
        except Exception as exc:
            log("assign fail " + str(exc))
    a.save_loaded_asset(mesh, False)


def make_attenuation():
    folder = "/Game/Combat/Audio"
    ensure_folder(folder)
    path = folder + "/SA_Weapon"
    if a.does_asset_exist(path):
        att = a.load_asset(path)
    else:
        factory = u.SoundAttenuationFactory()
        att = tools.create_asset("SA_Weapon", folder, u.SoundAttenuation, factory)
    settings = att.get_editor_property("attenuations")
    try:
        settings.set_editor_property("attenuate", True)
        settings.set_editor_property("spatialize", True)
        settings.set_editor_property("attenuation_shape", u.AttenuationShape.SPHERE)
        settings.set_editor_property("falloff_distance", 4200.0)
        settings.set_editor_property("attenuation_shape_extents", u.Vector(280.0, 0.0, 0.0))
        settings.set_editor_property("d_b_attenuation_at_max", -48.0)
    except Exception as exc:
        log("atten set fail " + str(exc))
    try:
        att.set_editor_property("attenuations", settings)
    except Exception:
        pass
    a.save_loaded_asset(att, False)
    log("attenuation " + str(bool(att)))
    return att


ensure_folder("/Game/Combat/Weapons")
ensure_folder("/Game/Combat/Weapons/Meshes")
ensure_folder("/Game/Combat/Weapons/Textures")
ensure_folder("/Game/Combat/Weapons/Materials")
ensure_folder("/Game/Combat/Audio")

# Pistol
p_alb = import_texture(ROOT / "pistol/Textures/Pistol_1/Pistol_1_Albedo.png", "T_M1911_Albedo", True, False)
p_n = import_texture(ROOT / "pistol/Textures/Pistol_1/Pistol_1_Normal.png", "T_M1911_Normal", False, True)
p_r = import_texture(ROOT / "pistol/Textures/Pistol_1/Pistol_1_Roughness.png", "T_M1911_Roughness", False, False)
p_m = import_texture(ROOT / "pistol/Textures/Pistol_1/Pistol_1_Metalness.png", "T_M1911_Metalness", False, False)
p_ao = import_texture(ROOT / "pistol/Textures/Pistol_1/Pistol_1_AO.png", "T_M1911_AO", False, False)
mi_pistol = make_pbr("M_M1911", p_alb, p_n, p_r, p_m, p_ao)
sm_pistol = import_file(ROOT / "pistol/FBX/Pistol_Frame.fbx", "/Game/Combat/Weapons/Meshes", "SM_M1911")
assign_mesh_material(sm_pistol, mi_pistol)

# Revolver
r_alb = import_texture(ROOT / "revolver/Textures/Revolver_1/Revolver_1_Albedo.png", "T_Revolver_Albedo", True, False)
r_n = import_texture(ROOT / "revolver/Textures/Revolver_1/Revolver_1_Normal.png", "T_Revolver_Normal", False, True)
r_r = import_texture(ROOT / "revolver/Textures/Revolver_1/Revolver_1_Roughness.png", "T_Revolver_Roughness", False, False)
r_m = import_texture(ROOT / "revolver/Textures/Revolver_1/Revolver_1_Metalness.png", "T_Revolver_Metalness", False, False)
r_ao = import_texture(ROOT / "revolver/Textures/Revolver_1/Revolver_1_AO.png", "T_Revolver_AO", False, False)
mi_rev = make_pbr("M_Revolver", r_alb, r_n, r_r, r_m, r_ao)
sm_rev = import_file(ROOT / "revolver/FBX/Revolver.fbx", "/Game/Combat/Weapons/Meshes", "SM_Revolver")
assign_mesh_material(sm_rev, mi_rev)

# Rifle
k_alb = import_texture(ROOT / "ak/Textures/AK_1/AK_1_Albedo.png", "T_Rifle_Albedo", True, False)
k_n = import_texture(ROOT / "ak/Textures/AK_1/AK_1_Normal.png", "T_Rifle_Normal", False, True)
k_r = import_texture(ROOT / "ak/Textures/AK_1/AK_1_Roughness.png", "T_Rifle_Roughness", False, False)
k_m = import_texture(ROOT / "ak/Textures/AK_1/AK_1_Metalness.png", "T_Rifle_Metalness", False, False)
k_ao = import_texture(ROOT / "ak/Textures/AK_1/AK_1_AO.png", "T_Rifle_AO", False, False)
mi_rifle = make_pbr("M_Rifle", k_alb, k_n, k_r, k_m, k_ao)
sm_rifle = import_file(ROOT / "ak/FBX/AK.fbx", "/Game/Combat/Weapons/Meshes", "SM_Rifle")
assign_mesh_material(sm_rifle, mi_rifle)

# Shotgun
shot_fbx = ROOT / "shotgun870/SM_Shotgun_870.fbx"
mi_metal = make_solid("M_ShotgunMetal", (0.08, 0.08, 0.085), 0.32, 0.92)
mi_wood = make_solid("M_ShotgunWood", (0.28, 0.14, 0.06), 0.62, 0.02)
if shot_fbx.exists():
    sm_shot = import_file(shot_fbx, "/Game/Combat/Weapons/Meshes", "SM_Shotgun")
    assign_mesh_material(sm_shot, mi_metal)
    try:
        mats = sm_shot.get_editor_property("static_materials")
        log("shotgun slots=" + str(len(mats) if mats else 0))
        if mats:
            for i, slot in enumerate(mats):
                slot_name = ""
                try:
                    slot_name = str(slot.get_editor_property("material_slot_name")).lower()
                except Exception:
                    slot_name = ""
                chosen = mi_wood if ("wood" in slot_name or i == 1) else mi_metal
                slot.set_editor_property("material_interface", chosen)
                log("shotgun slot " + str(i) + " " + slot_name)
            sm_shot.set_editor_property("static_materials", mats)
            a.save_loaded_asset(sm_shot, False)
    except Exception as exc:
        log("shotgun slots fail " + str(exc))
else:
    log("shotgun fbx missing")

make_attenuation()

for wav in sorted(AUDIO.glob("*.wav")):
    import_file(wav, "/Game/Combat/Audio", wav.stem)

for mesh_path in [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
]:
    mesh = a.load_asset(mesh_path)
    if not mesh:
        log("missing mesh " + mesh_path)
        continue
    try:
        bounds = mesh.get_bounds()
        log(mesh_path + " origin=" + str(bounds.origin) + " extent=" + str(bounds.box_extent))
    except Exception as exc:
        log(mesh_path + " bounds fail " + str(exc))

log("import complete")
