"""Opt-in stronger cheek shapes and matching hand paths for a fresh FaceStudio take."""
import numpy as np


def configure(scene):
    if scene.get("Elastic cheeks"):
        return
    rig = scene.objects['FaceRig']
    keys = scene.objects['ICT.Head'].data.shape_keys.key_blocks
    coords = np.empty((len(keys['Basis'].data), 3), dtype=np.float32)
    keys['Basis'].data.foreach_get('co', coords.ravel())
    def smooth(t):
        a = np.clip(t, 0., 1.)
        return a*a*(3.-2.*a)

    for side, sign in (('L', 1), ('R', -1)):
        x, y, z = coords.T
        x, y = sign*x, -y
        skin = smooth((y-.29)/.48) * smooth(x/.23) * smooth((.19-z)/.22) * smooth((z+.85)/.29)
        skin[9409:] = 0
        def pad(cx, cz, w, h):
            return np.exp(-((x-cx)/w)**2 - ((z-cz)/h)**2)
        def add(name, xyz):
            key = keys[name+'.'+side]
            v = np.empty_like(coords)
            key.data.foreach_get('co', v.ravel())
            v += np.stack(xyz, axis=1) * (sign, 1., 1.)
            key.data.foreach_set('co', v.ravel())

        # Stretch the cheek across a large area while keeping the pinched fold thick.
        fold = skin * pad(.485, -.255, .335, .215)
        add('Pull', (.465*fold, -.035*fold, .043*fold))
        # Compress around the lips, lift the cheek pads and push their volume forward.
        press = skin * smooth((x-.16)/.30) * pad(.56, -.29, .50, .32)
        front = skin * pad(.33, -.33, .225, .195)
        # Follow through to the side of the jaw, tapering off below the temples.
        rim = smooth((x-.445)/.28) * smooth((y-.07)/.48) * pad(.66, -.24, .48, .33)
        rim[9409:] = 0.
        pillow = skin * pad(.39, -.08, .205, .127)
        # Tuck the lateral gum wall inside the compressed skin. Incisors stay fixed.
        gum = np.zeros_like(x)
        gum[14062:17039] = smooth((x[14062:17039]-.14)/.15)
        add('Squish', (-.104*press-.075*rim-.083*gum, -.092*front-.039*pillow+.055*gum,
                       .058*press+.035*rim+.02*pillow))
        for fc in rig.animation_data.drivers:
            if fc.data_path != 'pose.bones["Wrist.'+side+'"].location':
                continue
            extra = [f'{sign}*(.413*p-.106*s*s)', '-.037*p-.113*s*s+.24*s*s*s*(1-s)', '.039*p+.052*s*s']
            fc.driver.expression += '+' + extra[fc.array_index]
    scene.camera.data.lens = 64
    scene.camera.data.shift_y = -.012
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1440
    scene['Elastic cheeks'] = True
    rig.update_tag()
    scene.objects['ICT.Head'].data.update()
