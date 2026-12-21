"""Animate Catch the Light on the clean Light master. Frame 1 is zero seconds."""
import bpy
from mathutils import Vector
from camera_grab import curves
from light_rig import SOCKET, RADIUS
from light_wrist import WRIST, POLES, REST_L
from reach_rig import put
from screen_reach import move
import light_face
import take

# Frame, horizontal shift, lean, chest turn and the two shoulder lifts.
BODY = [
    (1, 0, 0, 0, 0, 0), (12, 0.04, -0.06, 1, 0.02, 0), (26, 0.13, 0.07, 2, 0.03, -0.07),
    (41, 0.21, 0.13, 4, 0.13, -0.06), (49, 0.22, 0.1, 3, 0.16, -0.07),
    (55, 0.21, 0.15, 3, -0.04, -0.13), (63, 0.21, 0.03, 2, 0.13, -0.03),
    (73, 0.19, 0.07, 2, 0.06, 0), (85, 0.14, 0.13, 4, 0.09, 0.02),
    (94, 0.16, 0.15, 4, 0.04, -0.02), (98, 0.19, -0.01, 3, 0.16, 0.04),
    (105, 0.19, 0.06, 3, 0.04, -0.02), (115, 0.23, 0.15, 3, 0.08, 0),
    (122, 0.21, -0.06, 2, 0.17, 0.07), (130, 0.2, 0.04, 4, 0.07, -0.04),
    (141, 0.18, 0.12, 4, 0.14, -0.01), (148, 0.18, 0.11, 3, 0.04, -0.04),
    (161, 0.12, 0.27, 5, 0.15, -0.04), (170, 0.09, 0.18, 4, 0.21, 0.09),
    (177, 0.08, 0.17, 4, 0.22, 0.1), (184, 0.06, 0.38, 5, 0.1, -0.03),
    (191, 0.05, 0.31, 4, 0.09, -0.04), (197, 0.05, -0.15, 1, 0.22, 0.13),
    (206, -0.04, 0.12, -2, 0.02, -0.02), (216, -0.1, 0.25, -4, -0.02, 0.08),
    (223, -0.04, 0.19, -1, 0.01, 0.04), (229, 0, 0.14, 0, 0.01, 0.01),
    (240, 0, 0.14, 0, 0.01, 0.01),
]

# Each entry is a (frame, value) pair on Light Console.
# Keep the palm lock through frame 181 even though the fingers open at 145.
TRACKS = {
    'eyeTrack': [
        (1, 0), (4, 0), (8, 0.54), (16, 0.64), (24, 0.57), (36, 0.56), (48, 0.6), (57, 0.49),
        (63, 0.58), (78, 0.53), (83, 0), (90, 0), (94, 0.56), (116, 0.56), (124, 0.5),
        (131, 0.48), (135, 0), (144, 0), (148, 0.58), (161, 0.46), (169, 0.33), (174, 0.07),
        (181, 0.07), (188, 0.32), (192, 0), (240, 0),
    ],
    'headTrack': [
        (1, 0), (9, 0), (17, 0.18), (34, 0.2), (53, 0.26), (76, 0.24), (86, 0), (90, 0),
        (99, 0.24), (125, 0.18), (138, 0), (144, 0), (153, 0.24), (166, 0.14), (173, 0),
        (240, 0),
    ],
    'catch': [
        (1, 0), (48, 0), (49, 1), (181, 1), (182, 0), (240, 0),
    ],
    'pressure': [
        (1, 0), (34, 0), (48, 0), (49, 0.04), (55, 0.56), (63, 0.14), (71, 0.33), (80, 0.32),
        (90, 0.17), (94, 0.47), (97, 0.98), (100, 0.96), (108, 0.13), (115, 0.12), (121, 1),
        (125, 0.96), (133, 0.67), (139, 0.59), (145, 0), (240, 0),
    ],
    'spectrum': [
        (1, 0), (95, 0), (97, 1), (119, 1), (121, 2), (187, 2), (193, 0), (240, 0),
    ],
    'wash': [
        (1, 0), (9, 0.18), (27, 0.34), (45, 0.42), (49, 0.91), (59, 0.66), (73, 0.78),
        (87, 0.58), (94, 0.59), (97, 1), (110, 0.81), (119, 0.78), (121, 1), (137, 0.79),
        (145, 0.94), (164, 0.64), (180, 0.68), (190, 0.89), (194, 0), (240, 0),
    ],
    'glow': [
        (1, 0.62), (18, 0.95), (42, 0.94), (49, 1.26), (55, 0.82), (73, 1.15), (81, 0.87),
        (92, 0.78), (97, 1.46), (104, 0.85), (116, 0.81), (121, 1.58), (133, 0.91),
        (145, 1.16), (157, 0.97), (169, 0.65), (181, 0.8), (190, 1.63), (194, 1.7), (195, 0),
        (240, 0),
    ],
    'pulse': [
        (1, 0), (12, 0.32), (24, 0), (46, 0), (49, 0.86), (56, 0), (69, 0), (73, 0.42),
        (79, 0), (94, 0), (97, 1), (104, 0), (118, 0), (121, 1), (129, 0), (142, 0),
        (145, 0.55), (153, 0), (180, 0), (183, 0.43), (190, 0), (240, 0),
    ],
    'flare': [
        (1, 0), (189, 0), (192, 0.64), (193, 1), (194, 0.91), (196, 0.45), (200, 0), (240, 0),
    ],
}


# Keep the thumb in silhouette as the hand enters and leaves the shot.
# Frame, fan trim, curl trim.
THUMB = [(1, 0., 0.), (29, 0., 0.), (35, -.30, .13), (41, -.18, .08),
         (47, 0., 0.), (188, 0., 0.), (196, -.15, .06), (204, -.44, .14),
         (212, 0., 0.), (240, 0., 0.)]


def animate_body(rig):
    bones = rig.pose.bones
    for f, x, lean, turn, rise, other in BODY:
        move(bones['Spine'], f, (x, -.49*lean, -.17*abs(lean)), (6.4*lean, 0, .38*turn))
        move(bones['Chest'], f, (0, -.04*lean, 0), (1.2*lean, -.09*turn, .62*turn))
        move(bones['Lift.R'], f, (.011*turn, -.016*turn, rise))
        move(bones['Lift.L'], f, (0, 0, other))
    for f, xyz, angles, spread in WRIST:
        put(rig, 'R', xyz, angles, spread=spread, frame=f)
    for f, x, lean, turn, rise, other in BODY:
        put(rig, 'L', (1.74+x, -1.10-lean, -5.72+other), REST_L, bend=.14, frame=f)
    pole = bones['Bend.R']
    for f, xyz in POLES:
        move(pole, f, Vector(xyz) - pole.bone.head_local)
    wrist = bones['Reach.R']
    for f, fan, curl in THUMB:
        for key, value in (('fanThumb', fan), ('bendThumb', curl)):
            wrist[key] = value
            wrist.keyframe_insert(data_path=f'["{key}"]', frame=f, group=wrist.name)
    bones['Face']['lensFollow'] = 1.
    curves(rig)


def flight_path(land, launch):
    """Float into frame, fall to the palm and leave on the breath."""
    flight = [(1, (-2.16, -1.52, .67)), (8, (-1.29, -1.57, .64)), (17, (-.63, -1.62, .91)),
              (27, (-1.27, -1.62, .42)), (35, (-1.16, -1.78, .51))]
    top = Vector(flight[-1][1])
    for f in range(36, 50):
        t = (f - 35) / 14
        pt = top.lerp(land, t)
        pt.z += 1.53*t*(1-t)
        flight.append((f, tuple(pt)))
    # The socket holds the orb between these handoffs. Match both ends in world space.
    flight.append((181, tuple(launch)))
    for f in range(182, 195):
        t = (f - 181) / 12
        pt = launch.lerp(Vector((0, -5.88, .33)), .58*t + .42*t*t)
        pt.z += .59*t*(1-t)
        flight.append((f, tuple(pt)))
    flight.extend([(195, (0, -6.75, .5)), (240, (0, -6.75, .5))])
    return flight


def animate(scene, rig, name):
    ctrl = scene.objects['Light Console']
    orb = scene.objects['Light path']
    socket = scene.objects['Light socket.R']
    face = light_face.shot()
    take.bake(scene, rig, face, name)
    animate_body(rig)
    for channel, keys in TRACKS.items():
        for f, value in keys:
            ctrl[channel] = float(value)
            ctrl.keyframe_insert(data_path=f'["{channel}"]', frame=f, group='Light')
    curves(ctrl)

    def position_at(frame):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        return socket.matrix_world.translation.copy()

    flight = flight_path(position_at(49), position_at(181))
    for f, pt in flight:
        orb.location = pt
        orb.keyframe_insert(data_path='location', frame=f, group='Flight')
    curves(orb)
    for curve in orb.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            if key.co[0] >= 35:
                key.interpolation = 'LINEAR'
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return dict(face=face, body=BODY, right=WRIST, poles=POLES, thumb=THUMB, left_rest=REST_L,
                console=TRACKS, flight=flight, socket=SOCKET, radius=RADIUS)
