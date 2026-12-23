"""the picture's camera: the reader's eye in the chair, held level so that upright things stay upright, with the lens shifted down like an architectural photograph.
view(J) -> R (columns: right, up, back), eye, vertical field of view in degrees, shift of the picture centre (tangent units)"""
import numpy as np, math
TOP,BOTTOM=.53,.70      # tangent of the angle above and below the horizon that the picture shows
def view(J):
    m=np.array(J['cam']['m']).reshape(4,4).T; f=-m[:3,2]; f=np.array([f[0],0.,f[2]]); f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r)
    return np.stack([r,np.cross(r,f),-f],1),m[:3,3],2*math.degrees(math.atan((TOP+BOTTOM)/2)),(TOP-BOTTOM)/2
def matrix(J,W,H,near=.05,far=200.):
    """projection x view, column major like three.js"""
    R,o,fov,sy=view(J); t=math.tan(math.radians(fov)/2); P=np.array([[H/W/t,0,0,0],[0,1/t,sy/t,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]]); V=np.eye(4); V[:3,:3]=R.T; V[:3,3]=-R.T@o; return P@V
def pixel(M,W,H,p):
    c=M@np.array([*p,1.])
    if c[3]<=0: return [-9999.,-9999.]      # behind the reader
    return [round(float((c[0]/c[3]+1)/2*W),1),round(float((1-c[1]/c[3])/2*H),1)]
