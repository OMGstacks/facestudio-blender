"""Glow Cave. Folded basalt vaults, quartz gardens and a traveling seam of light."""
import bpy
from math import pi, sin, cos, exp, hypot
from random import Random
from mathutils import Vector


def _stone(c):
    mat = bpy.data.materials.new('Grotto • Lapis and fluorite')
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n

    def put(n,i,v):
        if isinstance(v,(float,int)):
            n.inputs[i].default_value=v
        else:
            tree.links.new(v,n.inputs[i])

    def math(op,a,b,x,y,clamp=False):
        n=node('Math',x,y)
        n.operation=op
        n.use_clamp=clamp
        put(n,0,a)
        put(n,1,b)
        return n.outputs[0]

    def attr(name,x,y):
        n=node('VertexColor',x,y)
        n.layer_name=name
        return n.outputs

    # The alpha of the second color stores distance from the point of departure.
    base=attr('Stone',-250,380)
    wave=attr('Veins',-1080,200)
    knob=node('Value',-1080,-50)
    knob.label='Crystal ripple'
    knob.outputs[0].default_value=0
    driver=knob.outputs[0].driver_add('default_value').driver
    v=driver.variables.new()
    v.type='SINGLE_PROP'
    v.name='r'
    v.targets[0].id=c
    v.targets[0].data_path='["ripple"]'
    driver.expression='r'
    age=math('SUBTRACT',knob.outputs[0],wave[1],-850,-50)
    crest=math('MULTIPLY',age,10,-655,20,True)
    tail=math('MULTIPLY',age,3.0,-655,-180)
    fall=math('SUBTRACT',1.3,tail,-465,-180,True)
    lift=math('MULTIPLY_ADD',fall,.58,-270,-170)
    lift.node.inputs[2].default_value=.42
    amp=math('MULTIPLY',crest,lift,-60,-20)
    mix=node('MixRGB',150,285)
    mix.blend_type='ADD'
    put(mix,0,amp)
    put(mix,1,base[0])
    put(mix,2,wave[0])
    e=node('Emission',380,290)
    put(e,0,mix.outputs[0])
    d=node('BsdfDiffuse',380,80)
    put(d,0,base[0])
    add=node('AddShader',610,240)
    put(add,0,e.outputs[0])
    put(add,1,d.outputs[0])
    put(node('OutputMaterial',820,240),0,add.outputs[0])
    return mat


def stage(s,c):
    rng=Random(81072)
    rand=rng.uniform
    verts=[]
    faces=[]
    stone=[]
    veins=[]

    # Layout in a reference plane at y=2, then project out to actual rock depths.
    def point(x,y,z):
        y=max(1.18,y)
        k=(5.94+y)/7.94
        return Vector((x*k,y,.35+(z-.35)*k))

    def face(points,color,glow=(0,0,0)):
        p,q,r=points[:3]
        if (q-p).cross(r-p).dot(Vector((0,-5.94,.35))-p)<0:
            points=points[::-1]
        x=sum(v.x/(v.y+5.94)*7.94 for v in points)/len(points)
        z=.35+sum((v.z-.35)/(v.y+5.94)*7.94 for v in points)/len(points)
        delay=min(.88,.006+.091*hypot(x-2.12,z-1.34))
        faces.append(tuple(range(len(verts),len(verts)+len(points))))
        verts.extend(points)
        stone.extend([(*color,1)]*len(points))
        veins.extend([(*glow,delay)]*len(points))

    def tint(rgb,g):
        return tuple(v*g for v in rgb)

    lapis=(.019,.048,.141)
    teal=(.013,.103,.145)
    violet=(.079,.031,.167)

    # An uneven, receding chamber. Folds catch blue light along the far fissure.
    grid=[]
    for j in range(14):
        row=[]
        for i in range(19):
            x=-5.4+i*.60+rand(-.16,.16)+.22*sin(j*.5+i)
            z=-8.5+j*1.03+rand(-.21,.21)
            row.append((x,z,point(x,rand(11,15)+1.8*sin(i*1.44),z)))
        grid.append(row)
    for a,b in zip(grid,grid[1:]):
        for i in range(len(a)-1):
            x,z,p=a[i]
            q=a[i+1][2]
            r=b[i+1][2]
            t=b[i][2]
            light=.105+.23*exp(-.46*(x-.43)**2-.18*(z-1.4)**2)
            col=teal if x>-.55 else lapis
            for tri in ((p,q,r),(p,r,t)):
                face(tri,tint(col,light*rand(.60,1.1)),tint(lapis,light*.84))

    def spire(x,y,z,dx,dz,w,col,level,crystal=False):
        # Broken, asymmetrical prisms with separate shoulder and tip planes.
        length=hypot(dx,dz)
        u,d=dz/length,-dx/length
        rings=[]
        phase=rand(0,2*pi)
        count=6 if crystal else rng.randint(5,8)
        shape=[rand(.88,1.08) for i in range(count)]
        profile=((0,1.06),(.75,.89),(.87,.82)) if crystal else (
            (0,1.19),(.39,.84),(.71,.60),(.90,.24))
        for h,radius in profile:
            ring=[]
            for i in range(count):
                a=phase+i*2*pi/count
                b=h+rand(-.027,.027)
                k=w*radius*shape[i]*(1 if crystal else rand(.69,1.31))
                side=k*cos(a)
                ring.append(point(x+dx*b+side*u,y+k*sin(a),z+dz*b+side*d))
            rings.append(ring)
        tip=point(x+dx+u*w*rand(-.28,.28),y-rand(.02,.1),z+dz)
        for i in range(count):
            j=(i+1)%count
            a=phase+(i+.5)*2*pi/count
            refl=.26+.7*max(0,cos(a+2.4))**3+rand(.01,.13)
            if crystal:
                refl*=rand(.78,1.16)
            def paint(points,factor):
                m=level*factor*refl
                face(points,tint(col,m),tint(col,m*(7.2 if crystal else 1.4)))
            for k,(a1,a2) in enumerate(zip(rings,rings[1:])):
                m=(.73 if not k else 1.32) if crystal else (.45+.25*k)
                paint([a1[i],a1[j],a2[j]],m)
                paint([a1[i],a2[j],a2[i]],m*rand(.94,1.18) if crystal else m*rand(.6,1.75))
            a1=rings[-1]
            paint([a1[i],a1[j],tip],rand(1.05,2.15) if crystal else 1.06)
            if crystal and refl>.57:
                p,q=a1[i],a1[j]
                root=rings[0][i]
                paint([root,p,p.lerp(q,.064)],2.65)
                paint([p,p.lerp(q,.071),tip],3.1)

    # Successive narrow vaults create occlusion and a winding, open central arch.
    for side in (-1,1):
        for layer,y in enumerate((8.5,5.4,3.12)):
            for i in range(11):
                x=side*(1.35+.38*layer+.24*i+rand(-.31,.31))
                z=rand(2.7,4.7)
                bottom=2.83-.57*abs(x)**1.67+rand(-.83,.68)
                spire(x,y+rand(-.5,.7),z,rand(-.4,.4)-side*.29,bottom-z,
                      rand(.31,.91),rng.choice([lapis,lapis,teal,violet]),.31-.056*layer)
            for i in range(13):
                x=side*(1.05+.42*layer+rand(0,2.23))
                spire(x,y+rand(-.5,.5),-8,rand(-.78,.54)*side,
                      rand(2.8,6.2)+.55*abs(x),rand(.48,1.02),
                      rng.choice([lapis,teal,violet]),.28-.07*layer)
        for i in range(13):
            x=rand(-1.3,1.3)
            spire(x,rand(5.2,9.4),3.65,rand(-.18,.18),rand(-2.4,-1.05),
                  rand(.10,.34),rng.choice([lapis,teal]),rand(.18,.42))

    # Interrupted crystal shelves along the silhouette, clear of the face.
    gardens=[
        (-3.02,2.06,-2.55,1.88,teal),(-2.75,2.33,-4.91,1.46,lapis),
        (3.10,2.02,-3.63,2.71,violet),(2.91,2.29,-5.57,1.34,teal),
        (2.89,2.21,.07,1.70,teal),(-2.99,2.4,.74,1.36,violet),
        (-1.82,4.35,-6.38,1.43,violet),(1.94,4.18,-6.82,1.75,lapis)]
    for x,y,z,h,col in gardens:
        side=1 if x>0 else -1
        for j in range(10):
            scale=1 if not j else rand(.19,.78)
            angle=rand(.13,.45) if not j else rand(-.18,.98)
            dx=-side*h*scale*sin(angle)
            dz=h*scale*cos(angle)
            spire(x-side*.24+rand(-.34,.34),1.49+rand(-.06,.16),z+rand(-.18,.16),dx,dz,
                  h*scale*rand(.061,.126),col if j%4!=3 else lapis,rand(.61,1.35),True)
        for j in range(4):
            spire(x+rand(-.28,.35),y+.41,-8.6,rand(-.48,.36),8.7+z,
                  rand(.45,.87),lapis,.13)

    # Tiny, widely spaced glints in the distance, with a handful of four-point sparks.
    for i in range(108):
        x,z=rand(-3.23,3.23),rand(-6.1,2.34)
        if abs(x)<1.32 and z<1.16:
            continue
        y=rand(1.34,4.53)
        size=rand(.004,.013)
        col=rng.choice([(.33,.65,.89),(.38,.91,.83),(.63,.47,1.0)])
        for u,v in ((1,1),(.32,4.7),(2.9,.23))[:3 if i%9==1 else 1]:
            face([point(x+size*u*a,y,z+size*v*b) for a,b in ((0,1),(-1,0),(0,-1),(1,0))],
                 tint(col,rand(.18,.76)),tint(col,1.21))
    mesh=bpy.data.meshes.new('Glow Cave • cut stone')
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    for name,data in (('Stone',stone),('Veins',veins)):
        attr=mesh.color_attributes.new(name,'FLOAT_COLOR','POINT')
        attr.data.foreach_set('color',[a for rgba in data for a in rgba])
    mesh.materials.append(_stone(c))
    obj=bpy.data.objects.new('Grotto • Vaults and crystal gardens',mesh)
    s.collection.objects.link(obj)
    assert min(v.y for v in verts)>1
    return obj
