"""Bake an editable take on the clean FaceStudio rig, optionally rendering a preview."""
import argparse, json, math, sys, re
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from channels import ROOT, LIMITS, HANDLES, AIM, ANGLES, HAND_PROPS
from prompt import compile_prompt

def num(n,field,lo,hi):
    if isinstance(n,bool) or not isinstance(n,(int,float)) or not math.isfinite(n) or not lo<=n<=hi:
        raise ValueError(f'{field} must be a finite number between {lo} and {hi}, got {n!r}')
    return n

def check(shot,rig=None):
    if shot.get("cheek_style", "standard") not in ("standard", "elastic"):
        raise ValueError("Use standard or elastic for cheek_style.")
    if shot.get('cheek_style') == 'elastic' and rig is not None:
        if any(name not in rig.pose.bones for name in ('Hand.L','Hand.R')):
            raise ValueError('Elastic cheeks require the hands master.')
    fps=num(shot['fps'],'fps',1,120)
    if not isinstance(fps,int): raise ValueError("Use integer fps.")
    duration=num(shot['duration'],'duration',1/fps,3600)
    last=round(duration*fps)
    positions={}
    for key in shot['keys']:
        t=num(key['t'],'time',0,duration)
        frame=min(last,1+round(t*fps))
        for channel,x in key['v'].items():
            if channel not in LIMITS: raise ValueError(f"Unknown channel {channel}")
            track=positions.setdefault(channel,{})
            if frame in track: raise ValueError(f"Duplicate {channel} at frame {frame}")
            track[frame]=num(x,channel,*LIMITS[channel])
    if not positions: raise ValueError('Empty shot')
    if rig is not None:
        for channel in positions.keys() & HAND_PROPS.keys():
            controller = rig.pose.bones.get(HAND_PROPS[channel])
            if controller is None or channel not in controller:
                raise ValueError(f'{channel} requires FaceStudio-Hands.blend. Open a fresh hands session.')
    for track in positions.values():track.setdefault(1,0.)
    return fps,last,positions

def master_for(shot):
    hands=ROOT/'FaceStudio-Hands.blend'
    if hands.is_file():return hands
    _,_,channels=check(shot)
    if channels.keys() & HAND_PROPS.keys() or shot.get('cheek_style') == 'elastic':
        raise FileNotFoundError('This gesture needs FaceStudio-Hands.blend beside FaceStudio.blend.')
    return ROOT/'FaceStudio.blend'

def bake(s,rig,shot,name):
    fps,last,channels=check(shot,rig)
    if rig.animation_data and rig.animation_data.action: raise ValueError('Load a clean FaceStudio rig first.')
    if shot.get('cheek_style') == 'elastic' and not s.get('Elastic cheeks'):
        from elastic import configure
        configure(s)
    s.render.fps=fps;s.render.fps_base=1
    s.frame_start=1;s.frame_end=last
    # One object action keeps each channel editable in the Dope Sheet and Graph Editor.
    bones=rig.pose.bones
    for channel,track in channels.items():
        if channel in ANGLES:
            b,index,factor=ANGLES[channel];prop='rotation_euler'
        elif channel in HANDLES or channel in AIM:
            b,index,factor=(AIM if channel in AIM else HANDLES)[channel];prop='location'
        else:
            b=HAND_PROPS.get(channel,'Face');index=-1;factor=1.;prop='["'+channel+'"]'
        bone=bones[b]
        for frame,x in sorted(track.items()):
            if index==-1:bone[channel]=float(x)
            else:getattr(bone,prop)[index]=factor*x
            if not bone.keyframe_insert(data_path=prop,index=index,frame=frame,group=b):
                raise RuntimeError(f'Could not key {channel} at {frame}')
    act=rig.animation_data.action
    act.name='Take   /   '+name
    for curve in act.fcurves:
        curve.extrapolation='CONSTANT'
        for pt in curve.keyframe_points:
            pt.interpolation='BEZIER'
            pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
        curve.update()
    for marker in shot.get('markers',[]):
        s.timeline_markers.new(marker['label'],frame=min(last,1+round(marker['t']*fps)))
    bpy.data.texts.new('Direction.json').write(json.dumps(shot,ensure_ascii=False,indent=2))
    s['Direction']=shot.get('prompt','')
    s.render.filepath='//frames/'+name+'_'
    s.frame_set(1)
    bpy.context.view_layer.update()
    print(f'Baked {len(channels)} channels over {last} frames at {fps} fps.')

def preview(s,output):
    # These preview settings are temporary. The saved take stays at portrait resolution.
    s.render.resolution_x=480;s.render.resolution_y=640 if s.get('Elastic cheeks') else 600
    s.render.resolution_percentage=100
    s.render.use_persistent_data=True
    s.cycles.samples=5;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1
    for o in s.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF':m.render_levels=1
    s.render.image_settings.file_format='FFMPEG'
    s.render.ffmpeg.format='MPEG4'
    s.render.ffmpeg.codec='H264'
    s.render.ffmpeg.constant_rate_factor='HIGH'
    s.render.ffmpeg.ffmpeg_preset='GOOD'
    s.render.ffmpeg.audio_codec='NONE'
    s.render.filepath=str(output)
    if 'FINISHED' not in bpy.ops.render.render(animation=True):raise RuntimeError('Render stopped')

def main(args):
    p=argparse.ArgumentParser()
    p.add_argument('name')
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument('--shot',type=Path)
    source.add_argument('--prompt')
    p.add_argument('--bpm',type=float,default=100)
    p.add_argument('--preview',action='store_true')
    a=p.parse_args(args)
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,60}',a.name):
        p.error('Use a short take name with letters, numbers, underscores or hyphens.')
    shot=json.loads(a.shot.read_text()) if a.shot else compile_prompt(a.prompt,a.bpm)
    dest=ROOT/'output'/a.name
    dest.parent.mkdir(exist_ok=True)
    if any(dest.with_suffix(suffix).exists() for suffix in ('.blend','.json','.mp4')):
        raise FileExistsError(f'Take {a.name} exists. Choose another name.')
    if not bpy.app.background:raise RuntimeError("Use a new Blender background process.")
    bpy.ops.wm.open_mainfile(filepath=str(master_for(shot)),load_ui=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene
    bake(s,s.objects['FaceRig'],shot,a.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.with_suffix('.blend')),compress=True)
    dest.with_suffix('.json').write_text(json.dumps(shot,indent=2,ensure_ascii=False)+'\n')
    if a.preview:preview(s,dest.with_suffix('.mp4'))

if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
