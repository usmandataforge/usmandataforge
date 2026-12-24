import sys,os,time,importlib,json
from kit import *
import kit
sys.path.insert(0,os.path.join(kit.HERE,'scenes'))
FPS=25
def studio(k=1.,e=1.,key='#FFF3E4',rim=6.,pos=(-9,14,11),size=11):
    lights([light_rect(pos,(0,.6,0),size,size,key,7.6*k*(121/size**2)),light_rect((9,8,-7),(0,1,0),5,6,'#D5E3FF',rim)])
    env((.66*e,.70*e,.80*e),(.60*e,.60*e,.64*e),(.35*e,.35*e,.35*e))
def cardcam(units=9.,pitch=14.,D=16.,W=820,H=600,look=(0,1.1,0),sy=-.36,aper=0,yaw=0,sx=0):
    f=2*math.degrees(math.atan(units*H/W/2/D));p=math.radians(pitch);y=math.radians(yaw)
    cam((look[0]+D*math.cos(p)*math.sin(y),look[1]+D*math.sin(p),look[2]+D*math.cos(p)*math.cos(y)),look,f,aper,D,sx,sy)
def sheet(name,times=None,n=12,scale=.5,spp=6,cols=4,crop=None):
    m=importlib.import_module(name);W,H=int(m.W*scale),int(m.H*scale);m.setup();s=Shot(W,H);times=times or [m.T*i/n for i in range(n)];o=[]
    r=crop or getattr(m,'ROI',(0,0,m.W,m.H));r=[int(v*scale) for v in r]
    for t in times:
        im=finish(s.render(m.fn,t,.02,spp=spp,roi=tuple(r)),getattr(m,'BLOOM',.1))[r[1]:r[3],r[0]:r[2]].copy();cv2.putText(im,f'{t:.2f}',(6,16),0,.45,(255,255,255),1,cv2.LINE_AA);o.append(im)
    while len(o)%cols:o.append(np.zeros_like(o[0]))
    g=np.concatenate([np.concatenate(o[i:i+cols],1) for i in range(0,len(o),cols)]);os.makedirs(kit.HERE+'/sheets',exist_ok=True);cv2.imwrite(f'{kit.HERE}/sheets/{name}.png',g[...,::-1]);print(name,g.shape)
def still(name,t,spp=48,scale=1.):
    m=importlib.import_module(name);m.setup();s=Shot(int(m.W*scale),int(m.H*scale));im=finish(s.render(m.fn,t,.02,spp=spp,hq=1),getattr(m,'BLOOM',.1));cv2.imwrite(f'{kit.HERE}/sheets/{name}-still.png',im[...,::-1])
def film(name,spp=8):
    m=importlib.import_module(name);m.setup();n=round(m.T*FPS);d=f'{kit.HERE}/frames/{name}';os.makedirs(d,exist_ok=True);s=Shot(m.W,m.H);t0=time.time();done=0
    r=getattr(m,'ROI',None);bl=getattr(m,'BLOOM',.1)
    if not os.path.exists(d+'/bg.png'): cv2.imwrite(d+'/bg.png',finish(s.render(m.fn,0,0,spp=40,hq=1),bl)[...,::-1])
    if name=='hero' and not os.path.exists(d+'/lit.png'): cv2.imwrite(d+'/lit.png',finish(s.render(m.fn,5.42,0,spp=40,hq=1),bl)[...,::-1])
    for i in range(n):
        p=f'{d}/{i:04d}.png'
        if os.path.exists(p): continue
        h=s.render(m.fn,i/FPS,.02,spp=getattr(m,'SPP',spp),roi=r);im=finish(h,bl)
        if r: im=im[r[1]:r[3],r[0]:r[2]]
        cv2.imwrite(p+'.tmp.png',im[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]);os.rename(p+'.tmp.png',p);done+=1
        if done%25==0: print(name,i+1,'/',n,round((time.time()-t0)/done,2),'s/frame',flush=True)
    print(name,'DONE',round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='sheet':
        for x in sys.argv[2].split(','): sheet(x,[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None)
    elif c=='still': still(sys.argv[2],float(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 48)
    else:
        for x in sys.argv[2].split(','): film(x)
