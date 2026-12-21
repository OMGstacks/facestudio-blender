"""Create a clean FaceStudio performance master. Does not modify the hands rig."""
import sys, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from channels import ROOT, DANCE_PROPS, LIMITS
from stage import mat


def install(scene):
    if scene.get("Dance controls"):
        return
    rig = scene.objects["FaceRig"]
    face = rig.pose.bones['Face']
    head = scene.objects['ICT.Head']
    descriptions = {
        'eyeRoll':'Extra upward gaze for an eye roll. Use with lookY.',
        'kiss':'Gather and lift the lip corners around a kiss. Pair with mouthPucker.',
        'tongueOut':'Tongue reach. Open the jaw to 0.5 or more before extending.',
        'tongueCurl':'Tongue tip. Positive lifts the tip and negative drops it.',
        'tongueSide':'Tongue sweep. Positive travels to character left.',
        'cheekSuck_L':'Draw the left cheek inward', 'cheekSuck_R':'Draw the right cheek inward',
        'shoulder_L':'Left shoulder lift and forward roll', 'shoulder_R':'Right shoulder lift and forward roll'}
    for k in DANCE_PROPS:
        face[k] = 0.
        lo, hi = LIMITS[k]
        face.id_properties_ui(k).update(default=0., min=lo, max=hi, description=descriptions[k])

    def drive(key, expr, **bindings):
        d = key.driver_add('value').driver
        d.type = 'SCRIPTED'
        for name, src in bindings.items():
            var = d.variables.new()
            var.name = name
            t = var.targets[0]
            t.id = rig
            if src == 'jaw':
                var.type = 'TRANSFORMS'
                t.bone_target = 'Jaw'
                t.transform_type = 'LOC_Z'
                t.transform_space = 'LOCAL_SPACE'
            else:
                var.type = 'SINGLE_PROP'
                t.data_path = face.path_from_id() + '["'+src+'"]'
        d.expression = expr

    def smooth(a):
        q = np.clip(a,0,1)
        return q*q*(3-2*q)
    def target(obj,name,pts,negative=False):
        block = obj.shape_key_add(name=name,from_mix=False)
        if negative:
            block.slider_min = -1
        block.data.foreach_set('co',np.ascontiguousarray(pts,dtype=np.float32).ravel())
        return block

    base = np.empty((len(head.data.vertices),3),dtype=np.float32)
    head.data.shape_keys.key_blocks['Basis'].data.foreach_get('co',base.ravel())
    # Extend the base of the portrait into the crop even when the shoulders rise.
    x,y,z = base.T
    hem = smooth((-z-1.34)/.55)
    body = smooth((-z-.87)/.53)*smooth((np.abs(x)-.34)/.85)
    body[11248:] = 0.
    extension = np.column_stack((.54*x*body, -.05*hem, -.57*hem))
    target(head,'Portrait crop',base+extension).value=1.
    lip = smooth((-y-1.036)/.10)*np.exp(-((z+.344)/.088)**2-(x/.233)**2)
    lip[9409:]=0
    compress = np.column_stack((-.32*x*lip,-.075*lip,.011*lip))
    drive(target(head,'Kiss',base+compress),'q',q='kiss')
    for side,sign in (('L',1),('R',-1)):
        eye = scene.objects['Eye.'+side]
        curve = next(f for f in eye.animation_data.drivers if f.data_path=='rotation_euler' and f.array_index==0)
        d=curve.driver
        v=d.variables.new()
        v.name='rollup'
        v.type='SINGLE_PROP'
        v.targets[0].id=rig
        v.targets[0].data_path=face.path_from_id()+'["eyeRoll"]'
        d.expression='('+d.expression+')-.34*rollup'
        x,y,z = base.T
        x = x*sign
        # Pull the buccal pad back under the cheekbone. Keep the corner of the mouth mobile.
        mask = smooth((x-.195)/.145)*smooth((-y-.19)/.45)*smooth((-z+.035)/.15)*smooth((z+.73)/.19)
        mask[9409:] = 0.
        hollow = mask*np.exp(-((x-.465)/.265)**2-((z+.354)/.172)**2)
        ridge = mask*np.exp(-((x-.455)/.238)**2-((z+.154)/.111)**2)
        gum = np.zeros_like(x)
        gum[14062:17039] = smooth((x[14062:17039]-.125)/.155)
        delta = np.column_stack((sign*(-.134*hollow+.023*ridge-.092*gum),
                                  .079*hollow-.031*ridge+.076*gum,.019*ridge-.016*hollow))
        drive(target(head,'Hollow.'+side,base+delta),'q',q='cheekSuck_'+side)
        # Move the shoulder cap in an arc, with a gradual falloff across the clavicle.
        shrug = smooth((x-.12)/.91)*smooth((-z-.78)/.55)
        shrug[11248:] = 0
        delta = np.column_stack((-.055*sign*shrug,-.105*shrug,.246*shrug))
        drive(target(head,'Shrug.'+side,base+delta,True),'q',q='shoulder_'+side)

    # A rounded tongue built from elliptical cross sections with a shallow midline groove.
    # The root stays behind the teeth. Protraction wraps the tip over the lower lip.
    n,m = 33,32
    u = np.repeat(np.linspace(0.,1.,n),m)
    phi = np.tile(np.arange(m)*math.tau/m,n)
    c, sn = np.cos(phi), np.sin(phi)
    cap = np.sqrt(np.maximum(0.,1-np.maximum(0,(u-.77)/.235)**2))
    root = smooth(u/.27)
    shape = cap*(.75+.25*root)
    advance = smooth((u-.53)/.47)
    w = .131*shape*(1-.12*u)
    height = .055*shape*(1-.16*u)
    arch = height*sn - .014*np.exp(-(c/.22)**2)*np.maximum(sn,0)*shape
    rest = np.column_stack((w*c,-.56-.356*u,-.387+arch-.019*(1-u)))
    extended = np.column_stack((w*c,-.56-.92*u,-.437+.017*np.cos(u*math.pi)-.153*advance+arch))
    quads=[]
    for row in range(n-1):
        for k in range(m):
            i = row*m+k
            j = row*m+(k+1)%m
            quads.append((i,j,j+m,i+m))
    quads.append(tuple(reversed(range(m))))
    quads.append(tuple(range((n-1)*m,n*m)))
    mesh = bpy.data.meshes.new('Tongue • dorsal surface')
    mesh.from_pydata(rest.tolist(),[],quads)
    mesh.update()
    ob = bpy.data.objects.new('Tongue',mesh)
    head.users_collection[0].objects.link(ob)
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = 'Head'
    ob.location = -rig.data.bones['Head'].tail_local
    ob.hide_select = True
    for poly in mesh.polygons: poly.use_smooth = True
    material = mat('Tongue  /  rose clay',(.52,.109,.142),.36)
    mesh.materials.append(material)
    ob.shape_key_add(name='Basis',from_mix=False)
    gate = 'min(1,max(0,(-j/.34-.17)/.31))'
    ext = 'e*'+gate
    drive(target(ob,'Reach',extended),ext,e='tongueOut',j='jaw')
    follow = rest.copy()
    follow[:,2] -= .243
    follow[:,1] += .138*u
    drive(target(ob,'Jaw follow',follow),'min(1,max(0,-j/.34))*(1-'+ext+')',e='tongueOut',j='jaw')
    curl = rest.copy()
    curl[:,2] += .131*advance
    curl[:,1] += .043*advance
    drive(target(ob,'Tip curl',curl,True),'q*'+ext,q='tongueCurl',e='tongueOut',j='jaw')
    slide = rest.copy()
    slide[:,0] += .117*smooth((u-.48)/.52)
    drive(target(ob,'Side sweep',slide,True),'q*'+ext,q='tongueSide',e='tongueOut',j='jaw')
    mod=ob.modifiers.new('Smooth tip','SUBSURF')
    mod.levels=1
    mod.render_levels=2
    scene['Dance controls'] = True
    scene['Rig version'] = 'FaceStudio 2.1 • Face dance'
    scene.camera.data.lens = 92.
    scene.camera.data.shift_y = -.004
    scene.render.resolution_x=1080
    scene.render.resolution_y=1440
    bpy.data.texts.new('02   •   Face dance').write("""Select the gold forehead hexagon named Face, then open Bone Properties > Custom Properties.
cheekSuck_L/R draw in the cheeks. Pair with mouthPucker for a fish face.
shoulder_L/R lift and roll each shoulder. A negative value lowers it.
Open Jaw to 0.5 before using tongueOut. tongueSide and tongueCurl steer the tip.
eyeRoll adds upward gaze beyond the normal eye control. kiss gathers the lips.
The dance take also has a stageIntensity property on the armature object.
One beat = 12 frames at 24 fps and 120 BPM. The audio is packed into the dance take.
The clean master contains no soundtrack or light animation.
""")
    rig.update_tag()
    head.data.update()
    bpy.context.view_layer.update()


if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Run as a background build')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'FaceStudio-Hands.blend'))
    bpy.context.preferences.filepaths.save_version=0
    install(bpy.context.scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'FaceStudio-Dance.blend'),compress=True)
