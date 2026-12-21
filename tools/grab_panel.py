"""Session-only Camera Grab sidebar. No add-on installation required."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reach_panel as rp

CUES=((1,'Start'),(33,'Lean'),(85,'Grip R'),(91,'Grip L'),(121,'Roll'),(151,'Shake 1'),
      (163,'Shake 2'),(181,'Level'),(205,'Tap'),(217,'Wink'),(223,'Push'),(240,'Settle'))
LABELS=(('truck','Slide'),('dolly','Dolly'),('lift','Height'),('pitch','Pitch °'),('pan','Pan °'),('roll','Roll °'))

class GRAB_PT_camera(bpy.types.Panel):
    bl_label='Camera Grab   /   05'
    bl_idname='GRAB_PT_camera'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Camera Grab'

    @classmethod
    def poll(cls,ctx):
        return bool(rp.rig_in(ctx)) and 'Camera Grip' in ctx.scene.objects

    def draw(self,ctx):
        ui=self.layout
        s=ctx.scene
        bones=rp.rig_in(ctx).pose.bones
        root=s.objects['Camera Grip']
        row=ui.row(align=True)
        row.operator('screen.animation_play',text='Play or pause',icon='PLAY')
        row.prop(s,'frame_current',text='')
        grid=ui.grid_flow(columns=2,even_columns=True,align=True)
        for f,label in CUES:
            grid.operator('facestudio.jump_reach',text=f'{f}  {label}').frame=f
        ui.separator()
        ui.label(text='Point of view',icon='CAMERA_DATA')
        col=ui.column(align=True)
        for key,label in LABELS:
            rp.slider(col,root,key,label)
        ui.separator()
        ui.label(text='Grip strength',icon='CONSTRAINT_BONE')
        for side,label in [('R','Right hand'),('L','Left hand')]:
            rp.slider(ui,bones['Reach.'+side],'cameraGrip',label)
        rp.slider(ui,bones['Face'],'lensFollow','Eye contact')
        ui.separator()
        ui.label(text='Fingers and arm',icon='ARMATURE_DATA')
        ui.prop(s,'reach_side',expand=True)
        side=s.reach_side
        row=ui.row(align=True)
        for key,label in [('Lift','Shoulder'),('Bend','Elbow'),('Reach','Wrist')]:
            rp.select_btn(row,key+'.'+side,label)
        hand=bones['Reach.'+side]
        for key in ('point','spread','pinch'):
            rp.slider(ui,hand,key,key.capitalize())
        for digit in ('Thumb','Index','Middle','Ring','Pinky'):
            row=ui.row(align=True)
            rp.slider(row,hand,'bend'+digit,digit)
            rp.slider(row,hand,'fan'+digit,'Fan')
        ui.label(text='Hover and press I to key a value.')

def register():
    bpy.types.Scene.reach_side=bpy.props.EnumProperty(name='Character side',items=rp.SIDES,default='R')
    for cls in (rp.REACH_OT_jump,rp.REACH_OT_select,GRAB_PT_camera):
        bpy.utils.register_class(cls)
    if not bpy.app.background:
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.show_region_ui=True
                area.tag_redraw()

if __name__=='__main__':
    register()
