# Contact: he waves, and colour runs through the wall
from robot import *; import film, kit
T_=kit.T
SPP=5
W,H,T=1236,480,4.0;ROI=(610,0,1236,480)
def setup():
    lights([light_rect((-9,12,13),(1,1.6,0),11,11,'#FFF0DC',9.8),light_rect((11,7,3),(1,1.6,0),4,6,'#BFD4FF',7)])
    env((.52,.58,.76),(.46,.49,.60),(.28,.30,.38))
    D=26;f=2*math.degrees(math.atan(14.2*H/W/2/D));p=math.radians(7);l=(0,1.72,0);cam((0,l[1]+D*math.sin(p),D*math.cos(p)),l,f,0,D,-1.18,.10)
rs=np.random.RandomState(11);C_=.86
WALL=[(i,j,(i+.5)*C_-9.2,(j+.5)*C_-.02,rs.choice(list('abcdABCDabcdS')),rs.choice(['#2A42E0','#2036C8','#263CD6','#1C30BA']),rs.choice([.10,.18,.26,.32]),[MARI,CORAL,MINT,SKY,LILAC,PAPER][rs.randint(6)]) for i in range(0,20) for j in range(0,6)]
PL=prism_=None
def plane_mesh():
    v=np.array([(0,0,1.),(-.62,.10,-.62),(-.07,.0,-.62),(0,-.26,-.55),(.07,.0,-.62),(.62,.10,-.62)]);F_=[(0,1,2),(0,2,3),(0,3,4),(0,4,5)];V=[];N=[];X=[]
    for s in(1,-1):
        for a,b,c in F_:
            n=np.cross(v[b]-v[a],v[c]-v[a])*s;n/=np.linalg.norm(n);o=len(V);V+=[v[a]+n*.012,v[b]+n*.012,v[c]+n*.012];N+=[n]*3;X.append((o,o+1,o+2))
    return np.array(V),np.array(N),np.array(X)
@cached
def dart(): return plane_mesh()
def fn(t):
    o=[(plane(80),mat(COB,.34,.05),np.eye(4)),(rbox(80,30,.5,.05),matte('#1E33C4'),T_(0,14,-2.35))]
    for i,j,x,y,m,c,d,hue in WALL:
        fade=ss((x+3.4)/2.4)
        if fade<=.004: continue
        d2=max(.02,d*fade);r=math.hypot(x-.6,y-1.9);on=0;z=0
        for q in(0,1):
            u=(t-.35-q*2.0-r*.115)%T
            if u<.75 and fade>.55 and r>1.2: on=max(on,math.sin(math.pi*u/.75));z+=.30*math.sin(math.pi*u/.75);turn=u/.75
        col=c;tn=0
        if on>0: tn=360*sss(turn);col=hue if .28<turn<.72 else c
        o.append((tile(m,C_*.97,.34,.03),mat(col,.2,.05),T_(x,y,-2.1+d2-.17+z)@RY(tn)))
    # him, with a letter
    k=2*math.pi*t/T;w=math.sin(2*math.pi*t*1.75);hopu=(t%2.0);hp=.26*4*cl((hopu-.12)/.42)*(1-cl((hopu-.12)/.42));lnd=math.exp(-9*(hopu-.54)) if hopu>.54 else 0;cr=math.exp(-((hopu-.06)/.05)**2)
    o.append((cyl(1.25,.26,.09,64),glaze(PAPER),T_(.55,.13,0)));o.append((cyl(1.05,.10,.04,64),glaze(MARI),T_(.55,.29,0)))
    P0=np.array((.55,.34+hp,0));yaw=-10+4*math.sin(k);sq=1-.13*lnd*math.cos(18*(hopu-.54))-.10*cr+.05*(hp>0);lh=(-1.0,.98+.05*math.sin(2*k),.52)
    o+=robot(pos=tuple(P0),yaw=yaw,rh=(1.0+.24*w,1.88,.18),lh=lh,squash=sq,head=(0,-3,7*math.sin(2*k)),tilt=-3+3*math.sin(2*k),happy=1 if hopu<1.45 else 0,lf=(-.2,.35*hp,.05),rf=(.2,.35*hp,.05),blink=1 if 1.75<hopu<1.83 else 0,ant=.5*w)
    R_=T_(*P0)@RY(yaw)@S(1/math.sqrt(sq),sq,1/math.sqrt(sq))@T_(lh[0]-.30,lh[1]+.16,lh[2]+.05)@RZ(10+5*math.sin(2*k))@RY(8)
    o.append((plate(1.08,.74,.10,.07,.03),glaze(PAPER),R_));o.append((prism(((-.47,.30),(0,-.08),(.47,.30)),.05,.02),glaze(CORAL),R_@T_(0,.02,.06)));o.append((cyl(.09,.05,.02),glaze(MARI),R_@T_(0,-.02,.10)@RX(90)))
    # paper planes
    for q in range(3):
        a=2*math.pi*(t/T+q/3);rx,rz=2.75+.22*q,1.5;y=lambda a:2.25-1.25*math.cos(a)+.16*math.sin(a*2+q*1.3)
        p=np.array((.55+rx*math.sin(a),y(a),rz*math.cos(a)+.2));e=.02;p2=np.array((.55+rx*math.sin(a+e),y(a+e),rz*math.cos(a+e)+.2));d=(p2-p)/np.linalg.norm(p2-p)
        o.append((dart(),soft([PAPER,MARI,MINT][q]),T_(*p)@RY(math.degrees(math.atan2(d[0],d[2])))@RX(-math.degrees(math.asin(d[1])))@RZ(26)@S(.62)))
    return o
