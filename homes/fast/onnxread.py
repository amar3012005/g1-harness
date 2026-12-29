"""small reader for .onnx files (protobuf wire format), so that no extra package is needed"""
import struct, numpy as np
def fields(b):
    i=0; n=len(b)
    def v():
        nonlocal i; r=s=0
        while True:
            c=b[i]; i+=1; r|=(c&127)<<s; s+=7
            if c<128: return r
    while i<n:
        k=v(); f,w=k>>3,k&7
        if w==0: yield f,v()
        elif w==2: l=v(); yield f,b[i:i+l]; i+=l
        elif w==5: yield f,struct.unpack("<f",b[i:i+4])[0]; i+=4
        elif w==1: yield f,struct.unpack("<d",b[i:i+8])[0]; i+=8
def sg(x): return x-(1<<64) if x>>63 else x
def packed(x):
    if isinstance(x,int): return [sg(x)]
    r=[];a=s=0
    for c in x:
        a|=(c&127)<<s; s+=7
        if c<128: r.append(sg(a)); a=s=0
    return r
def tensor(b):
    D=[];name="";raw=None;t=1;fl=[];i6=[]
    for f,x in fields(b):
        if f==1: D+=packed(x)
        elif f==2: t=x
        elif f==4: fl.append(np.frombuffer(x,np.float32) if not isinstance(x,float) else np.float32([x]))
        elif f==7: i6+=packed(x)
        elif f==8: name=bytes(x).decode()
        elif f==9: raw=x
    ty={1:np.float32,7:np.int64,6:np.int32,9:np.bool_,11:np.float64}[t]
    a=np.frombuffer(raw,ty) if raw is not None else np.concatenate(fl) if fl else np.array(i6,ty)
    return name,a.reshape(D)
def load(p):
    g=next(x for f,x in fields(memoryview(open(p,"rb").read())) if f==7); N=[];T={};I=[];O=[]
    for f,x in fields(g):
        if f==1:
            n=dict(i=[],o=[],op="",a={})
            for f2,y in fields(x):
                if f2==1:n["i"].append(bytes(y).decode())
                elif f2==2:n["o"].append(bytes(y).decode())
                elif f2==4:n["op"]=bytes(y).decode()
                elif f2==5:
                    k=None;val=None
                    for f3,z in fields(y):
                        if f3==1:k=bytes(z).decode()
                        elif f3==2:val=z
                        elif f3==3:val=sg(z)
                        elif f3==4:val=bytes(z)
                        elif f3==5:val=tensor(z)[1]
                        elif f3==8:val=(val or [])+packed(z)
                    n["a"][k]=val
            N.append(n)
        elif f==5:k,a=tensor(x);T[k]=a
        elif f in(11,12):(I if f==11 else O).append(next(bytes(y).decode() for f2,y in fields(x) if f2==1))
    return N,T,[i for i in I if i not in T],O
