"""MakeHuman CC0 hand topology, joint layout and authored joint rotations for FaceStudio."""
import json, numpy as np
from mathutils import Vector, Matrix, Quaternion
from channels import ROOT
PATH=ROOT/'source'/'MakeHuman'
raw=(PATH/'base.obj').read_text().splitlines()
verts=np.array([l.split()[1:4] for l in raw if l.startswith('v ')],float)
skel=json.loads((PATH/'default.mhskel').read_text())
weights=json.loads((PATH/'default_weights.mhw').read_text())['weights']
assert skel['license']=='CC0'
def joint(name):
    b=skel['bones'][name+'.L']
    return np.array([verts[skel['joints'][b[k]]].mean(0) for k in ('head','tail')])
def unit(x):return x/np.linalg.norm(x)
digits=('Thumb','Index','Middle','Ring','Pinky')
origin=joint('wrist')[0]
z=unit((joint('finger3-1')[0]+joint('finger4-1')[0])*.5-origin)
y=unit(np.cross(z,joint('finger5-1')[0]-joint('finger2-1')[0]))
x=unit(np.cross(y,z))
frame=np.stack([x,y,z],axis=1)
def basis(b,t):
    b,t=np.deg2rad([b,t]);sn,cs=np.sin,np.cos
    A=np.array([-sn(b),-cs(b),0]);B=np.array([cs(b)*cs(t),-sn(b)*cs(t),sn(t)])
    return np.stack([A,B,np.cross(A,B)],axis=1)
scale=.91
B=basis(-17,17)
S=basis(39,12)
wrist=np.array([1.20,-1.33,-1.16])
press_wrist=np.array([.697,-.979,-1.445])
reach=np.array([.218,.012,.025])
axis=frame@B.T*scale
# Restrict to the left hand and a short forearm beyond the wrist, excluding helper geometry.
faces=[]
group=None
for line in raw:
    if line.startswith('g '):group=line[2:].strip()
    if group=='body' and line.startswith('f '):
        f=[int(p.split('/')[0])-1 for p in line.split()[1:]]
        if np.min(verts[f,0])>2.88 and np.min(verts[f,2])>.29 and np.max(verts[f,1])<3.7:
            faces.append(f)
used=sorted(set(i for f in faces for i in f))
ix={i:k for k,i in enumerate(used)}
polys=[[ix[i] for i in f] for f in faces]
points=(verts[used]-origin)@axis+wrist
joints={};skin={}
for i,d in enumerate(digits,1):
    segments=[]
    for j in [1,2,3]:
        key=f'finger{i}-{j}'
        segments.append((joint(key)-origin)@axis+wrist)
        skin[f'{d}.{j}']={ix[k]:w for k,w in weights[key+'.L'] if k in ix}
    joints[d]=segments
skin['Wrist']={k:1.-sum(w.get(k,0) for w in skin.values()) for k in range(len(used))}

# Each row is a set of three phalanx directions in head space. The original bone lengths stay fixed.
# There is a separate rest aperture, opposing thumb & index and an open cupping pose.
ready={
 'Thumb':[(-.48,.23,.65),(-.70,.07,.70),(-.78,-.06,.55)],
 'Index':[(-.20,.09,.95),(-.72,.03,.80),(-.93,-.24,-.04)],
 'Middle':[(-.84,.08,.41),(-.40,.12,-.9),(.7,.12,-.66)],
 'Ring':[(-.72,.13,.68),(-.88,.10,-.59),(.04,.16,-1)],
 'Pinky':[(-.66,.04,.72),(-.88,-.01,-.65),(.00,.05,-1)]}
close={
 'Thumb':[(-.67,.31,.72),(-.64,.14,.76),(-.46,.16,.96)],
 'Index':[(-.10,.28,.94),(-.82,.19,.49),(-.84,.018,-1.08)],
 'Middle':[(-.92,.09,.28),(-.24,.1,-.92),(.53,.13,-.86)],
 'Ring':[(-.93,.04,.15),(-.18,.03,-.96),(.44,.10,-.9)],
 'Pinky':[(-.96,-.08,.08),(-.57,-.02,-.91),(.19,.08,-.96)]}
press={
 'Thumb':[(.10,.82,.45),(.05,.55,.65),(-.23,.47,.8)],
 'Index':[(-.09,.12,.98),(-.22,-.04,.99),(-.27,-.09,.96)],
 'Middle':[(-.09,-.15,.97),(-.16,-.07,.96),(-.07,-.06,.99)],
 'Ring':[(-.10,-.14,.96),(-.18,-.015,.98),(-.17,.061,.96)],
 'Pinky':[(-.22,-.15,.96),(-.24,.08,.9),(-.17,.14,.94)]}
def rotations(sign,pose):
    ref=np.diag([sign,1.,1.])
    rot=Matrix((ref@(S@B.T if pose is press else np.eye(3))@ref).tolist()).to_quaternion()
    out={'Wrist':rot}
    for d in digits:
        parent=rot
        for j,(a,b) in enumerate(joints[d]):
            orig=Vector(ref@(b-a))
            target=Vector(ref@np.array(pose[d][j]))
            turn=(parent@orig).rotation_difference(target)@parent
            q=parent.inverted()@turn
            if q.w<0:q.negate()
            out[f'{d}.{j+1}']=q
            parent=turn
    return out
