"""Intel Open Image Denoise that ships inside bpy, called directly: one light group at a time"""
import ctypes as C,glob,os,numpy as np
import bpy
import numpy; _d=os.path.join(os.path.dirname(os.path.dirname(numpy.__file__)),'bpy','lib'); _l=C.CDLL(os.path.join(_d,'libOpenImageDenoise.so.2')); P=C.c_void_p
for n,r,a in (('oidnNewDevice',P,[C.c_int]),('oidnCommitDevice',None,[P]),('oidnNewFilter',P,[P,C.c_char_p]),('oidnSetSharedFilterImage',None,[P,C.c_char_p,P,C.c_int]+[C.c_size_t]*5),('oidnSetFilterBool',None,[P,C.c_char_p,C.c_bool]),('oidnCommitFilter',None,[P]),('oidnExecuteFilter',None,[P]),('oidnGetDeviceError',C.c_int,[P,C.POINTER(C.c_char_p)]),('oidnReleaseFilter',None,[P])):
    f=getattr(_l,n); f.restype=r; f.argtypes=a
_dev=_l.oidnNewDevice(1); _l.oidnCommitDevice(_dev)
def denoise(col,alb=None,nrm=None):
    col=np.ascontiguousarray(col,np.float32); out=np.empty_like(col); h,w=col.shape[:2]; f=_l.oidnNewFilter(_dev,b'RT'); keep=[]
    for n,a in ((b'color',col),(b'albedo',alb),(b'normal',nrm),(b'output',out)):
        if a is None: continue
        a=a if a is out else np.ascontiguousarray(a,np.float32); keep.append(a); _l.oidnSetSharedFilterImage(f,n,a.ctypes.data_as(P),3,w,h,0,0,0)
    _l.oidnSetFilterBool(f,b'hdr',True); _l.oidnCommitFilter(f); _l.oidnExecuteFilter(f); e=C.c_char_p(); c=_l.oidnGetDeviceError(_dev,C.byref(e)); _l.oidnReleaseFilter(f)
    if c: raise RuntimeError(e.value)
    return out
