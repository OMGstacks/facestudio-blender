"""Portrait lighting and materials. Only stock Blender nodes are used."""
import bpy
from mathutils import Vector

def mat(name,rgb,roughness=.5):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=roughness
    return m

def ramp(node, points):
    r=node.color_ramp
    r.interpolation='EASE'
    r.elements.remove(r.elements[1])
    for i,(x,c) in enumerate(points):
        slot=r.elements.new(x) if i else r.elements[0]
        slot.position=x
        slot.color=(*c,1)

def eye_mat():
    m=mat("Glaze  /  deep jade",(.19,.31,.31),.21)
    n=m.node_tree.nodes; link=m.node_tree.links.new
    p=n.get("Principled BSDF");p.location=(120,250)
    n.get('Material Output').location=(420,250)
    coord=n.new('ShaderNodeTexCoord');coord.location=(-1020,250)
    scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-810,250)
    scale.inputs[1].default_value=(10,0,10)
    length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-600,250)
    col=n.new('ShaderNodeValToRGB');col.location=(-360,250)
    ramp(col,[(0,(.003,.007,.009)),(.249,(.004,.009,.012)),(.275,(.055,.127,.132)),
              (.445,(.031,.092,.11)),(.539,(.011,.03,.045)),(.588,(.008,.017,.024)),
              (.622,(.66,.70,.72)),(.85,(.62,.66,.68))])
    link(coord.outputs['Object'],scale.inputs[0]);link(scale.outputs[0],length.inputs[0])
    link(length.outputs['Value'],col.inputs['Fac']);link(col.outputs[0],p.inputs['Base Color'])
    p.inputs['Coat Weight'].default_value=.32
    p.inputs['Coat Roughness'].default_value=.12
    return m

def portrait(s,collection):
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=24
    s.cycles.use_denoising=True
    s.cycles.max_bounces=3
    s.cycles.diffuse_bounces=2
    s.cycles.glossy_bounces=1
    s.cycles.sample_clamp_indirect=2.5
    s.render.resolution_x,s.render.resolution_y=1080,1350
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.fps=24
    s.render.film_transparent=False
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new("Studio  /  ambient")
    s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value=(.42,.49,.64,1)
    bg.inputs[1].default_value=.29
    def put(name,data,loc):
        obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
        obj.location=loc
        obj.hide_set(True)
        return obj
    def aim(o,loc):
        o.rotation_euler=(Vector(loc)-o.location).to_track_quat('-Z','Y').to_euler()
    camdata=bpy.data.cameras.new("Portrait  /  90 mm")
    camdata.lens=90
    camdata.passepartout_alpha=1
    camera=put("Portrait",camdata,(0,-9.9,.31))
    aim(camera,(0,-.18,-.19))
    s.camera=camera
    # A radial falloff behind the subject, visible to camera rays only.
    mesh=bpy.data.meshes.new('Backdrop')
    mesh.from_pydata([(-9,0,-9),(9,0,-9),(9,0,9),(-9,0,9)],[],[(0,1,2,3)])
    bg=put("Backdrop",mesh,(-.7,3,.1))
    bg.visible_shadow=bg.visible_diffuse=bg.visible_glossy=False
    m=mat("Backdrop  /  midnight",(.024,.04,.065))
    n=m.node_tree.nodes;link=m.node_tree.links.new
    n.clear()
    coord=n.new('ShaderNodeTexCoord');coord.location=(-850,0)
    length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-640,0)
    div=n.new('ShaderNodeMath');div.operation='DIVIDE';div.inputs[1].default_value=5.2;div.location=(-445,0)
    col=n.new('ShaderNodeValToRGB');col.location=(-220,0)
    ramp(col,[(0,(.077,.125,.183)),(.7,(.018,.032,.06)),(1,(.009,.014,.032))])
    em=n.new('ShaderNodeEmission');em.location=(90,0)
    out=n.new('ShaderNodeOutputMaterial');out.location=(300,0)
    link(coord.outputs['Object'],length.inputs[0]);link(length.outputs['Value'],div.inputs[0])
    link(div.outputs[0],col.inputs['Fac']);link(col.outputs[0],em.inputs[0]);link(em.outputs[0],out.inputs[0])
    bg.data.materials.append(m)
    def lamp(name,loc,size,power,color,target=(0,-.45,.15)):
        data=bpy.data.lights.new(name,'AREA');data.shape="DISK";data.size=size
        data.energy=power;data.color=color
        obj=put(name,data,loc);aim(obj,target)
    lamp("01   Softbox",(-3.6,-4.6,4.6),4,540,(1,.91,.84))
    lamp("02   Bounce",(3.8,-3.2,1.55),3.5,215,(.62,.80,1))
    lamp("03   Edge",(2.35,1.7,3.1),2.4,655,(.56,.77,1))
    lamp("04   Kicker",(-3.3,1.7,1),2.6,255,(.78,.92,1))
    lamp("05   Eye light",(-.65,-4,1.1),.46,18,(1,.98,.93))
