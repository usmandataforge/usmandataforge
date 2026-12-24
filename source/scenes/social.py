# Social Media Graphics Designer: one design, bounced into every size
from robot import *; import film, kit
from kit import _rbox
from tx import svgtex
import lib
T_=kit.T
SPP=6
W,H,T=820,608,5.4;ROI=(0,0,820,392)
def setup(): film.studio(1.0,.98); film.cardcam(11.7,11,look=(.1,1.95,0),sy=-.30)
SZ=[(2.15,2.15),(1.98,2.47),(1.62,2.88)];NM=['1:1','4:5','9:16']
LAND=[0.,1.8,3.6];AIR=.62            # he lands at LAND[i]; the board has already changed in mid air
def dims(t):
    i=int(t//1.8)%3;u=t-1.8*i;a=SZ[i];p=SZ[(i-1)%3];k=u
    s=elas(u,2.4,6.5) if u>=0 else 0
    # it starts stretching the moment he takes off
    j=(i+1)%3;to=1.8-AIR;pre=ss((u-to)/.34) if u>to else 0
    tgt=SZ[j];w,h=a
    if u<1.0: w,h=a[0]*(1+.07*ring(u,2.6,5.5)),a[1]*(1-.10*ring(u,2.6,5.5)-.0)
    if pre>0: o=1+.0;w,h=mix(a[0],tgt[0],pre),mix(a[1],tgt[1],pre)
    if u<.0: pass
    return w,h,i,u,pre,j
def layout(i,w,h):
    """where the five pieces sit in each size (centre x, centre y from the board middle, size)"""
    if i==0: s=w*.40;return [(-s/2-.03,s/2+.03+.08,s),(s/2+.03,s/2+.03+.08,s),(-s/2-.03,-s/2-.03+.08,s),(s/2+.03,-s*.28,s*.8),(s/2+.03-.06,-s*.62,s*.55)]
    if i==1: s=w*.42;return [(-s/2-.03,h/2-.24-s/2,s),(s/2+.03,h/2-.24-s/2,s),(-s/2-.03,h/2-.30-s*1.5,s),(s/2+.03,-.36,s*.8),(s/2+.03-.09,-.62,s*.55)]
    s=w*.80;return [(-s*.26,h/2-.24-s*.24,s*.48),(s*.26,h/2-.24-s*.24,s*.48),(0,-.10,s),(-.12,-h/2+.62,s*.72),(-.22,-h/2+.38,s*.42)]
def fn(t):
    t0=t;t=t%T
    o=[(cyc(),matte(SKY),np.eye(4))];w,h,i,u,pre,j=dims(t);X=-.9;B=.22
    o.append((rbox(2.9,.22,1.5,.09),glaze(INK),T_(X,.11,0)))
    yc=B+h/2;M=T_(X,yc,0);o.append((dyn('board',_rbox(w+.24,h+.0,.42,.14)),glaze(PAPER),M));o.append((dyn('art',_rbox(w-.06,h-.26,.1,.04)),glaze(COB),M@T_(0,0,.19)))
    A=layout(i,*SZ[i]);C=layout(j,*SZ[j]);PC=[('c',MINT),('d',CORAL),('b',MARI)]
    for q in range(3):
        k=back((pre*1.0),1.2) if pre<1 else 1;a=np.array(A[q]);b=np.array(C[q]);p=a*(1-k)+b*k;lift=.55*math.sin(math.pi*pre);tw=ring(u-.02*q,2.8,7)*8 if u<.8 else 0
        kx,ky=w/ mix(SZ[i][0],SZ[j][0],pre),h/mix(SZ[i][1],SZ[j][1],pre)
        o.append((tile(PC[q][0],1.,.3,.05),glaze(PC[q][1]),M@T_(p[0]*kx,p[1]*ky,.30+lift)@RZ(tw+[90,-90,90][q]*0+ (360 if q%2 else -360)*sss(pre))@S(p[2],p[2],.62)))
    for q in(3,4):
        a=np.array(A[q]);b=np.array(C[q]);k=ss(pre);p=a*(1-k)+b*k;kx,ky=w/ mix(SZ[i][0],SZ[j][0],pre),h/mix(SZ[i][1],SZ[j][1],pre);o.append((rbox(1,.14,.14,.055),glaze(PAPER),M@T_(p[0]*kx,p[1]*ky,.27)@S(p[2],1,1)))
    # size buttons
    for q in range(3):
        on=1 if (q==i and pre==0) else 0
        if pre>0: on=(1-ss(pre*2)) if q==i else (ss(pre*2-1) if q==j else 0)
        on2=on;x,y=2.45,2.62-q*.94
        tx=svgtex(f'sz{q}',300,140,f'<rect width="300" height="140" fill="{[MARI,CORAL,MINT][q]}"/>'+lib.text(NM[q],150,97,'d7',78,INK,'middle'),1.2)
        o.append((plate(1.75,.82,.34,.18,.06),mat(PAPER,.2,.05,tx=tx),T_(x,y,-.1+.55*on2)@RY(-14)@S(1+.10*on2)))
    o.append((rbox(.16,2.95,.16,.07),glaze(INK),T_(2.45,1.45,-.42)));o.append((cyl(.75,.16,.05),glaze(INK),T_(2.45,.08,-.42)))
    # the bouncer
    sc=.6;top=B+h;to=1.8-AIR
    if u<=to: y=top;a=0;land=math.exp(-9*u);cr=ss((u-to+.30)/.26)
    else: k=(u-to)/AIR;y0=B+SZ[i][1];y1=B+SZ[j][1];y=mix(y0,y1,k)+4*[.36,.30,.36][i]*k*(1-k);a=math.sin(math.pi*k);land=0;cr=0
    air=a>0;sq=1-.24*land*math.cos(16*u)-.17*cr+.09*a
    idle=math.sin(2*math.pi*u/.9)*(1-cr)*(0 if air else 1)
    lh=mixv((-.80,.70+.05*idle,.25),(-.98,1.75,.1),a);rh=mixv((.80,.70-.05*idle,.25),(.98,1.75,.1),a);lh=mixv(lh,(-.85,.45,-.15),cr);rh=mixv(rh,(.85,.45,-.15),cr);lh=mixv(lh,(-1.0,1.2,.2),land);rh=mixv(rh,(1.0,1.2,.2),land)
    o+=robot(pos=(X,y,0),sc=sc,yaw=(360*sss(cl((u-to)/AIR)) if i==2 and air else 0)+6*idle,squash=sq,lh=lh,rh=rh,lf=(-.22-.06*a,.12*a,.05),rf=(.22+.06*a,.12*a,.05),head=(0,8*cr-6*a,4*idle),happy=1 if air or u<.35 else 0,look=(0,-.03 if cr>0 else 0),blink=1 if .8<u<.88 else 0,ant=.4*idle)
    return o
