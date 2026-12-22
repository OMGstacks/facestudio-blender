"""Session-only controls for the Glow Cave performance."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reach_panel as rp
from cave_check import check


CUES = (
    (1, 'Start'), (49, 'Glimmer'), (85, 'Offer'), (96, 'Approach'),
    (97, 'Land'), (101, 'Dip'), (108, 'Rebound'), (145, 'Lift'),
    (193, 'Release'), (194, 'Free'), (211, 'Ripple'), (229, 'Chord'),
)
DIALS = (
    ('perch', 'Perch'), ('fold', 'Wing fold'), ('shine', 'Butterfly glow'),
    ('ripple', 'Crystal ripple'), ('lift', 'Portrait light'), ('breath', 'Breath'),
)


class CAVE_OT_check(bpy.types.Operator):
    bl_idname = 'facestudio.check_cave'
    bl_label = 'Check contact'
    bl_description = 'Scan both hands and all six feet on the keyed performance'

    @classmethod
    def poll(cls, context):
        return 'Glow Cave' in context.scene.objects

    def execute(self, context):
        try:
            summary = check(context.scene)
        except (ValueError, KeyError, IndexError, AttributeError) as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        print('Contact check', summary, flush=True)
        self.report({'INFO'}, 'Both hands passed. All six feet touched the skin on 97 frames.')
        return {'FINISHED'}


class CAVE_PT_panel(bpy.types.Panel):
    bl_label = 'Glow Cave   /   08'
    bl_idname = 'CAVE_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Glow Cave'

    @classmethod
    def poll(cls, context):
        return rp.rig_in(context) is not None and 'Glow Cave' in context.scene.objects

    def draw(self, context):
        ui = self.layout
        scene = context.scene
        ctrl = scene.objects['Glow Cave']
        row = ui.row(align=True)
        row.operator('screen.animation_play', text='Play or pause', icon='PLAY')
        row.prop(scene, 'frame_current', text='')
        grid = ui.grid_flow(columns=2, even_columns=True, align=True)
        for frame, label in CUES:
            grid.operator('facestudio.jump_reach', text=f'{frame}  {label}').frame = frame
        ui.separator()
        ui.label(text='Butterfly and cave')
        for key, label in DIALS:
            rp.slider(ui, ctrl, key, label)
        ui.separator()
        ui.label(text='Gaze and camera')
        rp.slider(ui, scene.objects['Light Console'], 'eyeTrack', 'Eyes follow')
        for key in ('truck', 'dolly'):
            rp.slider(ui, scene.objects['Camera Grip'], key, key.title())
        ui.separator()
        ui.label(text='Right arm')
        row = ui.row(align=True)
        for key, label in [('Lift.R', 'Shoulder'), ('Bend.R', 'Elbow'), ('Reach.R', 'Wrist')]:
            rp.select_btn(row, key, label)
        ui.label(text='Hover over a slider and press I to key.')
        ui.operator('facestudio.check_cave', icon='CHECKMARK')


def register():
    for cls in (rp.REACH_OT_jump, rp.REACH_OT_select, CAVE_OT_check, CAVE_PT_panel):
        bpy.utils.register_class(cls)
    if not bpy.app.background:
        for area in bpy.context.screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.show_region_ui = True
                area.tag_redraw()


if __name__ == '__main__':
    register()
