"""Session-only sidebar for the Reach rig. Does not install an add-on."""
import bpy

SIDES = [('R','Right','Character right, on screen left'), ('L','Left','Character left, on screen right')]
CUES = ((1,'Start'), (73,'Point'), (133,'Fan'), (157,'Open'), (169,'Pinch'),
        (181,'Release'), (215,'Laugh'), (226,'Shrug'), (253,'Wink'), (279,'Cover'))

def rig_in(context):
    rig=context.scene.objects.get('FaceRig')
    if rig and rig.type=='ARMATURE' and rig.pose.bones.get('Reach.R'):
        return rig

class REACH_OT_jump(bpy.types.Operator):
    bl_idname='facestudio.jump_reach'
    bl_label='Go to frame'
    bl_description='Scrub to this moment of the original take'
    frame:bpy.props.IntProperty(min=1,max=288)

    def execute(self,context):
        context.scene.frame_set(self.frame)
        return {'FINISHED'}

class REACH_OT_select(bpy.types.Operator):
    bl_idname='facestudio.select_reach'
    bl_label='Select control'
    bl_description='Select this pose control in the viewport'
    bone:bpy.props.StringProperty()

    @classmethod
    def poll(cls,context):
        return bool(rig_in(context)) and context.mode in {'OBJECT','POSE'}

    def execute(self,context):
        rig=rig_in(context)
        b=rig.data.bones.get(self.bone)
        if not b or b.hide:
            return {'CANCELLED'}
        if context.object!=rig and context.mode=='POSE':
            bpy.ops.object.mode_set(mode='OBJECT')
        if context.mode=='OBJECT':
            for obj in context.selected_objects:
                obj.select_set(False)
            context.view_layer.objects.active=rig
            rig.select_set(True)
            bpy.ops.object.mode_set(mode='POSE')
        for bone in rig.data.bones:
            bone.select=False
        rig.data.bones.active=b
        b.select=True
        return {'FINISHED'}

def select_btn(row, name, text):
    row.operator('facestudio.select_reach',text=text).bone=name

def slider(layout, owner, name, label):
    layout.prop(owner,'["'+name+'"]',text=label,slider=True)

class REACH_PT_main(bpy.types.Panel):
    bl_label='Screen Reach   /   04'
    bl_idname='REACH_PT_main'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Reach'

    @classmethod
    def poll(cls,context):
        return bool(rig_in(context))

    def draw(self,context):
        s=context.scene
        rig=rig_in(context)
        bones=rig.pose.bones
        ui=self.layout
        row=ui.row(align=True)
        row.operator('screen.animation_play',text='Play or pause',icon='PLAY')
        row.prop(s,'frame_current',text='')
        grid=ui.grid_flow(columns=2,even_columns=True,align=True)
        for f,name in CUES:
            grid.operator('facestudio.jump_reach',text=f'{f}  {name}').frame=f
        ui.separator()
        ui.label(text='Character side',icon='ARMATURE_DATA')
        ui.prop(s,'reach_side',expand=True)
        side=s.reach_side
        row=ui.row(align=True)
        for name,label in [('Spine','Spine'),('Chest','Chest'),('Head','Head')]:
            if name in bones:
                select_btn(row,name,label)
        row=ui.row(align=True)
        for name,label in [('Lift','Shoulder'),('Bend','Elbow'),('Reach','Wrist')]:
            select_btn(row,name+'.'+side,label)
        ui.label(text='G to move, R to rotate')
        slider(ui,bones['Face'],'lensFollow','Eye contact')
        slider(ui,rig,'lensPush_'+side,'Reach depth')
        wrist=bones['Reach.'+side]
        col=ui.column(align=True)
        for key in ('point','spread','pinch'):
            slider(col,wrist,key,key.capitalize())
        ui.label(text='Finger adjustments')
        for digit in ('Thumb','Index','Middle','Ring','Pinky'):
            row=ui.row(align=True)
            slider(row,wrist,'bend'+digit,digit)
            slider(row,wrist,'fan'+digit,'Fan')
        ui.label(text='Hover a slider and press I to key.')

def register():
    bpy.types.Scene.reach_side=bpy.props.EnumProperty(name='Side',items=SIDES,default='R')
    for cls in (REACH_OT_jump,REACH_OT_select,REACH_PT_main):
        bpy.utils.register_class(cls)
    if not bpy.app.background:
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.show_region_ui=True
                area.tag_redraw()

if __name__=='__main__':
    register()
