"""Run with Blender on the clean rig after tools/panel.py. Does not save changes."""
import bpy
import json
from pathlib import Path
from channels import SHAPES,HANDLES,AIM,ANGLES
s=bpy.context.scene
r=s.objects['FaceRig']
assert len(SHAPES)==53 and len(set(SHAPES))==53
assert s.camera and s.camera.name=='Portrait'
assert len([b for b in r.pose.bones if b.custom_shape])>=20
assert r.mode=='POSE'
assert all(o.parent_bone=='Head' for o in (s.objects['Eye.L'],s.objects['Eye.R']))
assert set(p.material_index for p in s.objects['Eye.L'].data.polygons)=={1,2,3}
assert len(set((b,i) for b,i,_ in HANDLES.values()))==len(HANDLES)
def set_control(name,v):
    if name in HANDLES:
        b,i,scale=HANDLES[name]
        r.pose.bones[b].location[i]=v*scale
    else:
        r.pose.bones['Face'][name]=v
    r.update_tag()
    bpy.context.view_layer.update()
for name in SHAPES:
    set_control(name,.75)
    d=bpy.context.evaluated_depsgraph_get()
    raw=s.objects['ICT.Head'].data.shape_keys.evaluated_get(d).key_blocks
    assert abs(raw[name].value-.75)<.001,(name,raw[name].value)
    assert all(abs(raw[k].value)<.001 for k in SHAPES if k!=name),name
    set_control(name,0.)
print('PASS   53 controls in isolation')
assert bpy.ops.facestudio.create_take()=={'FINISHED'}
old=r.animation_data.action
s.frame_set(44)
assert s.objects['ICT.Head'].data.shape_keys.key_blocks['eyeBlink_L'].value>.99
s.studio_prompt="Look right, blink, nod, grin, wink left on beat 6"
assert bpy.ops.facestudio.create_take()=={'FINISHED'}
assert old.use_fake_user and old!=r.animation_data.action
s.frame_set(73)
assert s.objects['ICT.Head'].data.shape_keys.key_blocks['eyeBlink_L'].value>.99
assert abs(r.pose.bones['Head'].rotation_euler.z)<1e-5
print('PASS   two consecutive prompt actions and beat timing',old.name,r.animation_data.action.name)
