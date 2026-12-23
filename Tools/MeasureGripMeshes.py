"""Unreal editor: measure cross sections in imported weapon coordinates, cm."""
import unreal as u
from collections import defaultdict

for name in ("M1911","Revolver","Shotgun","Rifle"):
    mesh = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Meshes/SM_" + name)
    md = mesh.get_static_mesh_description(0)
    sections = defaultdict(list)
    width = 2 if name in ("M1911","Revolver") else 5
    for i in range(md.get_vertex_count()):
        v = u.VertexID()
        v.set_editor_property("id_value",i)
        if md.is_vertex_valid(v):
            pos = md.get_vertex_position(v)
            sections[int(pos.x//width)*width].append(pos)
    def bounds(pts):
        return tuple(round(v,1) for v in (min(p.y for p in pts),max(p.y for p in pts),min(p.z for p in pts),max(p.z for p in pts)))
    u.log("ARM7 bounds "+name+" "+str([(x,bounds(pts)) for x,pts in sorted(sections.items())]))
for family in ("Pistol","Rifle"):
    for clip in ("MF_{}_Idle_ADS","MM_{}_Fire","Walk/MF_{}_Walk_Fwd","Jog/MF_{}_Jog_Fwd"):
        asset = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/"+family+"/"+clip.format(family))
        pose = u.AnimPoseExtensions.get_anim_pose_at_time(asset,0.0,u.AnimPoseEvaluationOptions())
        u.log("ARM7 "+asset.get_name()+" "+str([tuple(round(n,2) for n in u.AnimPoseExtensions.get_bone_pose(pose,b,u.AnimPoseSpaces.WORLD).translation.to_tuple()) for b in ("hand_r","hand_l","lowerarm_l","upperarm_l")]))
