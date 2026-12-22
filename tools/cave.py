"""Build the clean Glow Cave master or animate a copy through perform.py."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from channels import ROOT
from camera_grab import add, curves
from reach_rig import prop
from light_rig import link
from cave_check import seat_feet
import cave_arm
import cave_set
import cave_wings
import take


def face():
    keys={}
    def key(names,rows,both=False):
        for f,*v in rows:
            assert len(v)==len(names.split())
            for k,x in zip(names.split(),v):
                for side in (['L','R'] if both else ['']):
                    keys.setdefault(f,{})[k+('_'+side if side else '')]=x[int(side=='R')] if isinstance(x,tuple) else x
    key('yaw pitch roll',[
        (1, 2, -8, 3), (21, 0, -2, 1), (36, -1, 1, 0), (51, -1, 1, 0), (61, -21, 6, -3),
        (70, -25, -1, -4), (80, -20, -11, 1), (94, -12, -17, 4), (104, -13, -21, 1),
        (115, -15, -18, 0), (125, -16, -17, 0), (147, -19, -8, -5), (170, -17, -6, -7),
        (190, -18, -7, -6), (196, -18, -7, -6), (205, -19, 6, 0), (214, -4, 14, 2),
        (223, 17, 11, 4), (229, 22, 13, 6), (240, 22, 13, 6),
    ])
    key('lookX lookY',[
        (1, 0, -0.1), (47, 0, 0), (51, -0.68, 0.1), (58, -0.45, 0.29), (70, -0.33, -0.32),
        (85, -0.11, -0.58), (100, -0.12, -0.65), (120, -0.17, -0.59), (145, -0.19, -0.25),
        (192, -0.21, -0.21), (199, -0.24, 0.52), (206, 0.04, 0.6), (216, 0.62, 0.33),
        (227, 0.48, 0.37), (240, 0.48, 0.37),
    ])
    key('jawOpen mouthFunnel',[
        (1, 0.04, 0.015), (33, 0.07, 0.05), (48, 0.04, 0.04), (61, 0.21, 0.13), (76, 0.14, 0.14),
        (94, 0.05, 0.18), (102, 0.19, 0.14), (116, 0.095, 0.04), (145, 0.075, 0),
        (161, 0.035, 0), (188, 0.035, 0), (201, 0.27, 0.11), (211, 0.32, 0.16),
        (221, 0.22, 0.04), (229, 0.16, 0), (240, 0.16, 0),
    ])
    key('eyeBlink',[
        (1, 0.66), (12, 0), (31, 0), (34, 1), (38, 0), (109, 0), (112, 1), (115, 0), (171, 0),
        (173, 0.92), (177, 0), (240, 0),
    ],True)
    key('eyeWide cheekSquint mouthSmile browInnerUp browOuterUp',[
       (1,0,0,.035,.12,.14),(24,.13,.03,.11,.23,.14),(48,.08,.03,.06,.19,.1),
       (53,.59,.02,.04,.61,(.43,.72)),(70,.22,.08,.17,.22,(.23,.44)),(89,.11,.11,.19,.27,.19),
       (98,.45,.05,.21,.49,.47),(110,.2,.12,(.46,.37),.28,.26),(135,.17,.23,.57,.32,.19),
       (152,.16,.39,(.86,.72),.12,.12),(175,.02,.42,.88,.05,.06),(191,.1,.32,.82,.12,.14),
       (200,.53,.04,.29,.58,.58),(211,.49,.08,.24,.61,.4),(222,.31,.24,.59,.39,.31),
       (229,.23,.35,.81,.26,.32),(240,.23,.35,.81,.26,.32)],True)
    cues='Awake Air Breathe Blink Glimmer Notice Flutter Offer Perch Rebound Lift Float Close Smile Blink Wait Release Arc Crystals Hold'.split()
    return dict(prompt='A blue butterfly finds my finger. I lift it close. The crystals answer as it flies away.',
      fps=24,bpm=120,duration=10,keys=[dict(t=(f-1)/24,v=keys[f]) for f in sorted(keys)],
      markers=[dict(t=i/2,label=f'{i+1:02}  {x}') for i,x in enumerate(cues)])

def create(s):
    c=add(s,'Glow Cave',(2.27,0,.5),None,'CIRCLE',.24)
    for k,v,desc in [('fold',.13,'Close both pairs of wings'),('shine',.6,'Blue light from the butterfly'),('perch',0,'Stick to the right index bone tip'),('ripple',0,'Reveal the crystal veins'),('lift',.32,'Soft portrait fill'),('breath',.1,'Lift the chest')]:
        prop(c,k,v,0.,1.,desc)
    for ob in s.objects:
        if ob.name.startswith(('Studio practical','Backdrop','Lumen')):
            ob.hide_render=True;ob.hide_set(True)
    s.camera.data.lens=35
    s.view_settings.driver_remove('exposure');s.view_settings.exposure=-.25
    for name,rgb,value in [('01   Softbox',(1,.66,.48),'45+365*b+86*r'),('02   Bounce',(.33,.5,1),'36+102*b+77*r'),('03   Edge',(.045,.58,1),'151+201*b+327*r'),('04   Kicker',(.68,.24,1),'110+149*b+311*r'),('05   Eye light',(.85,.94,1),'10+15*b'),('Moving light',(.035,.72,1.),'g*13')]:
        d=s.objects[name].data;d.animation_data_clear();d.color=rgb
        link(d.driver_add('energy'),c,value,b='lift',r='ripple',g='shine')
    r=s.objects['FaceRig'];r.pose.bones['Face']['lensFollow']=1.
    link(r.pose.bones['Chest'].driver_add('location',2),c,'.049*v',v='breath')
    root=s.objects['Light path'];root.empty_display_size=.043
    s.objects['Moving light'].location=(0,0,.24)
    cave_wings.morpho(s,c,root)
    cave_set.stage(s,c)
    s['Rig version']='FaceStudio 08 • Glow Cave';s['Tempo']=120;s.frame_end=240
    s.render.use_sequencer=False
    bpy.data.texts.new('08 • Glow Cave').write("""Select Glow Cave and open Object Properties > Custom Properties.
Use fold for wing angle, shine for moving light, lift for the portrait light, ripple for the rock reveal.
The Light path object carries the butterfly. Perch 1 binds the flight to Grip.Index.3.R.
Light Console > eyeTrack blends the gaze with the flight path. Camera Grip controls the push.
F49 first glimmer, 97 perch, 101 give, 145 lift, 193 release, 229 sustained chord.
Use F12 to see the emission, lighting and eyes.""")
    s.frame_set(1);bpy.context.view_layer.update()
    return c

def animate(s, r, name):
    c = s.objects['Glow Cave']
    plan = face()
    take.bake(s, r, plan, name)
    arm = cave_arm.pose(s, r)
    flight = cave_wings.flight(s, c, s.objects['Light path'])
    controls = {}

    def track(o,k,rows):
        controls.setdefault(o.name, {})[k] = rows
        for f,v in rows:
            o[k]=float(v);o.keyframe_insert(data_path='["'+k+'"]',frame=f,group='Glow Cave')
    track(c,'shine',[
        (1, 0), (41, 0), (49, 0.62), (59, 0.84), (75, 0.47), (93, 0.48), (97, 1), (107, 0.57),
        (126, 0.64), (145, 0.69), (168, 0.48), (187, 0.68), (194, 1), (208, 0.58), (223, 0.87),
        (231, 0), (240, 0),
    ])
    track(c,'lift',[
        (1, 0.08), (31, 0.55), (49, 0.47), (94, 0.58), (146, 0.65), (192, 0.63), (210, 0.8),
        (229, 0.89), (240, 0.89),
    ])
    track(c,'breath',[
        (1, 0.08), (25, 0.9), (46, 0.16), (63, 0.76), (92, 0.2), (98, 0.67), (122, 0.46),
        (147, 0.78), (176, 0.23), (195, 0.36), (211, 0.93), (229, 0.38), (240, 0.38),
    ])
    track(c,'ripple',[(1,0),(193,0),(229,1),(240,1)])
    light=s.objects['Light Console'];cam=s.objects['Camera Grip']
    track(light,'eyeTrack',[
        (1, 0), (47, 0), (52, 0.43), (72, 0.36), (98, 0.32), (122, 0.35), (146, 0.46),
        (193, 0.45), (206, 0.51), (219, 0.42), (229, 0), (240, 0),
    ])
    track(r.pose.bones['Face'], 'lensFollow', [
        (1, 1), (47, 1), (52, .25), (93, .28), (152, .14), (194, .17), (220, .16), (240, .12),
    ])
    track(cam,'truck',[(1,.03),(93,-.064),(160,-.097),(194,-.088),(229,.045),(240,.045)])
    track(cam,'dolly',[(1,0),(96,.102),(170,.19),(204,.168),(229,.062),(240,.062)])
    for obj in [c,r,light,cam]:curves(obj)
    for fc in c.animation_data.action.fcurves:
        if 'ripple' in fc.data_path:
            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    s.frame_set(97)
    seat_feet(s)
    s.frame_set(1);bpy.context.view_layer.update()
    return dict(face=plan, arm=arm, flight=flight, controls=controls)


def build_master():
    """Build from the portable Light master without overwriting any examples."""
    if not bpy.app.background:
        raise RuntimeError('Build the master in a fresh background Blender process.')
    master = ROOT / 'FaceStudio-Cave.blend'
    if master.exists() or master.is_symlink():
        raise FileExistsError('Move FaceStudio-Cave.blend aside before rebuilding it.')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'FaceStudio-Light.blend'), use_scripts=False)
    scene = bpy.context.scene
    create(scene)
    scene.render.filepath = '//renders/FaceStudio-Cave_'
    bpy.data.texts['00   •   Start here'].from_string("""GLOW CAVE   /   FACE STUDIO 08

Play examples/GlowCave.blend with Space. Use F12 to see the butterfly and the crystals.
Run python3 run.py cave to open a working copy with the Glow Cave sidebar.
Select Glow Cave and use Object Properties > Custom Properties for the same sliders.

Try the exercise in a copy of the example. Render frame 145. Change perch from 1
to 0, press I over the slider, then render the same frame. Where did the feet go?
Reopen the original example to restore its keys. Use Check contact after editing.
The 08 • Glow Cave text block explains the controls and timing.
""")
    bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True, relative_remap=False)


if __name__ == '__main__':
    build_master()
