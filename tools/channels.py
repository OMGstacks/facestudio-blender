"""Animation channel definitions. World axes are X to camera right, Z up, Y into scene."""
from math import radians
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "source" / "ICT-FaceKit" / "FaceXModel"
# The rig and shot files work independently of the source OBJ directory.
SHAPES = """browDown_L browDown_R browInnerUp_L browInnerUp_R browOuterUp_L browOuterUp_R
cheekPuff_L cheekPuff_R cheekSquint_L cheekSquint_R eyeBlink_L eyeBlink_R
eyeLookDown_L eyeLookDown_R eyeLookIn_L eyeLookIn_R eyeLookOut_L eyeLookOut_R
eyeLookUp_L eyeLookUp_R eyeSquint_L eyeSquint_R eyeWide_L eyeWide_R
jawForward jawLeft jawOpen jawRight mouthClose mouthDimple_L mouthDimple_R
mouthFrown_L mouthFrown_R mouthFunnel mouthLeft mouthLowerDown_L mouthLowerDown_R
mouthPress_L mouthPress_R mouthPucker mouthRight mouthRollLower mouthRollUpper
mouthShrugLower mouthShrugUpper mouthSmile_L mouthSmile_R mouthStretch_L mouthStretch_R
mouthUpperUp_L mouthUpperUp_R noseSneer_L noseSneer_R""".split()
LIMITS = {n:(0.,1.) for n in SHAPES}
LIMITS.update(yaw=(-50,50), pitch=(-28,28), roll=(-30,30), lookX=(-1,1), lookY=(-1,1))
# The hands master stores one set of properties on each side's control bone.
HAND_PROPS = {}
for side in 'LR':
    for action in ('handRaise', 'handPinch', 'cheekPull', 'faceSquish',
                   'curlIndex', 'curlMiddle', 'curlRing', 'curlPinky', 'curlThumb'):
        key = action + '_' + side
        HAND_PROPS[key] = 'Hand.' + side
        LIMITS[key] = (-1., 1.) if action.startswith('curl') else (0., 1.)
# Main handles are real pose bone transforms. Remaining face shapes use Face custom properties.
HANDLES={'jawOpen':('Jaw',2,-.34),'jawForward':('Jaw',1,-.06),
         'mouthPucker':('Lips',1,-.13),'mouthFunnel':('Lips',2,-.07)}
for side, sign in [('L',1),('R',-1)]:
    for channel, bone, axis, travel in [
        ('browInnerUp','Brow.In',2,.085),('browOuterUp','Brow.Out',2,.092),
        ('browDown','Brow.In',0,-sign*.035),('eyeBlink','Lid',2,-.085),
        ('eyeSquint','Lid',0,-sign*.035),('cheekSquint','Cheek',2,.055),
        ('cheekPuff','Cheek',0,sign*.06),('mouthSmile','Corner',2,.115),
        ('mouthStretch','Corner',0,sign*.10),('mouthUpperUp','Lip.Top',2,.068),
        ('mouthLowerDown','Lip.Base',2,-.07),('noseSneer','Nose',2,.04)]:
        HANDLES[channel+'_'+side]=(bone+'.'+side,axis,travel)
AIM={'lookX':('Gaze',0,.32),'lookY':('Gaze',2,.20)}
ANGLES={'pitch':('Head',0,-radians(1)),'roll':('Head',1,radians(1)),'yaw':('Head',2,radians(1))}

# Independent performance channels on the Face bone of the dance master.
DANCE_PROPS = ('tongueOut', 'eyeRoll', 'kiss', 'tongueCurl', 'tongueSide', 'cheekSuck_L', 'cheekSuck_R', 'shoulder_L', 'shoulder_R')
for key in DANCE_PROPS:
    LIMITS[key] = (0.,1.) if key.startswith('cheekSuck') or key in ('tongueOut','eyeRoll','kiss') else (-1.,1.)
