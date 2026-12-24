# The opening: the robot runs across the name, and every letter he lands on lights up
from robot import *; import film, kit
T_=kit.T
SPP=5
W,H,T=1236,800,8.0;ROI=(0,0,1236,612);BLOOM=.10
LET={'U':['S.S','S.S','S.S','S.S','bSa'],'S':['cSS','S..','bSd','..S','SSa'],'M':['SDCS','SBAS','S..S','S..S','S..S'],'A':['cSd','S.S','SSS','S.S','S.S'],'N':['SD.S','SBDS','S.BS','S..S','S..S']}
HUE=[MARI,CORAL,MINT,SKY,LILAC]
CELLS=[];x0=-10.5
for li,ch in enumerate('USMAN'):
    g=LET[ch]
    for r,row in enumerate(g):
        for c,m in enumerate(row):
            if m!='.': CELLS.append((li,m,x0+c+.5,4.5-r))
    x0+=len(g[0])+1
SCB=1.0
# landing points: (time, letter, x)
HOPS=[(.85,0,-8.0),(1.60,1,-5.0),(2.35,2,-2.0),(2.85,2,1.0),(3.60,3,4.0),(4.45,4,10.0)]
def setup():
    lights([light_rect((-13,15,15),(0,2.2,0),13,13,'#FFF0DC',15.2),light_rect((15,9,4),(2,3,0),5,8,'#BFD4FF',8.5)])
    env((.50,.56,.74),(.44,.47,.58),(.25,.27,.35))
    f=2*math.degrees(math.atan(24.4*H/W/2/46));p=math.radians(8.5);l=(0,3.0,0);cam((0,l[1]+46*math.sin(p),46*math.cos(p)),l,f,0,46,0,-.165)
rs=np.random.RandomState(7)
WALL=[(i-13+.5+(.0),j+.5,rs.choice(list('abcdABCDabcdS')),rs.choice(['#2A42E0','#2036C8','#263CD6','#1C30BA']),float(np.round(rs.choice([.10,.18,.26,.34]),2))) for i in range(26) for j in range(0,11)]
CONF=[(rs.uniform(-3.6,3.6),rs.uniform(5.5,10.5),rs.uniform(-.6,2.4),rs.choice([MARI,CORAL,MINT,SKY,LILAC,PAPER]),rs.choice(list('abAScS')),rs.uniform(0,360),rs.uniform(300,800)) for _ in range(46)]
TB=4.45+.62       # confetti moment: end of the victory spin
def runner(t):
    """position, vertical speed sign, air 0..1, time since landing, time to take off"""
    pts=[(-.35,None,-15.5)]+HOPS
    top=5.0
    if t<HOPS[0][0]: a,b,xa,xb,ya,yb,h=-.10,HOPS[0][0],-15.8,HOPS[0][2],2.0,top,1.7
    else:
        for i,(tl,li,x) in enumerate(HOPS):
            if t>=tl: k=i
        tl,li,x=HOPS[k]
        if k<len(HOPS)-1:
            tn,ln,xn=HOPS[k+1];air=.46 if xn-x<3.5 else .56;to=tn-air
            if t<to: return x,top,0,t-tl,to-t,k
            a,b,xa,xb,ya,yb,h=to,tn,x,xn,top,top,.62 if air<.5 else .92
        else:
            # victory hop with a full turn, land, wave, then leap out of frame
            j0,j1=tl+.30,tl+.98
            if t<j0: return x,top,0,t-tl,j0-t,k
            if t<j1: q=(t-j0)/(j1-j0);return x,top+4*.80*q*(1-q),math.sin(math.pi*q),9,9,k
            L0=6.75
            if t<L0: return x,top,0,t-j1,L0-t,k
            a,b,xa,xb,ya,yb,h=L0,L0+.72,x,17.6,top,2.0,1.0
    q=cl((t-a)/(b-a));return mix(xa,xb,q),mix(ya,yb,q)+4*h*q*(1-q),math.sin(math.pi*q),9,9,-1
def lit(li,t):
    """0..1 colour state timing of a letter: when it was hit and when it goes back to white"""
    th=[h[0] for h in HOPS if h[1]==li][0];return th,6.72+li*.10
def fn(t):
    o=[(plane(80),mat(COB,.30,.05),np.eye(4))]
    o.append((rbox(60,30,.5,.05),matte('#1B2FBE'),T_(0,14,-2.75)))
    land=[(h[0],h[1],h[2]) for h in HOPS]+[(4.45+.98,4,10.0)]
    for x,y,m,c,d in WALL:
        z=0
        for tl,li,xl in land:
            r=math.hypot(x-xl,y-5.0);u=t-tl-r*.055
            if 0<u<.9 and r<9: z+=.62*math.exp(-r*.24)*ring(u,2.3,5.2)
        o.append((tile(m,.97,d,.03),mat(c,.22,.05),T_(x,y,-2.5+d/2+z)))
    for li,m,x,y in CELLS:
        th,tb=lit(li,t);dly=(4.5-y)*.055+abs(x-[h[2] for h in HOPS if h[1]==li][0])*.05
        sq=0
        for tl,l2,xl in land:
            if l2==li and t>=tl: sq+=ring(t-tl,2.7,6.0)
        k1=sss((t-th-dly)/.55);k2=sss((t-tb-dly*.7)/.55);on=(k1>.5) and not (k2>.5)
        base=PAPER if m=='S' else HUE[(li+int(x*3))%5];col=(HUE[li] if m=='S' else PAPER) if on else base
        turn=(360 if m!='S' else 180)*(k1+k2);pop=.55*math.sin(math.pi*k1)+.55*math.sin(math.pi*k2)
        yy=y*(1-.055*sq)
        o.append((tile(m,.955,1.0,.075),mat(col,.13,.058),T_(x,yy,pop)@RY(turn)@S(1,1-.055*sq,1)))
    # him
    x,y,air,since,to,k=runner(t);sc=1.3
    land_=math.exp(-10*since) if since<2 else 0;cr=1-to/.16 if to<.16 else 0;top=5.0
    if since<2 and k>=0: y=top*(1-.055*sum(ring(t-tl,2.7,6.0) for tl,l2,xl in land if l2==HOPS[k][1] and t>=tl))
    win=4.45+.30<=t<4.45+.98;q=(t-4.75)/.68 if win else 0
    wave=ss((t-5.55)/.2)*(1-ss((t-6.5)/.2))
    yaw=26;happy=0
    if t>4.45: yaw=mix(26,0,ss((t-4.45)/.25));happy=1
    if win: yaw+=360*sss(q)
    if t>6.5: yaw=mix(0,30,ss((t-6.5)/.2))
    if 2.85<=t<3.2: pass
    sq=1-.26*land_*math.cos(17*since if since<2 else 0)-.20*cr+.11*air
    run=1 if air>0 and not win else 0
    lh=mixv((-.80,.74,.25),(-1.0,1.62,-.10),air);rh=mixv((.80,.74,.25),(1.0,1.62,.35),air);lh=mixv(lh,(-1.0,1.15,.1),land_);rh=mixv(rh,(1.0,1.15,.1),land_);lh=mixv(lh,(-.86,.5,-.2),cr);rh=mixv(rh,(.86,.5,-.2),cr)
    if win: a=math.sin(math.pi*q);lh=mixv(lh,(-.74,2.05,.1),a);rh=mixv(rh,(.74,2.05,.1),a)
    rh=mixv(rh,(1.02+.20*math.sin(2*math.pi*(t-5.55)*2.6),1.78,.2),wave)
    lf=(-.2,.16*air,.05+.34*air*run);rf=(.2,.10*air,.05-.34*air*run)
    o+=robot(pos=(x,y,0),sc=sc,yaw=yaw,squash=sq,lean=9*air*run,lh=lh,rh=rh,lf=lf,rf=rf,lfr=-16*air*run,rfr=30*air*run,head=(0,-5*air+6*land_+5*cr,-7*wave),happy=happy or (1 if air>.55 else 0),look=(.04*run,0),ant=-.8*air*run+.5*ring(since,3,5) if since<2 else -.8*air*run,blink=1 if 5.95<t<6.03 else 0)
    # confetti: tiny tiles
    for i,(vx,vy,vz,c,m,a,w) in enumerate(CONF):
        u=t-(4.45+.98)
        if 0<=u<2.0:
            g=9.8;X=10.0+vx*(.10+u*1.5);Y=7.6+vy*u*.42-g*u*u/2*.62;Z=-.9+vz*u*1.3;s=.32*min(1,u*14)*(1-ss((u-1.55)/.4));M=T_(X,max(.05,Y),Z)@RX(a+w*u)@RY(w*.7*u+a)@S(max(.004,s))
        else: M=T_(0,-20,0)
        o.append((tile(m,1.,.34,.08),glaze(c),M))
    return o
