from kit import *
SKIN=dict(shell=PAPER,screen='#0A1038',ear=CORAL,hand=CORAL,foot=CORAL,hose='#1A2566',ball=MARI,eye='#6BFFE0',chest=(('a',MARI),('D',MINT)))
@cached
def smile_arc(w,h,r):
    return _tube_pts(w,h,r)
def _tube_pts(w,h,r): return _tube_([(w*(u*2-1)/2,h*(1-(u*2-1)**2),0) for u in np.linspace(0,1,11)],r)
from kit import _tube as _tube_
def hose(name,a,b,bend,length,r,m,M):
    a=np.array(a,float);b=np.array(b,float);d=np.linalg.norm(b-a);bend=np.array(bend,float);ax=(b-a)/(d+1e-9);bend=bend-ax*(bend@ax);bend/=np.linalg.norm(bend)+1e-9
    sag=math.sqrt(max(.0004,(length/2)**2-(d/2)**2))*1.15 if d<length else .02
    c=(a+b)/2+bend*sag;u=np.linspace(0,1,13)[:,None];p=(1-u)**2*a+2*u*(1-u)*c+u*u*b
    return (dyn(name,_tube_(p,r,10)),m,M)
def robot(id='r',pos=(0,0,0),yaw=0,sc=1.,squash=1.,lean=0,tilt=0,head=(0,0,0),hoff=(0,0,0),blink=0.,happy=0,look=(0,0),lh=(-.72,.62,.18),rh=(.72,.62,.18),lf=(-.2,0,.05),rf=(.2,0,.05),lfr=0,rfr=0,body=(0,0,0),phones=False,skin=SKIN,cap=None,ant=0.,hz=0,eyecol=None,mouth=0):
    o=[];root=T(*pos)@RY(yaw)@S(sc)@S(1/math.sqrt(squash),squash,1/math.sqrt(squash));k=skin;add=lambda m,mt,M:o.append((m,mt,root@M))
    sh=glaze(k['shell']);hs=soft(k['hose'])
    B=T(body[0],.76+body[1],body[2])@RZ(tilt)@RX(lean)
    # feet and legs
    for n,f,fr,sx in(('l',lf,lfr,-1),('r',rf,rfr,1)):
        Mf=T(f[0],f[1]+.105,f[2])@RX(fr);add(rbox(.32,.21,.46,.1),glaze(k['foot']),Mf)
        hip=(B@np.array([sx*.2,-.27,0,1]))[:3];ank=(Mf@np.array([0,.06,-.06,1]))[:3];o.append(hose(id+n+'leg',hip,ank,(sx*.25,0,1),.36,.075,hs,root))
    # body
    add(rbox(.86,.7,.64,.23,5),sh,B)
    for ch,c in k['chest'][:1]: add(tile('S',.36,.06,.02),soft(k['screen']),B@T(0,.0,.315))
    add(tile(k['chest'][0][0],.26,.06,.018),glow(k['chest'][0][1],.55),B@T(0,.0,.335))
    add(cyl(.17,.2,.02),hs,B@T(0,.4,0))
    # head
    H=B@T(hoff[0],.44+hoff[1],hoff[2])@RY(head[0])@RX(head[1])@RZ(head[2])@T(0,.47,0)
    add(rbox(1.26,.98,1.0,.3,6),sh,H)
    add(plate(1.0,.7,.12,.2,.045),mat(k['screen'],.07,k.get('sf0',.06)),H@T(0,-.01,.475))
    ey=eyecol or k['eye'];e=glow(ey,1.9)
    for sx in(-1,1):
        X=H@T(sx*.22+look[0],.03+look[1],.548)
        if happy>.5: add(smile_arc(.2,.11,.032),e,X@T(0,-.04,0))
        else: add(plate(.17,.26,.05,.07,.02),e,X@S(1+.18*blink,max(.09,1-blink),1))
    if mouth>0: add(plate(.2,.1,.05,.045,.018),e,H@T(look[0]*.6,-.21+look[1]*.6,.545)@S(1,max(.2,mouth),1))
    for sx in(-1,1):
        if phones:
            add(cyl(.27,.2,.07),glaze(k['ear']),H@T(sx*.7,0,0)@RZ(90));add(cyl(.17,.06,.02),glaze(MARI),H@T(sx*.81,0,0)@RZ(90))
        else:
            add(cyl(.19,.16,.05),glaze(k['ear']),H@T(sx*.67,0,0)@RZ(90));add(cyl(.1,.06,.02),glaze(MARI),H@T(sx*.755,0,0)@RZ(90))
    if phones:
        add(tube(tuple((.7*math.cos(math.radians(a)),.62*math.sin(math.radians(a)),0) for a in range(4,177,9)),.065),glaze(k['screen']),H)
    else:
        tip=(ant*.35,.3,-.06*abs(ant));pt=[(tip[0]*u*u,.47+tip[1]*u,tip[2]*u*u) for u in np.linspace(0,1,7)]
        o.append((dyn(id+'ant',_tube_(pt,.026,8)),hs,root@H));add(sphere(.1),glow(k['ball'],.8),H@T(pt[-1][0],pt[-1][1]+.06,pt[-1][2]))
        add(cyl(.12,.06,.02),glaze(k['ear']),H@T(0,.49,0))
    # arms: targets are in the robot's own space
    for n,h_,sx in(('l',lh,-1),('r',rh,1)):
        s=(B@np.array([sx*.41,.17,0,1]))[:3];h_=np.array(h_,float)
        o.append(hose(id+n+'arm',s,h_,(sx*.8,-.8,-.25),.74,.066,hs,root));add(sphere(.145),glaze(k['hand']),T(*h_))
        d=h_-s;d/=np.linalg.norm(d)+1e-9
    return o
def ident(M,items): return [(a,b,M@m) for a,b,m in items]
