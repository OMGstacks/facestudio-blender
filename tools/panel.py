"""Session-only sidebar for the FaceStudio launcher. No add-on installation."""
from pathlib import Path
import bpy, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from take import bake,check
from channels import SHAPES,HANDLES,AIM,ANGLES,HAND_PROPS,DANCE_PROPS
from prompt import compile_prompt

DEFAULT="Look away, slowly turn back, raise your left eyebrow, smirk, then wink on the fourth beat"
HANDS_DEFAULT="Pull both cheeks outward, squish my face, release, smile"

def supports_hands(scene):
    rig=scene.objects.get('FaceRig')
    return bool(rig and rig.type=='ARMATURE' and
                all(bone in rig.pose.bones and key in rig.pose.bones[bone]
                    for key,bone in HAND_PROPS.items()))

def reset_controls(rig):
    # Leave the rest transforms of driven hand and finger bones untouched.
    bones=rig.pose.bones
    for name,axis,_ in (*HANDLES.values(),*AIM.values()):
        bones[name].location[axis]=0.
    for name,axis,_ in ANGLES.values():
        bones[name].rotation_euler[axis]=0.
    for key in SHAPES:
        if key not in HANDLES:
            bones['Face'][key]=0.
    for key in DANCE_PROPS:
        if key in bones["Face"]:bones["Face"][key]=0.
    for key,name in HAND_PROPS.items():
        if name in bones and key in bones[name]:
            bones[name][key]=0.

def matches(ctx):
    obj=ctx.scene.objects.get('FaceRig')
    return obj and obj.type=='ARMATURE' and obj.pose.bones.get('Face') and 'Rig version' in ctx.scene

class FACESTUDIO_OT_create(bpy.types.Operator):
    bl_idname='facestudio.create_take'
    bl_label='Create take'
    bl_description='Build a fresh editable action, retaining the preceding action in this file'
    bl_options={'REGISTER','UNDO'}
    @classmethod
    def poll(cls,context):
        return bool(matches(context)) and context.mode in {'OBJECT','POSE'}

    def execute(self,context):
        s=context.scene
        rig=s.objects['FaceRig']
        try:
            shot=compile_prompt(s.studio_prompt,s.studio_tempo)
            check(shot,rig)
        except ValueError as e:
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        if rig.animation_data:
            if rig.animation_data.nla_tracks or rig.animation_data.use_tweak_mode:
                self.report({'ERROR'},'Use a clean rig or exit NLA editing and remove NLA strips in a copy first.')
                return {'CANCELLED'}
            old=rig.animation_data.action
            if old:
                old.use_fake_user=True
                rig.animation_data.action=None
        reset_controls(rig)
        number=1
        while bpy.data.actions.get(f'Take   /   Prompt-{number:02d}'):number+=1
        bake(s,rig,shot,f'Prompt-{number:02d}')
        act=rig.animation_data.action
        act['prompt']=s.studio_prompt
        act['bpm']=s.studio_tempo
        act.use_fake_user=True
        self.report({'INFO'},f'{s.frame_end} frames at {shot["fps"]} fps. Press Space to play.')
        return {'FINISHED'}

class FACESTUDIO_PT_prompt(bpy.types.Panel):
    bl_label='Direct a take'
    bl_idname='FACESTUDIO_PT_prompt'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='FaceStudio'
    @classmethod
    def poll(cls,context):return bool(matches(context))

    def draw(self,context):
        s=context.scene
        layout=self.layout
        layout.label(text="Write actions in order")
        layout.prop(s,'studio_prompt',text='')
        layout.prop(s,'studio_tempo',text='BPM')
        row=layout.row()
        row.scale_y=1.42
        row.operator('facestudio.create_take',icon='ACTION')
        if s.objects['FaceRig'].animation_data and s.objects['FaceRig'].animation_data.action:
            layout.label(text=s.objects['FaceRig'].animation_data.action.name,icon='KEYFRAME_HLT')
            layout.label(text=f'{s.frame_end} frames    /    {s.render.fps} fps')
            layout.operator('screen.animation_play',text='Play or pause',icon='PLAY')
        if s.get('Dance controls'):
            col=layout.box()
            col.label(text='Performance controls',icon='ARMATURE_DATA')
            rig=s.objects['FaceRig']
            for key in DANCE_PROPS:
                col.prop(rig.pose.bones['Face'],'["'+key+'"]',slider=True)
            if 'stageIntensity' in rig:
                col.prop(rig,'["stageIntensity"]',slider=True)
            col.label(text='Tongue needs an open jaw.')
        tips=layout.box()
        tips.label(text='Try a sequence',icon='LIGHT')
        if s.get('Dance controls'):
            tips.label(text='Fish face, raspberry, roll eyes,')
            tips.label(text='kiss, shrug left, scream')
        elif supports_hands(s):
            tips.label(text='Pull both cheeks outward,')
            tips.label(text='squish my face, release, smile')
        else:
            tips.label(text='Look right, blink, nod,')
            tips.label(text='grin, wink left on beat 6')
        tips.separator()
        tips.label(text='Left means character left.')
        tips.label(text='Beat 1 starts at frame 1.')
        tips.label(text='Save to keep your takes.')

def register():
    default=HANDS_DEFAULT if supports_hands(bpy.context.scene) else DEFAULT
    bpy.types.Scene.studio_prompt=bpy.props.StringProperty(name="Direction",default=default)
    bpy.types.Scene.studio_tempo=bpy.props.FloatProperty(name="Tempo",default=120 if bpy.context.scene.get('Dance controls') else 100,min=20,max=400,precision=1)
    bpy.utils.register_class(FACESTUDIO_OT_create)
    bpy.utils.register_class(FACESTUDIO_PT_prompt)
    if not bpy.app.background:
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.show_region_ui=True
                area.tag_redraw()

if __name__=='__main__':register()
