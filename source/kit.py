import ctypes as C, numpy as np, math, functools
import cv2, sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
L=C.CDLL(os.path.join(HERE,'librender.so')); L.r_init()
F=lambda a:np.ascontiguousarray(a,np.float32)
P=lambda a:a.ctypes.data_as(C.c_void_p)
# ---------- colour
def lin(h):
    if isinstance(h,str): c=np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255
    else: return np.array(h,float)
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
COB='#2136CF';INK='#0B1240';PAPER='#F4F5FF';MARI='#FFB81F';CORAL='#FF6A4C';MINT='#2FD3AE';LILAC='#B29EFF';SKY='#79C2FF';PEACH='#FFD3C2';PLUM='#6B1F4A'
# ---------- matrices
def T(x=0,y=0,z=0): m=np.eye(4);m[:3,3]=(x,y,z);return m
def S(x=1,y=None,z=None):
    if y is None:y=z=x
    return np.diag([x,y,z,1.])
def R(ax,deg):
    a=math.radians(deg);c,s=math.cos(a),math.sin(a);m=np.eye(4)
    i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[ax];m[i,i]=m[j,j]=c;m[i,j]=-s;m[j,i]=s;return m
def RX(d):return R('x',d)
def RY(d):return R('y',d)
def RZ(d):return R('z',d)
# ---------- meshes
class Pool: ids={};second=False;dyn={}
def mesh(v,n,t,uv=None,id=-1):
    v=F(v);n=F(n);t=np.array(t,np.int64).reshape(-1,3)
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);bad=(fn*(n[t[:,0]]+n[t[:,1]]+n[t[:,2]])).sum(1)<0;t[bad]=t[bad][:,::-1];t=np.ascontiguousarray(t,np.uint32);uv=F(np.full((len(v),2),-10.) if uv is None else uv)
    return L.r_mesh(id,len(v),P(v),P(n),P(uv),len(t),P(t))
def cached(f):
    @functools.wraps(f)
    def g(*a,**k):
        key=(f.__name__,)+tuple(np.round(x,5) if isinstance(x,float) else x for x in a)+tuple(sorted(k.items()))
        if key not in Pool.ids: Pool.ids[key]=mesh(*f(*a,**k))
        return Pool.ids[key]
    g.raw=f
    return g
def dyn(name,geo):
    """a mesh that changes every frame (hoses, stretching boards)"""
    if Pool.second and name in Pool.dyn: return Pool.dyn[name]
    Pool.dyn[name]=mesh(*geo,id=Pool.dyn.get(name,-1)); return Pool.dyn[name]
def grid(nu,nv,off=0,flip=False):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij');a=(i*nv+j).ravel()+off;b=a+nv
    t=np.concatenate([np.stack([a,b,b+1],1),np.stack([a,b+1,a+1],1)])
    return t[:,::-1] if flip else t
def _rbox(w,h,d,r=.1,k=4):
    r=min(r,.4999*min(w,h,d));V=[];N=[];U=[];X=[];o=0
    an=np.tan(np.radians(np.linspace(-45,0,k+1)));tn=np.concatenate([an,-an[::-1]]);sg=np.concatenate([-np.ones(k+1),np.ones(k+1)])
    ax=[((0,0,1),(1,0,0),(0,1,0),d,w,h),((0,0,-1),(-1,0,0),(0,1,0),d,w,h),((1,0,0),(0,0,-1),(0,1,0),w,d,h),((-1,0,0),(0,0,1),(0,1,0),w,d,h),((0,1,0),(1,0,0),(0,0,-1),h,w,d),((0,-1,0),(1,0,0),(0,0,1),h,w,d)]
    for q,(n,u,v,dn,du,dv) in enumerate(ax):
        n,u,v=map(lambda a:np.array(a,float),(n,u,v));A,B=np.meshgrid(np.arange(2*k+2),np.arange(2*k+2),indexing='ij');A=A.ravel();B=B.ravel()
        dr=n+tn[A][:,None]*u+tn[B][:,None]*v;dr/=np.linalg.norm(dr,axis=1)[:,None]
        c=n*(dn/2-r)+(sg[A]*(du/2-r))[:,None]*u+(sg[B]*(dv/2-r))[:,None]*v;p=c+r*dr
        V.append(p);N.append(dr);U.append(np.stack([(p@u)/du+.5,.5-(p@v)/dv],1) if q in(0,4) else np.full((len(p),2),-10.));X.append(grid(2*k+2,2*k+2,o));o+=len(p)
    return np.concatenate(V),np.concatenate(N),np.concatenate(X),np.concatenate(U)
@cached
def rbox(w,h,d,r=.1,k=4): return _rbox(w,h,d,r,k)
def poly_inset(P_,r):
    P_=np.array(P_,float);n=len(P_);e=np.roll(P_,-1,0)-P_;l=np.linalg.norm(e,axis=1);e/=l[:,None];nr=np.stack([e[:,1],-e[:,0]],1) # outward for ccw
    out=[]
    for i in range(n):
        a,b=nr[i-1],nr[i];den=1+a@b;out.append(P_[i]-(a+b)*r/max(den,.05))
    return np.array(out),nr
def _prism(pts,depth,r=.04,k=3,step=20,uvbox=None):
    """convex ccw outline, extruded in z with rounded edges"""
    c,nr=poly_inset(pts,r);n=len(c);C_=[];D=[]
    for i in range(n):
        a,b=nr[i-1],nr[i];an=math.atan2(a[0]*b[1]-a[1]*b[0],a@b);m=max(1,int(math.ceil(abs(math.degrees(an))/step)))
        t0=math.atan2(a[1],a[0])
        for j in ([.5] if m==1 and abs(an)<.35 else [q/m for q in range(m+1)]): C_.append(c[i]);D.append((math.cos(t0+an*j),math.sin(t0+an*j)))
    C_=np.array(C_);D=np.array(D);m=len(C_);th=np.radians(np.linspace(0,90,k+1));V=[];N=[]
    for sgn in(-1,1):
        for t in (th[::-1] if sgn<0 else th):
            V.append(np.column_stack([C_+D*r*math.cos(t),np.full(m,sgn*(depth/2-r+r*math.sin(t)))]));N.append(np.column_stack([D*math.cos(t),np.full(m,sgn*math.sin(t))]))
    V=np.array(V);N=np.array(N);rows=len(V);V=np.concatenate([V,V[:,:1]],1);N=np.concatenate([N,N[:,:1]],1)
    X=[grid(rows,m+1,0,True)];VV=[V.reshape(-1,3)];NN=[N.reshape(-1,3)];o=rows*(m+1);UU=[np.full((o,2),-10.)]
    lo=np.array(pts).min(0);hi=np.array(pts).max(0)
    if uvbox: lo,hi=np.array(uvbox[0]),np.array(uvbox[1])
    for sgn in(-1,1):
        VV.append(np.column_stack([C_,np.full(m,sgn*depth/2)]));NN.append(np.tile((0,0,float(sgn)),(m,1)))
        UU.append(np.column_stack([(C_[:,0]-lo[0])/(hi[0]-lo[0]),1-(C_[:,1]-lo[1])/(hi[1]-lo[1])]) if sgn>0 else np.full((m,2),-10.))
        f=np.array([(0,i,i+1) for i in range(1,m-1)]);X.append((f if sgn>0 else f[:,::-1])+o);o+=m
    return np.concatenate(VV),np.concatenate(NN),np.concatenate(X),np.concatenate(UU)
def quarter_pts(s,ch,seg=14):
    a=s/2;q={'a':(-1,1),'b':(1,1),'c':(1,-1),'d':(-1,-1)}[ch];cx,cy=q[0]*a,q[1]*a;st={'a':-90,'b':180,'c':90,'d':0}[ch]
    return [(cx,cy)]+[(cx+s*math.cos(math.radians(st+90*i/seg)),cy+s*math.sin(math.radians(st+90*i/seg))) for i in range(seg+1)]
def tri_pts(s,ch):
    a=s/2;TL,TR,BR,BL=(-a,a),(a,a),(a,-a),(-a,-a);return {'A':[TL,BL,TR],'B':[TR,TL,BR],'C':[BR,TR,BL],'D':[BL,BR,TL]}[ch]
def rrect_pts(w,h,r,seg=5):
    o=[]
    for sx,sy,st in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(seg+1): a=math.radians(st+90*i/seg);o.append((sx*(w/2-r)+r*math.cos(a),sy*(h/2-r)+r*math.sin(a)))
    return o
@cached
def tile(ch,s,depth,r=.05):
    if ch=='S': return _rbox(s,s,depth,r,3)
    if ch=='o': return _prism([(s/2*math.cos(2*math.pi*i/36),s/2*math.sin(2*math.pi*i/36)) for i in range(36)],depth,r)
    return _prism(quarter_pts(s,ch) if ch in'abcd' else tri_pts(s,ch),depth,r)
@cached
def prism(pts,depth,r=.03): return _prism(pts,depth,r)
@cached
def plate(w,h,d,cr,r=.03): return _prism(rrect_pts(w,h,cr),d,r)
def _lathe(pr,seg=48,crease=50):
    pr=np.array(pr,float);d=np.diff(pr,axis=0);nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;A=[];B=[];brk=[]
    for i in range(len(pr)):
        a=nn[i-1] if i>0 else nn[i];b=nn[i] if i<len(nn) else nn[-1]
        if a@b>math.cos(math.radians(crease)): m=a+b;A.append(pr[i]);B.append(m/np.linalg.norm(m))
        else: A.append(pr[i]);B.append(a);brk.append(len(A));A.append(pr[i]);B.append(b)
    A=np.array(A);B=np.array(B);ph=np.linspace(0,2*math.pi,seg+1);c,s=np.sin(ph),np.cos(ph)
    V=np.stack([A[:,:1]*c,np.repeat(A[:,1:],seg+1,1),A[:,:1]*s],2);N=np.stack([B[:,:1]*c,np.repeat(B[:,1:],seg+1,1),B[:,:1]*s],2)
    t=grid(len(A),seg+1,0,True);return V.reshape(-1,3),N.reshape(-1,3),t
def rprof(pts,r=.04,k=4):
    """round the inner corners of a lathe profile"""
    pts=[np.array(p,float) for p in pts];o=[pts[0]]
    for i in range(1,len(pts)-1):
        p=pts[i];a=pts[i-1]-p;b=pts[i+1]-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);q=min(r,la*.49,lb*.49);a=a/la*q;b=b/lb*q
        for j in range(k+1): u=j/k;o.append(p+a*(1-u)**2+b*u*u)
    return o+[pts[-1]]
@cached
def lathe(pr,r=.04,seg=48): return _lathe(rprof(pr,r),seg)
@cached
def cyl(r,h,b=.03,seg=48): return _lathe(rprof([(0,-h/2),(r,-h/2),(r,h/2),(0,h/2)],b),seg)
@cached
def sphere(r=1.,seg=32): a=np.linspace(-90,90,seg//2+1);return _lathe([(max(0,r*math.cos(math.radians(x))),r*math.sin(math.radians(x))) for x in a],seg)
@cached
def torus(Rr,r,seg=56,k=16):
    a=np.linspace(0,2*math.pi,seg+1);b=np.linspace(0,2*math.pi,k+1);A,B=np.meshgrid(a,b,indexing='ij');n=np.stack([np.cos(B)*np.cos(A),np.sin(B),np.cos(B)*np.sin(A)],2);v=np.stack([Rr*np.cos(A),0*A,Rr*np.sin(A)],2)+r*n
    return v.reshape(-1,3),n.reshape(-1,3),grid(seg+1,k+1)
def _tube(p,r,k=12,caps=True):
    p=np.array(p,float);r=np.broadcast_to(np.asarray(r,float),(len(p),)).copy()
    if caps:
        d0=p[0]-p[1];d0/=np.linalg.norm(d0);d1=p[-1]-p[-2];d1/=np.linalg.norm(d1);a=np.radians([90,65,40,15])
        p=np.concatenate([[p[0]+d0*r[0]*math.sin(x) for x in a],p,[p[-1]+d1*r[-1]*math.sin(x) for x in a[::-1]]]);r=np.concatenate([[r[0]*max(1e-4,math.cos(x)) for x in a],r,[r[-1]*max(1e-4,math.cos(x)) for x in a[::-1]]])
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-12;u=np.cross(t[0],(0,0,1.) if abs(t[0][2])<.9 else (1.,0,0));u/=np.linalg.norm(u);V=[];N=[];b=np.linspace(0,2*math.pi,k+1)
    for i in range(len(p)):
        u=u-t[i]*(u@t[i]);u/=np.linalg.norm(u)+1e-12;w=np.cross(t[i],u);n=np.cos(b)[:,None]*u+np.sin(b)[:,None]*w;V.append(p[i]+r[i]*n)
        sl=0
        if caps and i<4: sl=-math.sin(a[i])
        if caps and i>=len(p)-4: sl=math.sin(a[::-1][i-len(p)+4])
        N.append(n*math.sqrt(1-sl*sl)+t[i]*sl)
    return np.concatenate(V),np.concatenate(N),grid(len(p),k+1,0,True)
@cached
def tube(p,r,k=12): return _tube(p,r,k)
@cached
def plane(s=60): return np.array([(-s,0,s),(s,0,s),(s,0,-s),(-s,0,-s)],float),np.tile((0,1.,0),(4,1)),np.array([(0,1,2),(0,2,3)])
@cached
def cyc(back=-6.,rad=6.,w=60.,h=40.):
    pr=[(40.,0.)]+[(back-rad*math.sin(a),rad-rad*math.cos(a)) for a in np.linspace(0,math.pi/2,25)]+[(back-rad,h)]
    pr=np.array(pr);d=np.gradient(pr,axis=0);n=np.stack([-d[:,1],d[:,0]],1);n/=np.linalg.norm(n,axis=1)[:,None];n[0]=(0,1);n[-1]=(1,0);n=np.where((n@np.array([1,0])*0+n[:,1]+n[:,0]<0)[:,None],-n,n)
    V=[];N=[]
    for x in(-w,w): V.append(np.column_stack([np.full(len(pr),x),pr[:,1],pr[:,0]]));N.append(np.column_stack([np.zeros(len(pr)),n[:,1],n[:,0]]))
    return np.concatenate(V),np.concatenate(N),grid(2,len(pr))
# ---------- materials
_m={};_t={}
def tex(key,img=None):
    """img: uint8 RGBA straight alpha, sRGB"""
    if key not in _t:
        a=img.astype(np.float32)/255;c=a[...,:3];a[...,:3]=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);a=F(a);_t[key]=L.r_tex(a.shape[1],a.shape[0],P(a))
    return _t[key]
def mat(col=PAPER,rough=.35,f0=.045,metal=0,emit=0,tx=-1,trans=0,ior=1.45,absorb=(0,0,0)):
    k=(str(col),rough,f0,metal,str(emit),tx,trans,ior,tuple(absorb))
    if k not in _m:
        c=lin(col);e=c*emit if np.isscalar(emit) else np.array(emit,float);p=F([*c,rough,f0,metal,*e,trans,ior,*absorb,1]);_m[k]=L.r_mat(P(p),tx)
    return _m[k]
def glaze(c,**k): return mat(c,.16,.055,**k)
def matte(c,**k): return mat(c,.62,.035,**k)
def soft(c,**k): return mat(c,.34,.045,**k)
def glow(c,e): return mat(c,.4,.04,emit=e)
# ---------- frame
def cam(pos,look,fov=22,aper=0,focus=0,sx=0,sy=0): p=F([*pos,*look,fov,aper,focus,sx,sy]);L.r_cam(P(p))
def light_rect(c,look,w,h,col,e):
    c=np.array(c,float);n=np.array(look,float)-c;n/=np.linalg.norm(n);u=np.cross((0,1.,0),n);u/=np.linalg.norm(u);v=np.cross(n,u);x=np.cross(u,v)
    if x@n<0:u=-u
    return [*c,*(u*w/2),*(v*h/2),*(lin(col)*e)]
def lights(ls): a=F(np.array(ls));L.r_lights(len(ls),P(a))
def env(z,h,g): L.r_env(P(F([*z,*h,*g])))
def neutral(c):
    """keeps the palette true and rolls off only the highlights (Khronos PBR neutral)"""
    x=c.min(2,keepdims=True);o=np.where(x<.08,x-6.25*x*x,.04);c=c-o;p=c.max(2,keepdims=True);s=.8-.04;d=1-s;np_=np.where(p<s,p,1-d*d/np.maximum(p+d-s,1e-4));q=np.where(p<s,1,np_/np.maximum(p,1e-6));c=c*q;g=1-1/(.15*(p-np_)+1);g=np.where(p<s,0,g);return c*(1-g)+np_*g
def srgb8(c):
    c=np.clip(c,0,1);return (np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)*255+.5).astype(np.uint8)
class Shot:
    def __init__(s,W,H): s.W,s.H=W,H;s.rgb=np.zeros((H,W,3),np.float32);s.alb=s.rgb.copy();s.nrm=s.rgb.copy();s.out=s.rgb.copy()
    def render(s,fn,t,shutter=.02,spp=8,depth=3,roi=None,dn=1,hq=0):
        Pool.second=False;a=fn(t);b=a
        if shutter: Pool.second=True;b=fn(t+shutter);Pool.second=False
        assert len(a)==len(b),(len(a),len(b))
        for i_ in range(len(b)):
            if np.abs(a[i_][2][:3,3]-b[i_][2][:3,3]).max()>1.2: b[i_]=a[i_]
        n=len(a);mm=np.ascontiguousarray([(x[0],x[1]) for x in a],np.int32);x0=F(np.array([x[2][:3] for x in a]).reshape(n,12));x1=F(np.array([x[2][:3] for x in b]).reshape(n,12))
        mv=np.ascontiguousarray(np.abs(x0-x1).max(1)>1e-5,np.uint8);L.r_scene(n,P(mm),P(x0),P(x1),P(mv))
        r=roi or(0,0,s.W,s.H);L.r_render(s.W,s.H,*r,spp,depth,P(s.rgb),P(s.alb),P(s.nrm))
        if not dn: return s.rgb
        if roi:
            X0,Y0,X1,Y1=r;c=[F(q[Y0:Y1,X0:X1]) for q in(s.rgb,s.alb,s.nrm)];o=np.zeros_like(c[0]);L.r_denoise(X1-X0,Y1-Y0,P(c[0]),P(c[1]),P(c[2]),P(o),hq);s.out[Y0:Y1,X0:X1]=o
        else: L.r_denoise(s.W,s.H,P(s.rgb),P(s.alb),P(s.nrm),P(s.out),hq)
        return s.out
def finish(hdr,bloom=.10,exp=1.):
    c=hdr*exp
    if bloom:
        h,w=c.shape[:2];q=cv2.resize(np.maximum(c-1.05,0),(w//4,h//4),interpolation=cv2.INTER_AREA);q=np.minimum(q,3);b=cv2.GaussianBlur(q,(0,0),w/4*.012)*.7+cv2.GaussianBlur(q,(0,0),w/4*.04)*.6;c=c+cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR)*bloom*10*.6
    return srgb8(neutral(c))
# ---------- easing
def cl(x,a=0.,b=1.):return max(a,min(b,x))
def seg(t,a,b):return cl((t-a)/(b-a))
def ss(x):x=cl(x);return x*x*(3-2*x)
def sss(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
def out3(x):x=cl(x);return 1-(1-x)**3
def in3(x):x=cl(x);return x**3
def back(x,s=1.7):x=cl(x)-1;return x*x*((s+1)*x+s)+1
def elas(x,f=2.2,d=5.):x=max(0,x);return 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
def ring(x,f=3.,d=6.):return 0 if x<0 else math.exp(-d*x)*math.sin(2*math.pi*f*x)   # damped wobble after a hit
def mix(a,b,k):return a+(b-a)*k
def mixv(a,b,k):return tuple(np.array(a,float)*(1-k)+np.array(b,float)*k)
def track(t,keys,ease=ss):
    """keys: [(time,value),...]; value number or tuple"""
    if t<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:
            k=ease((t-a)/(b-a)) if b>a else 1
            return mix(x,y,k) if np.isscalar(x) else mixv(x,y,k)
    return keys[-1][1]
