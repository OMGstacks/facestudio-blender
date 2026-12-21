"""Background checks for the bundled Face Dance example, neutral master and panel."""
import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from channels import ROOT, DANCE_PROPS

bpy.ops.wm.open_mainfile(filepath=str(ROOT/'examples'/'FaceDance.blend'))
s=bpy.context.scene
rig=s.objects['FaceRig']
assert s.get('Tempo')==120 and s.frame_end==192 and s.render.fps==24
assert [m.frame for m in s.timeline_markers]==list(range(1,193,12))
seq=s.sequence_editor
track=next(iter(seq.strips if hasattr(seq,'strips') else seq.sequences))
assert track.frame_start==1 and track.frame_final_duration==192 and track.sound.packed_file
assert track.sound.packed_file.size>1500000
assert len(rig.animation_data.action.fcurves)>=40
owners=[rig,s.objects['ICT.Head'].data.shape_keys, s.objects['Tongue'].data.shape_keys,
        s.objects['Backdrop'].data.materials[0].node_tree,
        s.objects['Eye.L'],s.objects['Eye.R'],s.objects['04   Kicker'].data,s.objects['03   Edge'].data]
for n in (1,13,25,37,49,61,73,85,97,109,121,133,145,157,169,181,192):
    s.frame_set(n)
    g=bpy.context.evaluated_depsgraph_get()
    head=owners[1].evaluated_get(g).key_blocks
    tongue=owners[2].evaluated_get(g).key_blocks
    props=rig.evaluated_get(g).pose.bones['Face']
    for o in owners:
        assert all(fc.driver.is_valid and fc.is_valid for fc in o.animation_data.drivers),o.name
    if n in [1,192]:
        assert all(abs(props[k])<1e-5 for k in DANCE_PROPS)
        assert all(abs(k.value)<1e-5 for k in list(head)[1:] if k.name!='Portrait crop')
    if n==37:assert head['eyeBlink_L'].value>.97
    if n==49:assert all(head['Hollow.'+d].value>.96 for d in 'LR')
    if n in [73,85]:assert tongue['Reach'].value>.96
    if n==109:assert props['eyeRoll']>.90
    if n==133:assert head['Kiss'].value>.96
    if n in [145,157]:assert head['jawOpen'].value>.98 and head['Shrug.R'].value>.8
for obj in [s.objects['04   Kicker'].data,s.objects['03   Edge'].data]:
    assert {pt.co.x for pt in obj.animation_data.action.fcurves[0].keyframe_points}.issuperset(range(1,194,12))
    for c in obj.animation_data.action.fcurves:
        assert abs(c.evaluate(193)-c.evaluate(1))<1e-6
print('PASS: packed 8s WAV, all 16 markers and light cues, jaw, shoulder, tongue, pucker, eye roll, neutral endpoints')
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'FaceStudio-Dance.blend'))
import panel
panel.register()
s=bpy.context.scene
rig=s.objects['FaceRig']
assert s.studio_tempo==120
s.studio_prompt="Fish face, blow a raspberry, roll eyes, kiss, shrug left, scream"
assert bpy.ops.facestudio.create_take()=={'FINISHED'}
s.frame_set(8)
assert rig.pose.bones['Face']['cheekSuck_R']>.99
s.studio_prompt="Blink, nod, smile"
assert bpy.ops.facestudio.create_take()=={'FINISHED'}
s.frame_set(8)
assert all(abs(rig.pose.bones['Face'][k])<1e-6 for k in DANCE_PROPS)
print('PASS: new prompt actions and reset. No files saved.')
