"""Pure geometry shared by picture and sound (no Blender). Metres. Oshodi: road along +Y at the origin. Bridge set: B(s,x,z)."""
import math
BX,BY=6000.,0.; R=1000.; ARC=1300.; ZD=7.5     # bridge: straight, one huge left-hand curve, straight again
def B(s,x=0,z=0):
    """s metres along our deck, x metres to the right of its centre, z above the road."""
    a=max(0,min(ARC,s))/R; c,q=math.cos(a),math.sin(a); e=s-max(0,min(ARC,s))
    return (BX+R*c-R-q*e+c*x, BY+R*q+c*e+q*x, ZD+z)
def Byaw(s): return max(0,min(ARC,s))/R
OTHER=-17.6      # centre of the second deck
def ramp(u,x=0,z=0):
    """Upper ramp: leaves the second deck side, climbs, crosses over ours, u in metres from -260 to 260. It crosses at u=0 above s=-330."""
    a=u/190.; r=190.; cx,cy=BX,BY-330.   # arc through the crossing point, heading from right-behind to left-ahead
    h=math.radians(52); px=cx-r*(math.cos(h)-math.cos(h+a)); py=cy+r*(math.sin(h+a)-math.sin(h)); yaw=h+a
    zz=ZD+7.2*math.exp(-(u/150.)**4)
    return (px+math.cos(yaw)*x, py+math.sin(yaw)*x, zz+z)
