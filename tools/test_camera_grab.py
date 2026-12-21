"""Read-only Blender checks for lens framing, wrist targets, relative contacts and packed score."""
import bpy,math,sys
from mathutils import Vector
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
from check_performance import verify_file, verify_panel
import grab_panel

def open_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(root/path), use_scripts=False)
    s=bpy.context.scene
    assert s.camera.parent.name=='Optical axis'
    assert s.camera.parent.parent.name=='Camera Grip'
    assert s.render.fps==24 and s.frame_end==240
    s.frame_set(1)
    return s
def conditions(s):
    r=s.objects['FaceRig'];cam=s.camera
    assert not [c.data_path for o in (r,cam.parent) for c in o.animation_data.drivers if not c.is_valid]
    for side in 'RL':
        w=r.pose.bones['Reach.'+side]
        assert 'cameraGrip' in w and w.constraints['Grab the camera'].target==s.objects['Grip socket.'+side]
def test():
    s=open_scene('FaceStudio-Camera.blend');conditions(s)
    verify_file(s)
    r=s.objects['FaceRig']
    s.objects['Camera Grip']['roll']=13.5
    r.pose.bones['Reach.L']['cameraGrip']=1.
    r.update_tag();s.objects['Camera Grip'].update_tag()
    bpy.context.view_layer.update()
    assert abs(math.degrees(s.camera.parent.rotation_euler.y)-13.5)<.01
    assert (r.pose.bones['Reach.L'].head-s.objects['Grip socket.L'].matrix_world.translation).length < .001
    assert r.pose.bones['Reach.R'].constraints['Grab the camera'].influence==0
    s=open_scene('examples/CameraGrab.blend');conditions(s)
    verify_file(s,'camera-grab.json')
    r=s.objects['FaceRig'];cam=s.camera
    assert sorted(m.frame for m in s.timeline_markers)==list(range(1,241,12))
    t,=[a for a in s.sequence_editor.strips if a.type=='SOUND']
    assert t.frame_final_start==1 and t.frame_final_duration==240 and t.sound.packed_file
    errors=[];elbows=[];prior={};slip=[];base={};rot=[];taps=[];count=0
    for f in range(1,241):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        p=r.evaluated_get(dg).pose.bones
        cam_inv=cam.matrix_world.inverted()
        assert abs(cam.data.lens-34.4)<.001
        rot.append(round(math.degrees(cam.parent.rotation_euler.y),4))
        if 195<=f<=210:
            xyz=world_to_camera_view(s,cam,p['Grip.Index.3.R'].tail)
            taps.append((xyz.z,f,xyz.x,xyz.y))
        for side in 'RL':
            w=p['Reach.'+side];hand=p['Palm.'+side];elbow=p['Fore.'+side].head.copy()
            errors.append(((w.head-hand.head).length,f,side))
            if side in prior:elbows.append(((elbow-prior[side]).length,f,side))
            prior[side]=elbow
            locked=(85<=f<=181 or 222<=f<=224) if side=='R' else 91<=f<=224
            if locked:
                count+=1
                assert w['cameraGrip']>.99999 and w.constraints['Grab the camera'].influence>.99999
                socket=s.objects['Grip socket.'+side].matrix_world
                assert (socket.translation-w.head).length<.001
                for digit in ('Thumb','Index','Middle','Ring','Pinky'):
                    tip=cam_inv@p['Grip.'+digit+'.3.'+side].tail
                    nominal=base.setdefault((side,digit),tip)
                    slip.append(((nominal-tip).length,f,side,digit))
        if f in (119,121,151,163,181,205,217,235,240):
            print('CUE',f,'roll',rot[-1],'dolly',round(s.objects['Camera Grip']['dolly'],3))
    print('WORST',max(errors),'STEP',max(elbows),'SLIP',max(slip),'locked wrist frames',count,flush=True)
    print('TAP',min(taps),flush=True)
    assert max(errors)[0]<.001 and max(elbows)[0]<.62 and max(slip)[0]<.001
    z,f,x,y=min(taps)
    assert f==205 and abs(x-.5)<.09 and abs(y-.5)<.09
    assert min(rot)<-18 and rot[180]==0 and abs(rot[-1])<.001
    assert (cam.matrix_world.translation-Vector((0,-7.18,.36))).length<.005
    verify_panel(grab_panel)
    print('PASS 05 • 240 frames, two sockets, tap and dolly')
if __name__=='__main__':test()
