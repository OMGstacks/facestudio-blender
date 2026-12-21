"""FaceStudio 06. Palm socket, independent gaze and glow, all native constraints and drivers."""
import bpy, bmesh, sys
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reach_rig import ROOT, hand_frame, prop, drive
from camera_grab import add
SOCKET=(.005,-.435,.73)
RADIUS=.314
DIALS={
 'catch':(0,1,'Blend free flight with the right palm socket'),
 'pressure':(0,1,'Wrap the fingers around the light and compress the orb'),
 'eyeTrack':(0,1,'Blend from the current eye target to the light'),
 'headTrack':(0,1,'Add automatic head tracking over the hand-keyed head turn'),
 'glow':(0,2,'Brightness of the traveling light'),
 'spectrum':(0,2,'0 azure    1 fuchsia    2 vermilion'),
 'wash':(0,1,'Wrap the studio in the current orb color'),
 'pulse':(0,1,'Brief impact accent on the traveling light and expression'),
 'react':(1,1,'Amount of brow lift and eye widening on each light accent'),
 'flare':(0,1,'Brief white flare on release')}
def link(fc,ctrl,expression,**names):
    drive(fc,ctrl,expression,**{a:'["'+b+'"]' for a,b in names.items()})
def extra(fc,ctrl,k,var):
    v=fc.driver.variables.new();v.name=var;v.type='SINGLE_PROP'
    v.targets[0].id=ctrl;v.targets[0].data_path='["'+k+'"]'
def rig(s,r):
    ctrl=add(s,'Light Console',(2.35,0,0),None,'CIRCLE',.23)
    for k,(v,hi,tip) in DIALS.items():prop(ctrl,k,v,0,hi,tip)
    sock=add(s,'Light socket.R',(0,0,0),None,'SPHERE',.09)
    sock.parent=r;sock.parent_type='BONE';sock.parent_bone='Palm.R'
    sock.location=hand_frame(-1)@Vector(SOCKET)-Vector((0,.25,0))
    orb=add(s,'Light path',(-1.35,-1.85,.86),None,'SPHERE',RADIUS)
    lock=orb.constraints.new('COPY_LOCATION');lock.target=sock;lock.name='Land on palm'
    link(lock.driver_add('influence'),ctrl,'v',v='catch')
    # Separate eyes and head so the eyes can pick up the light first.
    for ob in [s.objects['Eye.L'],s.objects['Eye.R'],r.pose.bones['Head']]:
        c=ob.constraints.new('DAMPED_TRACK');c.name='Watch light';c.track_axis='TRACK_NEGATIVE_Y'
        c.target=orb;link(c.driver_add('influence'),ctrl,'v',v='headTrack' if ob.name=='Head' else 'eyeTrack')
    # Mix a grasp into the existing local joint quaternions, retaining individual finger trims.
    for fc in r.animation_data.drivers:
        if not ('Grip.' in fc.data_path and '.R"]' in fc.data_path and 'rotation_quaternion' in fc.data_path):continue
        name=fc.data_path.split('Grip.')[1].split('.')[0]
        w={'Index':.62,'Middle':.56,'Ring':.495,'Pinky':.54,'Thumb':.505}[name]
        extra(fc,ctrl,'pressure','load')
        assert '+d*' in fc.driver.expression
        fc.driver.expression=fc.driver.expression.replace('+d*',f'+(d+{w}*load)*')
    for fc in s.objects['ICT.Head'].data.shape_keys.animation_data.drivers:
        if not any(k in fc.data_path for k in ['browOuterUp','browInnerUp','eyeWide']):continue
        extra(fc,ctrl,'pulse','hit');extra(fc,ctrl,'react','gain')
        old=fc.driver.expression
        if 'eyeWide' in fc.data_path:fc.driver.expression=old.replace('(f)*','(f+hit*gain*.22)*')
        else:fc.driver.expression=f'min(1,({old})+.18*hit*gain)'
    # Smooth orb with a bright core and a saturated rim. The point light illuminates real geometry.
    mesh=bpy.data.meshes.new('Plasma');bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=RADIUS)
    bm.to_mesh(mesh);bm.free()
    for p in mesh.polygons:p.use_smooth=True
    ball=bpy.data.objects.new('Lumen',mesh);s.collection.objects.link(ball);ball.parent=orb
    ball.visible_diffuse=ball.visible_shadow=ball.visible_glossy=False
    for i in range(3):link(ball.driver_add('scale',i),ctrl,'(1-.092*p)*min(1,g*10)',p='pressure',g='glow')
    mat=bpy.data.materials.new('Luminous glass');mesh.materials.append(mat);mat.use_nodes=True
    mat.diffuse_color=(.03,.48,1.,1)
    nodes=mat.node_tree.nodes;wire=mat.node_tree.links.new;nodes.clear()
    lw=nodes.new('ShaderNodeLayerWeight');lw.location=(-640,0)
    ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-430,0)
    wire(lw.outputs['Facing'],ramp.inputs['Fac'])
    grad=ramp.color_ramp;grad.interpolation='EASE'
    grad.elements[0].position=.015;grad.elements[0].color=(1,1,1,1)
    grad.elements[1].position=.215;grad.elements[1].color=(0,0,0,1)
    edge=grad.elements.new(.92);edge.color=(.34,.34,.34,1)
    mix=nodes.new('ShaderNodeMixRGB');mix.location=(-135,0);mix.inputs[2].default_value=(.54,.72,.86,1)
    wire(ramp.outputs['Color'],mix.inputs[0])
    emit=nodes.new('ShaderNodeEmission');emit.location=(110,0)
    wire(mix.outputs[0],emit.inputs[0]);wire(emit.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
    nodes.get('Material Output').location=(330,0)
    link(emit.inputs[1].driver_add('default_value'),ctrl,'g*(3.1+2.6*t+15*f)',g='glow',t='pulse',f='flare')
    pt=bpy.data.lights.new('Palm radiance','POINT');pt.shadow_soft_size=.255
    lamp=bpy.data.objects.new('Moving light',pt);s.collection.objects.link(lamp);lamp.parent=orb
    link(pt.driver_add('energy'),ctrl,'g*(23+11*t+6*p)',g='glow',t='pulse',p='pressure')
    # Three linear-light color stops shared by all practicals, rim lights and backdrop.
    colors=[(.004,.32,1.),(1.,.012,.42),(1.,.024,.009)]
    def tint(obj,path,original=None,depth=1.,strength=1.):
        for i,(a,b,c) in enumerate(zip(*colors)):
            col=f'({a}+({b-a})*min(1,h)+({c-b})*max(0,h-1))'
            exp=f'{strength}*{col}' if original is None else f'{round(original[i],5)}*(1-w*{depth})+{strength}*{col}*w*{depth}'
            link(obj.driver_add(path,i),ctrl,exp,h='spectrum',w='wash')
    tint(mix.inputs[1],'default_value');tint(pt,'color');tint(mat,'diffuse_color')
    for i,(name,w) in enumerate([('01   Softbox',.70),('02   Bounce',.78),('03   Edge',.98),('04   Kicker',1.)]):
        l=s.objects[name].data
        tint(l,'color',l.color[:],w)
        link(l.driver_add('energy'),ctrl,f'{l.energy:.4f}*(1-.22*w+.29*t+3*f)',w='wash',t='pulse',f='flare')
    for j in range(2):
        m=bpy.data.materials['Studio strip '+str(j)]
        em=next(n for n in m.node_tree.nodes if n.type=='EMISSION')
        tint(em.inputs[0],'default_value',em.inputs[0].default_value[:])
        link(em.inputs[1].driver_add('default_value'),ctrl,'1.45+1.25*t',t='pulse')
    back=s.objects['Backdrop'].data.materials[0]
    ramp=next(n for n in back.node_tree.nodes if n.type=='VALTORGB')
    for e,base,v in zip(ramp.color_ramp.elements,[(.042,.113,.18),(.008,.023,.058),(.002,.004,.011)],[.36,.092,.013]):
        tint(e,'color',base,.95,v)
    jersey=s.objects['Reach • Figure'].data.materials[0]
    jersey.diffuse_color=(.092,.109,.046,1)
    jersey.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=jersey.diffuse_color
    s.use_nodes=True
    tree=s.node_tree;tree.nodes.clear()
    src=tree.nodes.new('CompositorNodeRLayers');src.location=(-420,0)
    glare=tree.nodes.new('CompositorNodeGlare');glare.glare_type='FOG_GLOW';glare.quality='HIGH';glare.location=(-150,0)
    for k,v in [('Threshold',1.16),('Size',.37),('Strength',.52)]:
        if glare.inputs.get(k):glare.inputs[k].default_value=v
    dest=tree.nodes.new('CompositorNodeComposite');dest.location=(120,0)
    tree.links.new(src.outputs['Image'],glare.inputs['Image']);tree.links.new(glare.outputs['Image'],dest.inputs['Image'])
    link(s.view_settings.driver_add('exposure'),ctrl,'-.20+3.1*f',f='flare')
    s['Rig version']='FaceStudio 06 • Catch the Light';s['Tempo']=120;s.frame_end=240
    return ctrl,orb,sock



def create():
    """Build a portable, unanimated light rig from the bundled Camera master."""
    if not bpy.app.background:
        raise RuntimeError('Build the master in a fresh background Blender process.')
    master = ROOT / 'FaceStudio-Light.blend'
    if master.exists() or master.is_symlink():
        raise FileExistsError('Move FaceStudio-Light.blend aside before rebuilding the master.')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'FaceStudio-Camera.blend'), use_scripts=False)
    s = bpy.context.scene
    rig(s, s.objects['FaceRig'])
    s.render.filepath = '//renders/FaceStudio-Light_'
    bpy.data.texts['00   •   Start here'].from_string("""CATCH THE LIGHT   /   FACE STUDIO 06

Open examples/CatchLight.blend for the animated take. Press Space to play.
In this master, turn up glow on Light Console to see the orb.
See the Direct the light text block to change pressure, tracking and color.
Run python3 run.py light to open a working copy with the Catch Light sidebar.
Key your edits, then use Check Hands and inspect the thumb in camera view.
""")
    bpy.data.texts.new('06  •  Direct the light').write("""CATCH THE LIGHT    /    120 BPM    /    24 FPS
Select Light Console in the Outliner. Object Properties > Custom Properties controls the take.
Use Light path for free flight. A catch of 1 pins it to Light socket.R in the palm.
Match the path and the socket at both ends of the hold before switching.
Pressure closes the fingers around a small sphere. Adjust each bend and fan on Reach.R.
The eye and head track controls blend over lens contact and the Head bone keys.
Spectrum moves from blue to pink to red. Wash lights the set. Pulse activates the face via react.
Render to see the traveling light, colored spill and glow. Space plays the packed beat in the take.
49 Catch    73 Rebound    97 Pink    121 Red    145 Open    181 Blow    193 Flash    217 Wink
""")
    s.frame_set(1);bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True, relative_remap=False)


if __name__ == '__main__':
    create()
