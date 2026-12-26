"""Surface-oriented stylized hair section frames for an already authored curve.
Caller samples a native Blender Curve with distinct controls and selects a
meaningful head centre or a surface-normal reference. Never generates a
hairstyle or transforms unrelated geometry.
"""
import numpy as np
def frames(samples,center,tilt=None):
    p=np.asarray(samples,float);c=np.asarray(center,float)
    if p.ndim!=2 or p.shape[1]!=3 or len(p)<3:raise ValueError('at least three XYZ samples required')
    t=np.gradient(p,axis=0);length=np.linalg.norm(t,axis=1)
    if np.any(length<1e-9):raise ValueError('degenerate tangent')
    t/=length[:,None];r=p-c;r-=np.sum(r*t,axis=1)[:,None]*t
    l=np.linalg.norm(r,axis=1)
    if np.any(l<1e-9):raise ValueError('radial direction parallel to tangent; choose explicit frame')
    r/=l[:,None];w=np.cross(t,r);w/=np.linalg.norm(w,axis=1)[:,None]
    if tilt is not None:
        k=np.asarray(tilt,float)
        if k.shape!=(len(p),):raise ValueError('tilt count mismatch')
        cc,ss=np.cos(k)[:,None],np.sin(k)[:,None];w,r=w*cc+r*ss,r*cc-w*ss
    return t,w,r
def loft(samples,center,width,depth,section,tilt=None):
    p=np.asarray(samples,float);w=np.asarray(width,float);d=np.asarray(depth,float);s=np.asarray(section,float)
    if w.shape!=(len(p),) or d.shape!=(len(p),) or np.any(w<=0) or np.any(d<=0):raise ValueError('positive per-sample width/depth required')
    if s.ndim!=2 or s.shape[1]!=2 or len(s)<3:raise ValueError('valid closed profile required')
    t,l,r=frames(p,center,tilt)
    vertices=p[:,None,:]+l[:,None,:]*s[None,:,0,None]*w[:,None,None]+r[:,None,:]*s[None,:,1,None]*d[:,None,None]
    n=len(s);f=[]
    for i in range(len(p)-1):
        for k in range(n):f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    return vertices.reshape(-1,3),f
