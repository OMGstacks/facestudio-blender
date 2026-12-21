"""Color choreography for FaceStudio's four-bar, 120 BPM portrait loop.

Call setup(scene) once on a fresh portrait rig. The FaceRig object's
stageIntensity slider blends between neutral illumination and stage color.
Edit the two area lights' color curves and the Backdrop shader's two RGB
nodes to change individual cues. No frame handlers or external data.
"""
from mathutils import Vector


# Linear RGB, deliberately saturated for the AgX portrait view transform.
CYAN = (.015, .77, 1.)
PINK = (1., .025, .32)
BLUE = (.055, .19, 1.)
GOLD = (1., .39, .085)
VIOLET = (.39, .045, 1.)
ICE = (.065, 1., .69)
ROSE = (1., .065, .11)

# Screen left, screen right, relative accents. The camera and the facial
# softbox stay still. A wash on one side leads the other from beat to beat.
CUES = (
    (CYAN, VIOLET, 1., .77), (BLUE, PINK, .76, 1.),       # brows
    (PINK, CYAN, .93, .81), (VIOLET, ICE, .74, 1.),       # nod, wink
    (CYAN, BLUE, 1., .94), (ICE, VIOLET, .78, 1.),        # fish face
    (GOLD, PINK, .99, .89), (ROSE, VIOLET, .86, 1.),      # raspberry
    (VIOLET, CYAN, .98, .79), (BLUE, ICE, .82, .88),      # eye roll
    (PINK, GOLD, 1., .75), (VIOLET, PINK, .80, 1.),       # kiss
    (ROSE, BLUE, 1., 1.), (GOLD, VIOLET, 1., .92),        # scream
    (VIOLET, BLUE, .71, .72), (CYAN, VIOLET, .72, .68),   # reset
)


def _intensity(owner, path, rig, factor):
    """One rig-level fader, leaving its pose action untouched."""
    drv = owner.driver_add(path).driver
    drv.type = 'SCRIPTED'
    var = drv.variables.new()
    var.name = 'wash'
    var.type = 'SINGLE_PROP'
    var.targets[0].id = rig
    var.targets[0].data_path = '["stageIntensity"]'
    drv.expression = f'{factor} * wash'


def _animate(target, attribute, side, gain, alpha=False):
    # One extra beat on either side gives the first beat the same Bezier
    # neighbors as its copy at 193. Render only 1..192 for the final loop.
    for beat in range(-1, 17):
        cue = CUES[beat % len(CUES)]
        rgb = cue[side]
        accent = cue[side + 2] * gain
        for offset, value in ((0, 1.), (5, .76), (7, .73)):
            color = tuple(v * accent * value for v in rgb)
            setattr(target, attribute, color + (1.,) if alpha else color)
            target.keyframe_insert(data_path=attribute, frame=1 + 12*beat + offset)


def _curves(owner, title):
    action = owner.animation_data.action
    action.name = 'FaceDance  /  ' + title
    for curve in action.fcurves:
        for pt in curve.keyframe_points:
            pt.interpolation = 'BEZIER'
            pt.handle_left_type = pt.handle_right_type = 'AUTO_CLAMPED'
        curve.update()


def _backdrop(scene, rig):
    # The original backdrop is camera-only, so the gradients cannot spill
    # onto the teeth, sockets or skin. Preserve its base radial falloff.
    backdrop = scene.objects['Backdrop']
    tree = backdrop.data.materials[0].node_tree
    nodes = tree.nodes
    link = tree.links.new
    tex = next(n for n in nodes if n.type == 'TEX_COORD')
    base = next(n for n in nodes if n.type == 'VALTORGB')
    emission = next(n for n in nodes if n.type == 'EMISSION')
    output = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
    for stop, tint in zip(base.color_ramp.elements, (
            (.034, .045, .076, 1.), (.008, .011, .026, 1.), (.004, .005, .013, 1.))):
        stop.color = tint
    tex.location = (-1150, 0)

    def node(kind, x, y, title):
        n = nodes.new(kind)
        n.location = (x, y)
        n.label = title
        return n

    colors = []
    for side, (name, x, z, y) in enumerate((
            ('Left', -1.44, .18, 550), ('Right', 1.35, -.56, -400))):
        distance = node('ShaderNodeVectorMath', -900, y, name + ' pool')
        distance.operation = 'DISTANCE'
        distance.inputs[1].default_value = (x - backdrop.location.x, 0., z - backdrop.location.z)
        link(tex.outputs['Object'], distance.inputs[0])
        scale = node('ShaderNodeMath', -680, y, 'Falloff radius')
        scale.operation = 'DIVIDE'
        scale.inputs[1].default_value = 3.45
        link(distance.outputs['Value'], scale.inputs[0])
        fade = node('ShaderNodeValToRGB', -465, y, 'Soft falloff')
        fade.color_ramp.interpolation = 'EASE'
        fade.color_ramp.elements[0].color = (1., 1., 1., 1.)
        fade.color_ramp.elements[1].color = (0., 0., 0., 1.)
        link(scale.outputs[0], fade.inputs[0])
        hue = node('ShaderNodeRGB', -450, y-230, name + ' color cues')
        _animate(hue.outputs[0], 'default_value', side, .64, alpha=True)
        tint = node('ShaderNodeMixRGB', -110, y, name + ' wash')
        tint.blend_type = 'MULTIPLY'
        tint.inputs[0].default_value = 1.
        link(fade.outputs[0], tint.inputs[1])
        link(hue.outputs[0], tint.inputs[2])
        colors.append(tint.outputs[0])

    combine = node('ShaderNodeMixRGB', 110, 300, 'Two pools')
    combine.blend_type = 'ADD'
    combine.inputs[0].default_value = 1.
    link(colors[0], combine.inputs[1])
    link(colors[1], combine.inputs[2])
    stage = node('ShaderNodeMixRGB', 350, 80, 'Stage intensity')
    stage.blend_type = 'ADD'
    _intensity(stage.inputs[0], 'default_value', rig, .64)
    link(base.outputs[0], stage.inputs[1])
    link(combine.outputs[0], stage.inputs[2])
    emission.location = (590, 80)
    output.location = (810, 80)
    link(stage.outputs[0], emission.inputs[0])
    _curves(tree, 'Backdrop')


def setup(scene):
    """Install the stage on a standard FaceStudio portrait, once per scene."""
    rig = scene.objects['FaceRig']
    if 'stageIntensity' in rig:
        return
    rig['stageIntensity'] = 1.
    rig.id_properties_ui('stageIntensity').update(
        min=0., max=1.5, default=1.,
        description='Strength of both colored rim lights and the background washes')
    # Use a fixed neutral light bed to keep eyes, mouth and skin readable.
    scene.objects['01   Softbox'].data.energy = 435
    scene.objects['02   Bounce'].data.energy = 166
    for side, (name, loc, size, watts) in enumerate((
            ('04   Kicker', (-2.85, .8, .4), 2.55, 495.),
            ('03   Edge', (2.65, .85, 2.2), 2.30, 725.))):
        lamp = scene.objects[name]
        lamp.location = loc
        lamp.rotation_euler = (Vector((0., -.4, .12)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
        lamp.data.size = size
        _intensity(lamp.data, 'energy', rig, watts)
        _animate(lamp.data, 'color', side, 1.)
        _curves(lamp.data, name)
    _backdrop(scene, rig)
    rig.update_tag()
    scene.frame_set(scene.frame_current)
