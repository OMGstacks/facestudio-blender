"""Run after tools/panel.py on FaceStudio-Hands.blend in background. Never saves."""
import bpy
import numpy as np
from channels import HAND_PROPS, SHAPES

scene = bpy.context.scene
rig = scene.objects['FaceRig']
bones = rig.pose.bones
keys = scene.objects['ICT.Head'].data.shape_keys
digits = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
contacts = ('Grip', 'Pull', 'Gather', 'Squish')
extra = {name + '.' + side for side in 'LR' for name in contacts}
assert len(set(SHAPES)) == 53 and len(HAND_PROPS) == 18
assert set(SHAPES) | extra <= set(keys.key_blocks.keys())
assert all(k in bones[b] for k, b in HAND_PROPS.items())
for side in 'LR':
    for digit in digits:
        for i in range(1, 4):
            bone = bones[f'{digit}.{i}.{side}']
            assert bone.bone.use_deform, bone.name


def check_drivers():
    for owner in (keys, rig):
        drivers = owner.animation_data.drivers
        assert len(drivers), owner.name
        for fc in drivers:
            assert not fc.mute and fc.is_valid and fc.driver.is_valid, fc.data_path


def vertices(side):
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = scene.objects['Hand.' + side].evaluated_get(graph).data
    coords = np.empty(3 * len(mesh.vertices), dtype=np.float32)
    mesh.vertices.foreach_get('co', coords)
    assert np.isfinite(coords).all()
    return coords.reshape(-1, 3)


def sample(frame):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    pose = rig.evaluated_get(graph).pose.bones
    shapes = keys.evaluated_get(graph).key_blocks
    check_drivers()
    values = {k: pose[b][k] for k, b in HAND_PROPS.items()}
    for side in 'LR':
        pinch, pull, press = (values[k + '_' + side] for k in ('handPinch', 'cheekPull', 'faceSquish'))
        for name, expected in zip(contacts, (pinch, pull, pinch * pull, press)):
            shape = shapes[name + '.' + side]
            assert abs(shape.value - expected) < 1e-4, (frame, shape.name, shape.value, expected)
    return values


assert bpy.ops.facestudio.create_take() == {'FINISHED'}
old = rig.animation_data.action
assert scene.frame_end >= 83
assert max(map(abs, sample(1).values())) < 1e-4
rest = {side: vertices(side) for side in 'LR'}
for channel, mid, peak in [('handRaise', 8, 15), ('handPinch', 17, 20),
                            ('cheekPull', 24, 29), ('faceSquish', 51, 56)]:
    partial, full = sample(mid), sample(peak)
    for side in 'LR':
        key = channel + '_' + side
        assert 0.01 < partial[key] < 0.99 and full[key] > 0.99, (key, partial[key], full[key])
        assert vertices(side)[:, 2].mean() > rest[side][:, 2].mean() + 1., (peak, side)
lowering = sample(76)
assert all(0.01 < lowering['handRaise_' + side] < 0.99 for side in 'LR')
assert max(map(abs, sample(scene.frame_end).values())) < 1e-4
assert all(np.allclose(vertices(side), rest[side], atol=1e-4) for side in 'LR')

# Exercise each curl on an open hand, measuring deformed mesh coordinates.
sample(15)
for side in 'LR':
    ctrl = bones['Hand.' + side]
    baseline = vertices(side)
    for digit in digits:
        key = 'curl' + digit + '_' + side
        ctrl[key] = .6
        rig.update_tag()
        bpy.context.view_layer.update()
        assert np.max(np.abs(vertices(side) - baseline)) > .001, key
        ctrl[key] = 0.
        rig.update_tag()
        bpy.context.view_layer.update()
    ctrl['curlIndex_' + side] = .4

# Switch mid-pull, with a manual curl offset left on each hand.
sample(30)
scene.studio_prompt = 'Blink, smile'
assert bpy.ops.facestudio.create_take() == {'FINISHED'}
assert old.use_fake_user and old != rig.animation_data.action
for frame in (1, scene.frame_end):
    assert max(map(abs, sample(frame).values())) < 1e-4
    assert all(np.allclose(vertices(side), rest[side], atol=1e-4) for side in 'LR')
print('PASS: 53 ICT targets, 8 cheek shapes, 18 props, 30 finger bones, 10 curl offsets, contact and reset')
