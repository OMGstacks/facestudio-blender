"""Compare the saved take and the first cheek test in background Blender without saving."""
from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parent.parent

def positions(key):
    values = np.empty((len(key.data), 3), dtype=np.float32)
    key.data.foreach_get("co", values.ravel())
    return values

def measure(name, extreme):
    bpy.ops.wm.open_mainfile(filepath=str(root / 'examples' / (name + '.blend')))
    s = bpy.context.scene
    assert s.frame_start == 1 and s.frame_end == 120 and s.render.fps == 24
    r = s.objects['FaceRig']
    keys = s.objects['ICT.Head'].data.shape_keys
    assert bool(s.get('Elastic cheeks')) == extreme
    dims = (s.render.resolution_x, s.render.resolution_y)
    assert dims == (1080, 1440 if extreme else 1350)
    basis = positions(keys.key_blocks['Basis'])[:9409]
    displacements = []
    for shape in ['Pull', 'Squish']:
        for side in 'LR':
            v = positions(keys.key_blocks[shape+'.'+side])[:9409]
            displacements.append(float(np.abs(v[:,0] - basis[:,0]).max()))
    for t in [1, 25, 31, 35, 37, 41, 46, 52, 54, 64, 71, 76, 85, 89, 95, 106, 120]:
        s.frame_set(t)
        g = bpy.context.evaluated_depsgraph_get()
        b = r.evaluated_get(g).pose.bones
        for side in 'LR':
            ctrl = b['Hand.'+side]
            p, q, h, u = [ctrl[x+'_'+side] for x in ['cheekPull','faceSquish','handPinch','handRaise']]
            if t in (1, 120):
                assert p == q == h == u == 0
            assert p*q < .001
            if p > .01:
                assert h > .99
            if t in (37, 46):
                assert p > .93
            if t in (76, 85):
                assert q > .97
            for key, value in [('Pull', p), ('Squish', q), ('Grip', h)]:
                actual = keys.evaluated_get(g).key_blocks[key+'.'+side].value
                assert abs(actual-value) < .0001
            assert all(np.isfinite(b[n+'.'+side].matrix).all() for n in ('Wrist','Thumb.3','Index.3'))
        for obj in (keys, r):
            assert all(fc.is_valid and fc.driver.is_valid for fc in obj.animation_data.drivers)
    print(name, 'peak lateral displacement by shape, left then right', displacements)
    return np.array(displacements)

first = measure('CheekTest', False)
new = measure('CheekExtreme', True)
ratio = new / first
print('Horizontal travel ratio vs. first take', ratio)
assert min(ratio[:2]) > 2.2 and min(ratio[2:]) > 1.6
print('PASS stronger cheek poses, wrist drivers, grip, sequence and return to rest')
