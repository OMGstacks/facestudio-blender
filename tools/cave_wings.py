"""An articulated blue morpho, measured from the support point on the index."""
import bpy
from math import sin,cos,pi,radians
from camera_grab import add,curves
from light_rig import link

def morpho(s,c,root):
    def mat(name,color,power):
        m=bpy.data.materials.new('Morpho • '+name)
        m.diffuse_color=(*color,1);m.use_nodes=True
        n=m.node_tree.nodes.get('Principled BSDF')
        n.inputs['Base Color'].default_value=(.001,.001,.001,1)
        n.inputs['Specular IOR Level'].default_value=0
        n.inputs['Emission Color'].default_value=(*color,1)
        link(n.inputs['Emission Strength'].driver_add('default_value'),c,str(power)+'*(.55+.85*g)',g='shine')
        if hasattr(m,'cycles'):m.cycles.emission_sampling='NONE'
        return m
    ink=mat('velvet',(.002,.009,.053),.32)
    blue=mat('sapphire',(.004,.048,.86),1.13)
    ice=mat('opal',(.047,.95,1.),4.6)
    sky=mat('lagoon',(.005,.38,1.),2.0)
    def obj(name,geo,parent,ma):
        o=bpy.data.objects.new(name,geo);s.collection.objects.link(o);o.parent=parent;geo.materials.append(ma)
        return o
    def stroke(name,parent,ma,width,paths):
        d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_resolution=2;d.bevel_depth=width
        for points in paths:
            q=d.splines.new('POLY');q.points.add(len(points)-1)
            for pt,p in zip(q.points,points):pt.co=(*p,1)
        return obj(name,d,parent,ma)
    def beads(name,parent,ma,pts):
        v=[];p=[]
        for x,y,z,r in pts:
            start=len(v)
            for j in range(7):
                a=j*pi/6
                for i in range(12):
                    b=i*pi/6
                    v.append((x+r*sin(a)*cos(b),y+r*sin(a)*sin(b),z+r*cos(a)))
                    if j>0:
                        k=start+12*j+i;h=start+12*j+(i+1)%12
                        p.append((k-12,k,h,h-12))
        me=bpy.data.meshes.new(name);me.from_pydata(v,[],p);me.update()
        return obj(name,me,parent,ma)
    insect=add(s,'Morpho • thorax',(-.06,.041,.099),root,size=.054)
    stroke('Six tarsi',insect,ink,.006, [[(0,y,0),(sign*.041,y-.010,-.018),(sign*.017,y*.32,-.086)] for sign in [-1,1] for y in [-.048,0,.048]])
    stroke('Abdomen',insect,ink,.018,[[(0,-.09,.019),(0,-.032,.01),(0,.044,.023)]])
    beads('Thorax',insect,ink,[(0,.01,.024,.034),(0,.067,.036,.026)])
    beads('Ocelli',insect,ice,[(sign*.018,.075,.049,.007) for sign in [-1,1]])
    stroke('Antennae',insect,ink,.0035,[[(sign*.009,.076,.041),(sign*.035,.11,.094),(sign*.071,.124,.122)] for sign in [-1,1]])
    beads('Antenna tips',insect,ice,[(sign*.071,.124,.122,.006) for sign in [-1,1]])
    # Upper and lower wings. Construct separate radial colour bands, veins and scalloped rims.
    fore=[(.009,.022),(.048,.134),(.126,.237),(.212,.291),(.291,.319),(.353,.33),(.389,.319),(.397,.302),(.387,.248),(.361,.208),(.356,.173),(.326,.15),(.314,.128),(.28,.11),(.26,.08),(.206,.052),(.116,.029),(.035,.012)]
    hind=[(.018,.011),(.081,-.024),(.126,-.073),(.18,-.083),(.205,-.071),(.219,-.105),(.228,-.068),(.253,-.065),(.27,-.037),(.295,-.028),(.3,.007),(.315,.021),(.307,.061),(.28,.086),(.22,.101),(.11,.065),(.034,.039)]
    for sign,letter in [(-1,'R'),(1,'L')]:
        o=add(s,'Morpho • hinge.'+letter,(0,0,.025),insect,size=.044)
        o.rotation_euler.x=radians(48)
        link(o.driver_add('rotation_euler',1),c,str(sign)+'*(.08-1.03*v)',v='fold')
        link(o.driver_add('rotation_euler',2),c,str(sign)+'*.085',v='fold')
        for row,edge in enumerate((fore,hind)):
            label=('Forewing.' if not row else 'Hindwing.')+letter
            center=(.086,.078) if row==0 else (.112,.025)
            def xy(i,t):
                x,y=edge[i];u,v=center
                return (sign*(u+(x-u)*t),v+(y-v)*t,.012*(1-t*t)-.014*row)
            verts=[];faces=[];ids=[];n=len(edge)
            for band,t in enumerate((0,.32,.72,.83,.96,1)):
                for i in range(n):
                    verts.append(xy(i,t))
                    if band:
                        a=band*n+i;b=band*n+(i+1)%n
                        faces.append((a-n,b-n,b,a));ids.append([2,2,1,0,3][band-1])
            me=bpy.data.meshes.new(label);me.from_pydata(verts,[],faces);me.update()
            obj(label,me,o,ink)
            for ma in [blue,sky,ice]:me.materials.append(ma)
            for poly,k in zip(me.polygons,ids):poly.material_index=k
            stroke(label+' • ribs',o,ink,.004,[[xy(i,t) for t in (0,.32,.72,.83,1)] for i in range(1,n-1,2)])
            beads(label+' • pearls',o,ice,[(*xy(i,.89),.008 if i%2 else .005) for i in range(2,n-2)])
    # The world-space target is locked to the evaluated distal phalanx throughout the hold.
    lock=root.constraints.new('COPY_LOCATION');lock.name='Perch on right index'
    lock.target=s.objects['FaceRig'];lock.subtarget='Grip.Index.3.R';lock.head_tail=1.
    link(lock.driver_add('influence'),c,'v',v='perch')
    return insect

def flight(s,c,root):
    track=[(1,-2.73,-1.7,.52,0),(41,-2.62,-1.68,.5,-6),(49,-1.39,-1.73,.25,-18),
        (58,-1.06,-1.64,.49,9),(66,-1.25,-1.59,.11,18),(74,-1.06,-1.76,-.32,-13),
        (83,-.79,-1.86,-.52,-19),(89,-.62,-1.8,-.72,8),(94,-.60,-1.78,-.906,3),
        (97,-.6,-1.78,-.98,0),(193,-.71,-1.66,-.19,0),(198,-.84,-1.63,.22,8),
        (204,-.76,-1.55,.68,-12),(210,-.23,-1.48,.805,-26),(216,.49,-1.38,.75,-16),
        (222,1.13,-1.23,.84,-29),(229,2.19,-1.11,1.52,-38),(240,3.05,-1.04,2.28,-32)]
    for f,x,y,z,bank in track:
        root.location=(x,y,z);root.keyframe_insert('location',frame=f)
        root.rotation_euler.y=radians(-bank);root.keyframe_insert('rotation_euler',index=1,frame=f)
    curves(root)
    for f in range(1,241):
        t=f-97 if f<97 else f-193 if f>193 else None
        fold=.44-.38*cos(t*2*pi/6) if t is not None else .32-.26*cos((f-97)*2*pi/24)
        c['fold']=fold;c.keyframe_insert(data_path='["fold"]',frame=f,group='Morpho')
    perch = [(1, 0.), (96, 0.), (97, 1.), (193, 1.), (194, 0.), (240, 0.)]
    for f,v in perch:
        c['perch']=v;c.keyframe_insert(data_path='["perch"]',frame=f,group='Morpho')
    return dict(path=track, perch=perch, free_cycle_frames=6, perched_cycle_frames=24)
