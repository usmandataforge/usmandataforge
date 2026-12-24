# What he does for a living: a messy page goes in, a clean table comes out
from robot import *; import film, kit
from tx import svgtex
import lib
T_=kit.T
SPP=5
W,H,T=1236,672,9.0;ROI=(0,92,1236,640);BLOOM=.11
BG='#DDE3FF'
def setup():
    lights([light_rect((-11,15,13),(0,1,0),12,12,'#FFF3E4',10.6),light_rect((11,9,-6),(0,1,0),6,7,'#D5E3FF',5)])
    env((.64,.67,.76),(.60,.61,.66),(.40,.40,.42))
    D=30;f=2*math.degrees(math.atan(18.0*H/W/2/D));p=math.radians(10.5);l=(0,2.3,0);cam((0,l[1]+D*math.sin(p),D*math.cos(p)),l,f,0,D,0,.045)
RAW=[('OAK SHELF now $79!!','d7',52,MARI,'C',4.0),('desk lamp,24.90,ships today','s6',47,CORAL,'d',4.35),('Rug / wool / $132.50','s6',50,MINT,'a',3.75),('wall clock_v2  USD18','d5',48,LILAC,'o',3.85)]
ROWS=[('Oak shelf','79.00'),('Desk lamp','24.90'),('Wool rug','132.50'),('Wall clock','18.00')]
SPOT=[(-.22,.86,2.2),(.10,.09,-2.4),(-.42,-.68,2.2),(-.18,-1.44,-1.8)]
RH=.68
def rawtex(i):
    s,k,z,c,m,w=RAW[i];pw=int(w*160);ph=int(RH*160);sh=lib.mod(m,58,0);col='#1A2358'
    z=min(z,z*(pw-114-24)/lib.width(s,k,z))
    return svgtex(f'raw{i}',pw,ph,f'<rect width="{pw}" height="{ph}" fill="{["#FFF3D6","#FFE3DC","#D9F8F0","#EAE4FF"][i]}"/><rect x="22" y="{ph/2-37}" width="74" height="74" rx="8" fill="{INK}"/><path transform="translate(59 {ph/2})" d="{sh}" fill="{c}"/>'+lib.text(s,114,ph/2+17,k,z,INK),1.6)
def rowtex(i):
    n,p=ROWS[i];pw,ph=720,112;return svgtex(f'row{i}',pw,ph,f'<rect width="{pw}" height="{ph}" fill="#FFFFFF"/><rect width="26" height="{ph}" fill="{RAW[i][3]}"/>'+lib.text(n,62,74,'d7',52,INK)+lib.text(p,680,74,'d7',52,INK,'end'),1.6)
def headtex(): return svgtex('head',720,100,f'<rect width="720" height="100" fill="{COB}"/>'+lib.text('Product',62,68,'s6',46,'#fff')+lib.text('Price',680,68,'s6',46,'#fff','end'),1.6)
DT=1.6;T0=.2;PAGE=T_(-5.95,2.62,-.1)@RY(9);TAB=T_(5.85,2.62,-.1)@RY(-9)
def slot(i): return TAB@T_(0,.98-i*.80,.30)
def gone(t): return 8.15
def fn(t):
    o=[(cyc(back=-5.),matte(BG),np.eye(4))]
    # ---- the page
    o.append((rbox(4.9,4.5,.34,.16),glaze('#FFFFFF'),PAGE));o.append((rbox(4.9,.72,.40,.16),glaze(COB),PAGE@T_(0,1.89,0)))
    for q,c in enumerate((CORAL,MARI,MINT)): o.append((sphere(.105,24),glaze(c),PAGE@T_(-2.05+q*.32,1.89,.20)))
    o.append((plate(2.9,.34,.08,.16,.03),glaze('#8FA0FF'),PAGE@T_(.62,1.89,.20)));
    for sx in(-1,1): o.append((rbox(.5,.42,1.1,.12),glaze(INK),PAGE@T_(sx*1.5,-2.42,.05)))
    # ---- the table
    o.append((rbox(4.9,4.5,.34,.16),glaze(COB),TAB));o.append((plate(4.5,.62,.1,.08,.02),mat(COB,.2,.05,tx=headtex()),TAB@T_(0,1.78,.17)))
    for i in range(4): o.append((plate(4.5,.70,.06,.08,.02),matte('#1626A0'),TAB@T_(0,.98-i*.80,.16)))
    for sx in(-1,1): o.append((rbox(.5,.42,1.1,.12),glaze(INK),TAB@T_(sx*1.5,-2.42,.05)))
    # ---- machine state
    gulp=0;work=0;chute=0;lev=0;foc=(0,0);puffs=[]
    for i in range(4):
        u=t-(T0+i*DT)
        if u>.90: gulp+=ring(u-.90,2.5,5.0)
        if .90<u<1.55: work=max(work,ss((u-.9)/.1)*(1-ss((u-1.4)/.15)))
        if u>1.50: chute+=ring(u-1.50,3.0,7.0)
        lev=max(lev,ss((u-.80)/.16)*(1-ss((u-1.10)/.32)) if u>0 else 0)
        for q,d in enumerate((1.0,1.18,1.36)): puffs.append(u-d)
    sq=1-.10*gulp+.05*chute;jx=.035*work*math.sin(t*62);MM=T_(jx,.22,-.35)@S(1/math.sqrt(sq),sq,1/math.sqrt(sq))
    a=lambda m,mt,X:o.append((m,mt,MM@X))
    o.append((rbox(3.7,.24,2.6,.1),glaze(INK),T_(0,.12,-.35)))
    a(rbox(3.05,2.75,2.1,.42,6),glaze(CORAL),T_(0,1.42,0));a(rbox(3.13,.30,2.18,.12),glaze(PAPER),T_(0,.62,0))
    # funnel
    a(lathe(((.34,0),(.42,0),(1.02,.86),(1.10,.86),(1.10,.98),(.94,.98),(.30,.10),(.30,0.)),.03),glaze(MARI),T_(-.62,2.72,0));a(cyl(.5,.16,.05),glaze(INK),T_(-.62,2.80,0))
    # chimney
    a(cyl(.24,.95,.05),glaze(INK),T_(.85,3.15,-.2));a(cyl(.33,.20,.06),glaze(MARI),T_(.85,3.62,-.2))
    # window with tiles tumbling in the warmth
    a(torus(.68,.105),glaze(PAPER),T_(-.42,1.72,1.06)@RX(90));a(cyl(.66,.1,.02),mat('#3A1206',.4,.04,emit=tuple(np.round(np.array([1.0,.36,.08])*(.30+1.5*work),2))),T_(-.42,1.72,1.02)@RX(90))
    for q in range(3):
        an=q*120+t*160/3+260*sum(ss((t-(T0+i*DT)-.9)/.65) for i in range(4))*3;r=.34;a(tile(['S','a','C'][q],.30,.12,.03),glow([MARI,MINT,SKY][q],.55+.5*work),T_(-.42+r*math.cos(math.radians(an)),1.72+r*math.sin(math.radians(an)),1.13)@RZ(an*1.4))
    # lamps and dial
    for q,c in enumerate((MINT,MARI,SKY)):
        on=work*(.5+.5*math.sin(t*22-q*2.1));a(sphere(.12,24),glow(c,.25+2.2*on),T_(.62+q*.34,2.32,1.06))
    a(cyl(.36,.08,.03),glaze(PAPER),T_(.96,1.62,1.06)@RX(90));nd=-50+110*work+8*math.sin(t*40)*work;a(rbox(.05,.27,.04,.018),glaze(CORAL),T_(.96,1.62,1.13)@RZ(-nd)@T_(0,.10,0));a(sphere(.055,16),glaze(INK),T_(.96,1.62,1.13))
    # chute
    a(rbox(.62,1.0,1.25,.14),glaze(INK),T_(1.62,1.06,.15));a(rbox(.9,.14,1.1,.06),glaze(MARI),T_(2.0,.62+.02*chute,.15)@RZ(-14))
    # smoke
    for q,u in enumerate(puffs):
        if 0<u<1.1: k=u/1.1;s_=.30*back(min(1,u/.25),1.5)*(1-k)**.6;M=T_(.85+.35*k+.10*math.sin(q*2+u*5),4.05+1.35*out3(k)*.9,-.55)@S(max(.004,s_))
        else: M=T_(0,-9,0)
        o.append((sphere(1.,28),matte('#FFFFFF'),M))
    # ---- lever, with his hand on it
    piv=np.array([-1.78,1.05,.55]);an=math.radians(mix(32,-48,lev));tip=piv+np.array([-math.sin(an)*.15,math.cos(an)*.95,math.sin(math.radians(mix(-10,46,lev)))*.55])
    o.append((cyl(.2,.32,.05),glaze(INK),T_(*(piv+np.array([.05,0,0])))@RZ(90)));o.append((dyn('lever',_tube_([piv,(piv+tip)/2,tip],.055,10)),glaze(PAPER),np.eye(4)));o.append((sphere(.17,28),glaze(MARI),T_(*tip)))
    # ---- items
    for i in range(4):
        u=t-(T0+i*DT);w=RAW[i][5];sx,sy,rz=SPOT[i];home=PAGE@T_(sx,sy,.24)@RZ(rz)
        # raw plate
        if u<0: M=home
        elif u<.24: k=back(u/.24,2.2);M=home@T_(0,0,.55*k)@S(1+.07*k)
        elif u<.96:
            k=(u-.24)/.72;p0=(home@T_(0,0,.55))[:3,3];p1=np.array([-.62,3.35,-.35]);kk=ss(k)*.35+k*.65;p=p0*(1-kk)+p1*kk;p[1]+=4*(1.35+.28*i)*k*(1-k);s_=mix(1.07,.36,k**1.5);M=T_(*p)@RY(9*(1-k))@RZ(rz-(84+rz)*sss(k*1.08))@RX(-18*math.sin(math.pi*k))@S(s_)
        else:
            v=(t-gone(t)-.10-i*.07)/.42
            M=home@S(max(.001,back(v,1.9))) if v>0 else T_(0,-9,0)
        o.append((plate(w,RH,.16,.12,.04),mat(PAPER,.24,.05,tx=rawtex(i)),M))
        # clean row
        g=(t-gone(t)-i*.06)/.34
        if u<1.50: M=T_(0,-9,0)
        elif u<2.12:
            k=(u-1.50)/.62;p0=np.array([2.05,1.25,.1]);S1=slot(i);p1=S1[:3,3];kk=ss(k);p=p0*(1-kk)+p1*kk;p[1]+=4*(.62+.10*(3-i))*k*(1-k);p[2]+=1.4*math.sin(math.pi*k);s_=mix(.30,1.0,out3(k));M=T_(*p)@RY(-9*kk)@RX(-360*sss(k))@RZ(26*(1-k)**2)@S(s_)
        elif g<=0: q=ring(u-2.12,3.2,7.5);M=slot(i)@T_(0,0,-.05*q)@S(1+.035*q)
        elif g<1: M=slot(i)@T_(0,-.2*in3(g),.5*math.sin(math.pi*g))@RX(150*in3(g))@S(max(.001,1-in3(g)))
        else: M=T_(0,-9,0)
        o.append((plate(4.5,.70,.18,.10,.04),mat(PAPER,.2,.05,tx=rowtex(i)),M))
    # ---- the operator
    pos=np.array((-2.72,0,2.0));yaw=20;root=T_(*pos)@RY(yaw);loc=(np.linalg.inv(root)@np.array([*tip,1]))[:3]
    end=T0+3*DT+2.2;joy=ss((t-end)/.2)*(1-ss((t-8.35)/.35));hop=joy*abs(math.sin(math.pi*(t-end)/.36))
    hy=[(0,-12)];hp=[(0,2)]
    for i in range(4):
        b=T0+i*DT;hy+=[(b+.10,-26),(b+.30,-22),(b+.78,14),(b+1.12,18),(b+1.42,22)];hp+=[(b+.10,0),(b+.30,-4),(b+.70,-20),(b+1.0,8),(b+1.42,0)]
    hy+=[(end,24),(8.2,6),(8.6,-14),(9.0,-12)];hp+=[(end,-4),(8.2,-2),(9.0,2)]
    rh=mixv(loc,(.80,1.95,.2),joy);lh=mixv((-.82,.72+.05*math.sin(t*4.2),.25),(-.80,1.95,.2),joy)
    o+=robot(pos=(pos[0],.34*hop,pos[2]),yaw=yaw,rh=rh,lh=lh,lean=6*lev,tilt=-5*lev,squash=1-.06*lev-.05*joy*(1-min(1,3*hop)),head=(track(t,hy),track(t,hp),-4*lev),happy=1 if joy>.5 else 0,look=(.0,0),blink=1 if ((t+1.1)%2.25)<.08 else 0,ant=.5*ring(t%DT,2,4),rf=(.22,.0,.05))
    return o
from kit import _tube as _tube_
