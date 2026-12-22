"""FaceStudio 07 — native drivers for the suspense performance."""
from pathlib import Path
import sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reach_rig import ROOT, prop, put
from camera_grab import add,curves
from light_rig import link,extra
from dread_face import TRACKS,FOCUS,shot
import take
DIALS={
 'pupils':('Pupil size','Change the pupil radius inside each fixed iris in rendered view'),
 'saccade':('Eye jitter','Small coordinated eye adjustments around the gaze target'),
 'tremor':('Lip tremble','Vary the lower lip and jaw on a shared rhythm'),
 'breath':('Inhale','Lift the chest and bring both shoulders up'),
 'hold':('Hold breath','Suppress movement from the resting breathing cycle'),
 'tension':('Neck tension','Draw the chin back and lift the shoulders toward the neck'),
 'startle':('Recoil','Pull the upper body back from the lens and contract the shoulders'),
 'flicker':('Lamp dip','Dim the warm lamp and its light on the face'),
 'unease':('Cold fill','Let the cool rim and window light take over')}
def native(fc,c,expr,**p):
    link(fc,c,expr,**p)
    return fc

def light_stage(s,c):
    # Reuse the physical portrait camera. A slightly longer lens lets the eyes
    # fill more of the frame without losing the silhouette of the shoulders.
    s.objects['Camera Grip']['pitch']=6.9
    s.camera.data.lens=47.5
    for ob in s.objects:
        if ob.name.startswith('Studio practical') or ob.name in ('Lumen','Moving light'):
            ob.hide_render=True
            ob.hide_set(True)
    for name in ('Light path','Light socket.R','Light Console'):
        s.objects[name].hide_set(True)
    s.view_settings.driver_remove('exposure')
    s.view_settings.exposure=-.24
    specs=[
        ('01   Softbox', (1,.58,.33),'610*(1-.69*d-.18*u)'),
        ('02   Bounce', (.29,.60,1),'165+90*u'),
        ('03   Edge', (.10,.56,.85),'465+165*u'),
        ('04   Kicker', (1,.39,.12),'316*(1-.87*d)'),
        ('05   Eye light', (.85,.94,1),'27-6*u')]
    for name,rgb,energy in specs:
        d=s.objects[name].data
        d.driver_remove('color');d.driver_remove('energy')
        d.color=rgb
        native(d.driver_add('energy'),c,energy,d='flicker',u='unease')
    # Backlit window with angled slats and a wall lamp. Geometry is in the
    # background plane, not composited on top of the actor.
    def panel(name,x,z,w,h,color,power,angle=0):
        m=bpy.data.meshes.new(name)
        m.from_pydata([(-w,0,-h),(w,0,-h),(w,0,h),(-w,0,h)],[],[(0,1,2,3)])
        ob=bpy.data.objects.new(name,m);s.collection.objects.link(ob)
        ob.location=(x,2.80,z);ob.rotation_euler.y=angle
        ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
        mat=bpy.data.materials.new(name);mat.use_nodes=True;mat.diffuse_color=(*color,1.)
        m.materials.append(mat)
        n=mat.node_tree.nodes;wire=mat.node_tree.links.new
        emit=n.new('ShaderNodeEmission');emit.inputs[0].default_value=(*color,1)
        native(emit.inputs[1].driver_add('default_value'),c,power,d='flicker',u='unease')
        wire(emit.outputs[0],n.get('Material Output').inputs[0])
        return ob
    for j in range(11):
        panel('Window %02d'%j,2.04,1.86-j*.33,.70,.102,(.043,.23,.315),'.48+.78*u',-.17)
    panel('Brass stem',-1.98,-1.25,.019,1.28,(.39,.195,.067),'.65-.42*d')
    lamp=panel('Tungsten shade',-1.98,.38,.33,.36,(1.,.49,.155),'2.35-2.26*d')
    for i in (2,3):lamp.data.vertices[i].co.x*=.71
    panel('Shade rim',-1.98,.015,.33,.018,(1.,.70,.35),'4.0-3.8*d')
    mat=s.objects['Backdrop'].data.materials[0]
    mat.node_tree.animation_data_clear()
    ramp=next(n.color_ramp for n in mat.node_tree.nodes if n.type=='VALTORGB')
    for e,rgb in zip(ramp.elements,[(.047,.059,.073),(.010,.016,.025),(.002,.004,.008)]):
        e.color=(*rgb,1)
    s.camera.data.dof.use_dof=True
    s.camera.data.dof.focus_distance=5.14;s.camera.data.dof.aperture_fstop=1.15
    s.camera.data.dof.aperture_blades=7

def create(s):
    r=s.objects['FaceRig'];pb=r.pose.bones
    c=add(s,'Suspense',(2.33,0,.36),None,'CIRCLE',.22)
    for k,(_,desc) in DIALS.items():prop(c,k,0.,0.,1.,desc)
    c['pupils']=.16
    light_stage(s,c)
    put(r,'R',(-1.75,-1.10,-5.80),(178.26,-27.82,-65.56),bend=.14)
    put(r,'L',(1.74,-1.10,-5.72),(180.99,31.87,61.73),bend=.14)
    pb['Bend.R'].location.x=-3.3-pb['Bend.R'].bone.head_local.x
    pb['Bend.R'].location.y=.6-pb['Bend.R'].bone.head_local.y
    pb['Bend.R'].location.z=-3.7-pb['Bend.R'].bone.head_local.z
    pb['Face']['lensFollow']=1.
    # The material slots share the same coordinate system in both eyes.
    # The pupil edge moves independently of the cornea, iris and outer limbus.
    mats={m for side in 'RL' for m in s.objects['Eye.'+side].data.materials}
    for m in mats:
        ramp=next(n.color_ramp for n in m.node_tree.nodes if n.type=='VALTORGB')
        for j,base in [(2,.232),(1,.203)]:
            native(ramp.elements[j].driver_add('position'),c,f'{base}+.16*p',p='pupils')
        ramp.elements[2].color=(.195,.106,.032,1)
        ramp.elements[3].color=(.137,.066,.019,1)
        ramp.elements[4].color=(.041,.020,.013,1)
    for side in 'RL':
        eye=s.objects['Eye.'+side]
        for fc in eye.animation_data.drivers:
            if fc.data_path!='rotation_euler':continue
            extra(fc,c,'saccade','jitter')
            phase='sin(frame*.71)+.49*sin(frame*1.16)' if fc.array_index==2 else '.55*sin(frame*.96)'
            fc.driver.expression+=f'+jitter*.026*({phase})'
    for fc in s.objects['ICT.Head'].data.shape_keys.animation_data.drivers:
        channel=fc.data_path.split('"')[1]
        if channel not in ('jawOpen','mouthLowerDown_R','mouthLowerDown_L','mouthPress_L','mouthPress_R'):continue
        extra(fc,c,'tremor','quiver')
        if channel=='jawOpen':term='.042*sin(frame*1.36)'
        elif channel.startswith('mouthLower'):term='.077*(1+sin(frame*1.36+.6))'
        else:term='.075*(1-sin(frame*1.36))'
        fc.driver.expression='max(0,min(1,('+fc.driver.expression+')+quiver*'+term+'))'
    def body(bone,k,i,expr):
        native(pb[bone].driver_add(k,i),c,expr,b='breath',h='hold',t='tension',a='startle')
    # Only the soft idle cycle responds to the hold control. The large inhale
    # and the recoil remain directable while the performer holds their breath.
    breath='(b+.078*(1-h)*sin(frame*.17)*max(0,min(1,(228-frame)/10)))'
    body('Chest','location',2,'.062*'+breath+'-.072*a-.027*t')
    body('Chest','location',1,'-.039*'+breath+'+.065*t+.14*a')
    body('Spine','location',1,'.112*a')
    body('Spine','location',0,'-.11*a')
    body('Spine','rotation_euler',0,'-.054*a-.008*t')
    for side,weight in [('R',.94),('L',1.05)]:
        body('Lift.'+side,'location',2,f'{weight}*(.148*t+.063*a+.044*'+breath+')')
        body('Lift.'+side,'location',1,'-.05*t-.06*a')
    s['Rig version']='FaceStudio 07 • Don’t Turn Around'
    s['Tempo']=120;s.frame_end=240
    s.render.use_sequencer=False
    s.frame_set(1);bpy.context.view_layer.update()
    return c

def animate(s, r, name):
    c = s.objects['Suspense']
    score=shot()
    take.bake(s, r, score, name)
    face=r.pose.bones['Face']
    for f,v in FOCUS:
        face['lensFollow']=float(v)
        face.keyframe_insert(data_path='["lensFollow"]',frame=f,group='Face')
    for k,keys in TRACKS.items():
        for f,v in keys:
            c[k]=float(v);c.keyframe_insert(data_path='["'+k+'"]',frame=f,group='Suspense')
    curves(r);curves(c)
    s.timeline_markers.new('Head follows +6',frame=55)
    s.frame_set(1);bpy.context.view_layer.update()
    return dict(face=score,focus=FOCUS,suspense=TRACKS)


def build_master():
    """Build a clean portrait from the portable Light master, retaining its credits."""
    if not bpy.app.background:
        raise RuntimeError('Build the master in a fresh background Blender process.')
    master = ROOT / 'FaceStudio-Suspense.blend'
    if master.exists() or master.is_symlink():
        raise FileExistsError('Move FaceStudio-Suspense.blend aside before rebuilding it.')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'FaceStudio-Light.blend'), use_scripts=False)
    scene = bpy.context.scene
    create(scene)
    scene.render.filepath = '//renders/FaceStudio-Suspense_'
    bpy.data.texts['00   •   Start here'].from_string("""DON’T TURN AROUND   /   FACE STUDIO 07

Open examples/DontTurnAround.blend to play the ten-second take. Press Space.
The score rises to a synthesized shriek and cuts to silence at eight seconds.
Run python3 run.py suspense to open a working copy with the Suspense sidebar.
Select Suspense and use Object Properties > Custom Properties for the same controls.
Press F12 to see the pupils and the effect of the warm lamp on the face.
Read the 07 • Suspense text block to try the lighting exercise.
""")
    bpy.data.texts.new('07 • Suspense').write("""DON’T TURN AROUND   /   24 FPS   /   120 BPM

In the example, step from 48 to 55. The eyes move at 49. The head follows at 55.
The Gaze bone aims the eyes in head space. Face > lensFollow blends toward the lens.
For a lighting study, render frame 171. On Suspense, set flicker (Lamp dip) from
0.98 to 0. Hover over the control, press I and render the same frame again.
Compare the warm cheek and the lampshade. Reopen a fresh copy to restore the take.
Key your edits before using Check performance in the sidebar.
49 Eyes    55 Head    121 Knock II    169 Recoil    171 Lamp    193 Silence    229 Hold
""")
    bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True, relative_remap=False)


if __name__ == '__main__':
    build_master()
