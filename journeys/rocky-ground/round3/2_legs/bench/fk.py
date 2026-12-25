"""foot landings from the recorded joint angles of my own reports"""
import numpy as np
from math import *
def qR(q):
    w,x,y,z=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0)
    return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],-1),np.stack([2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],-1),np.stack([2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1)],-2)
def ax(a,k):
    q=np.zeros((len(a),4)); q[:,0]=np.cos(a/2); q[:,1+k]=np.sin(a/2); return qR(q)
def foot(q,left):
    s=1 if left else -1; j=q[:,7:13] if left else q[:,13:19]
    R=qR(q[:,3:7]); p=q[:,:3].copy()
    def tr(v): nonlocal p; p=p+R@np.array(v)
    def rot(M): nonlocal R; R=R@M
    c=qR(np.array([[0.996179,0,-0.0873386,0]])); d=qR(np.array([[0.996179,0,0.0873386,0]]))
    tr([0,s*.064452,-.1027]); rot(ax(j[:,0],1)); tr([0,s*.052,-.030465]); rot(c); rot(ax(j[:,1],0))
    tr([.025001,0,-.12412]); rot(ax(j[:,2],2)); tr([-.078273,s*.0021489,-.17734]); rot(d); rot(ax(j[:,3],1))
    tr([0,-s*9.4e-5,-.30001]); rot(ax(j[:,4],1)); tr([0,0,-.017558]); rot(ax(j[:,5],0)); tr([.035,0,-.03])
    return p, np.arctan2(R[:,1,0],R[:,0,0])
def yaw(q): 
    R=qR(q[:,3:7]); return np.arctan2(R[:,1,0],R[:,0,0])
def landings(q,fps):
    out=[]
    for L in (1,0):
        p,h=foot(q,L); v=np.linalg.norm(np.gradient(p[:,:2],axis=0),axis=1)*fps
        still=v<0.12
        i=0
        while i<len(still):
            if still[i]:
                k=i
                while k<len(still) and still[k]: k+=1
                if k-i>=4: out.append((i/fps,L,*np.median(p[i:k,:2],0),np.median(p[i:k,2]),np.median(h[i:k]),k/fps))
                i=k
            i+=1
    return sorted(out)
