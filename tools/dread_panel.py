"""On-demand sidebar for Don't Turn Around, installed only for this session."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dread_rig import DIALS
from dread_check import check
from reach_panel import REACH_OT_jump

CUES = [(1,'Smile'),(48,'Still'),(49,'Eyes'),(54,'Lead'),(55,'Head'),(97,'Freeze'),(121,'Knock II'),(169,'Recoil'),(171,'Lamp'),(176,'Scream'),(193,'Silence'),(206,'Look back'),(217,'Smirk'),(229,'Hold')]

class DREAD_OT_scan(bpy.types.Operator):
    bl_idname="facestudio.check_suspense"
    bl_label="Check performance"
    bl_description="Scan the keyed performance and return to this frame. Use after inserting keys"
    def execute(self,ctx):
        try:
            scan=check(ctx.scene)
        except Exception as e:
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        print('Suspense review',scan)
        self.report({'INFO'},'240 frames passed. Check the rendered eyes and expression too.')
        return {'FINISHED'}

class DREAD_PT_panel(bpy.types.Panel):
    bl_idname='VIEW3D_PT_dread'
    bl_label="07    /    Don’t Turn Around"
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Suspense'
    @classmethod
    def poll(cls,ctx):return "Suspense" in ctx.scene.objects
    def draw(self,ctx):
        ui=self.layout
        s=ctx.scene
        c=s.objects['Suspense']
        row=ui.row(align=True)
        row.operator('screen.animation_play',text='Play or pause')
        row.prop(s,'frame_current',text='')
        grid=ui.grid_flow(columns=2,even_columns=True,align=True)
        for f,label in CUES:
            grid.operator('facestudio.jump_reach',text=f'{f}  {label}').frame=f
        for k,(name,tip) in DIALS.items():
            if k in ('pupils','breath','flicker'):
                ui.separator()
                ui.label(text={'pupils':'Eyes and lips','breath':'Breath and posture','flicker':'Lighting'}[k])
            ui.prop(c,'["'+k+'"]',text=name,slider=True)
        ui.label(text='Hover a slider and press I to key.')
        ui.label(text='Use F12 for pupils and lighting.')
        ui.operator('facestudio.check_suspense',icon='CHECKMARK')

def register():
    for cls in (REACH_OT_jump,DREAD_OT_scan,DREAD_PT_panel):
        bpy.utils.register_class(cls)
    if not bpy.app.background:
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':area.spaces.active.show_region_ui=True
if __name__=='__main__':register()
