"""One-session control panel for Catch the Light. No add-on installation."""
from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reach_panel as rp
from hand_check import check

CUES=((1,'Start'),(17,'Float'),(49,'Catch'),(73,'Settle'),(97,'Pink'),(121,'Red'),
      (145,'Open'),(169,'Inhale'),(181,'Blow'),(193,'Flash'),(217,'Wink'),(240,'Hold'))
SECTIONS=(('Hand and gaze',(('catch','Palm lock'),('pressure','Finger pressure'),
          ('eyeTrack','Eyes follow'),('headTrack','Head follows'))),
          ('Light and expression',(('glow','Brightness'),('spectrum','Blue / pink / red'),
          ('wash','Studio color'),('pulse','Light accent'),('react','Brow and eyes'),('flare','Flash'))))

class LIGHT_OT_check_hands(bpy.types.Operator):
    bl_idname = 'facestudio.check_hands'
    bl_label = 'Check Hands'
    bl_description = 'Scan the keyed take for hand pose problems and return to this frame'

    @classmethod
    def poll(cls, ctx):
        return bool(rp.rig_in(ctx)) and 'Light Console' in ctx.scene.objects

    def execute(self, ctx):
        scene = ctx.scene
        frame, subframe = scene.frame_current, scene.frame_subframe
        try:
            summary = check(scene)
        except Exception as exc:
            self.report({'ERROR'}, str(exc) or 'Hand check failed. See the console for details.')
            return {'CANCELLED'}
        finally:
            scene.frame_set(frame, subframe=subframe)
        print('Hand check', summary, flush=True)
        self.report({'INFO'}, 'Hand check passed. Check the thumb and fingers in camera view.')
        return {'FINISHED'}


class LIGHT_PT_catch(bpy.types.Panel):
    bl_label='Catch the Light   /   06'
    bl_idname='LIGHT_PT_catch'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Catch Light'
    @classmethod
    def poll(cls,ctx):
        return bool(rp.rig_in(ctx)) and 'Light Console' in ctx.scene.objects
    def draw(self,ctx):
        ui=self.layout
        scene=ctx.scene
        ctrl=scene.objects['Light Console']
        bones=rp.rig_in(ctx).pose.bones
        row=ui.row(align=True)
        row.operator('screen.animation_play',text='Play or pause',icon='PLAY')
        row.prop(scene,'frame_current',text='')
        grid=ui.grid_flow(columns=2,even_columns=True,align=True)
        for f,label in CUES:
            grid.operator('facestudio.jump_reach',text=f'{f}  {label}').frame=f
        ui.operator('facestudio.check_hands', icon='CHECKMARK')
        for title,dials in SECTIONS:
            ui.separator()
            ui.label(text=title)
            col=ui.column(align=True)
            for k,name in dials:rp.slider(col,ctrl,k,name)
        ui.separator()
        ui.label(text='Free flight')
        col=ui.column();col.enabled=ctrl['catch']<.999
        col.prop(scene.objects['Light path'],'location',text='')
        ui.label(text='Right arm and fingers')
        row=ui.row(align=True)
        for key,label in [('Lift','Shoulder'),('Bend','Elbow'),('Reach','Wrist')]:
            rp.select_btn(row,key+'.R',label)
        palm=bones['Reach.R']
        rp.slider(ui,palm,'spread','Spread')
        for d in ('Thumb','Index','Middle','Ring','Pinky'):
            row=ui.row(align=True)
            rp.slider(row,palm,'bend'+d,d)
            rp.slider(row,palm,'fan'+d,'Fan')
        ui.label(text='Hover over a slider and press I to key.')
def register():
    for c in (rp.REACH_OT_jump,rp.REACH_OT_select,LIGHT_OT_check_hands,LIGHT_PT_catch):
        bpy.utils.register_class(c)
    if not bpy.app.background:
        for ar in bpy.context.screen.areas:
            if ar.type=='VIEW_3D':
                ar.spaces.active.show_region_ui=True
                ar.tag_redraw()
if __name__=='__main__':register()
