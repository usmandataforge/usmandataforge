import sys,os,glob,time,numpy as np,cv2,io
import lib
from lib import text,para,width,INK
from tx import svg_rgba
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));FR=HERE+'/frames/';OUT=HERE+'/../assets/'
W_='#FFFFFF'
def rmask(w,h,m,r,ss=4):
    a=np.zeros((h*ss,w*ss),np.uint8);x0,y0,x1,y1=[int(v*ss) for v in(m,m,w-m,h-m)];R=int(r*ss)
    cv2.rectangle(a,(x0+R,y0),(x1-R-1,y1-1),255,-1);cv2.rectangle(a,(x0,y0+R),(x1-1,y1-R-1),255,-1)
    for cx,cy in((x0+R,y0+R),(x1-R-1,y0+R),(x0+R,y1-R-1),(x1-R-1,y1-R-1)): cv2.circle(a,(cx,cy),R,255,-1)
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
def over(img,ov):
    a=ov[...,3:4].astype(np.uint16);return ((ov[...,:3].astype(np.uint16)*a+img.astype(np.uint16)*(255-a)+127)//255).astype(np.uint8)
def frames(name,roi,hold=1,step=1):
    """full frames: a clean still everywhere, the moving part on top with a soft edge, tiny flicker held back"""
    bg=cv2.cvtColor(cv2.imread(FR+name+'/bg.png'),cv2.COLOR_BGR2RGB);x0,y0,x1,y1=roi;H,Wd=bg.shape[:2];h,w=y1-y0,x1-x0
    f=np.ones((h,w),np.float32);n=5 if name=='shop' else 26;r=np.linspace(0,1,n)
    if y0>0:f[:n]*=r[:,None]
    if y1<H:f[-n:]*=r[::-1][:,None]
    if x0>0:f[:,:n]*=r
    if x1<Wd:f[:,-n:]*=r[::-1]
    f3=cv2.merge([f]*3);prev=None;k=np.ones((5,5),np.uint8);base=bg[y0:y1,x0:x1].astype(np.float32)
    lit=cv2.imread(FR+name+'/lit.png') if name=='hero' else None;n_=-1
    if lit is not None: lit=cv2.cvtColor(lit,cv2.COLOR_BGR2RGB).astype(np.float32);bg0=bg.astype(np.float32)
    for p in sorted(glob.glob(FR+name+'/[0-9]*.png'))[::step]:
        if '.tmp' in p: continue
        c=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB);md=cv2.medianBlur(c,5);bad=(md.astype(int).sum(2)-c.astype(int).sum(2)>120)&(c.max(2)<6);c[bad]=md[bad]
        if prev is not None:
            d=cv2.absdiff(cv2.blur(c,(3,3)),cv2.blur(prev,(3,3))).max(2);m=cv2.dilate((d>hold).astype(np.uint8),k);c=np.where(m[...,None]>0,c,prev)
        n_+=step
        if lit is not None: # the floor below the moving part takes the colour of the letters above it
            q=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
            t=n_/25;kk=[q((t-th-.12)/.6)-q((t-6.72-i*.1-.08)/.6) for i,th in enumerate((.85,1.60,2.35,3.60,4.45))]
            w_=np.interp((np.arange(Wd)-618)/50.65,[-10.5,-7.5,-6.5,-3.5,-2.5,1.5,2.5,5.5,6.5,10.5],[v for v in kk for _ in(0,1)])[None,:,None].astype(np.float32)
            z=y1-n;bg=bg0.astype(np.uint8);bg[z:]=(bg0[z:]*(1-w_)+lit[z:]*w_+.5).astype(np.uint8);base=bg[y0:y1,x0:x1].astype(np.float32)
        prev=c;o=bg.copy();o[y0:y1,x0:x1]=(c*f3+base*(1-f3)+.5).astype(np.uint8);yield o
def save(path,fr,mask,ms=40,q=72,method=4):
    im=[Image.fromarray(np.dstack([f,mask])) for f in fr];im[0].save(path,save_all=True,append_images=im[1:],duration=ms,loop=0,quality=q,method=method,minimize_size=False,allow_mixed=False,kmin=13,kmax=25);return os.path.getsize(path)
CARDS={ # title, description, made with, ink, roi
'sfx':('motion-sfx','Motion SFX','18 kinds of sound effect, made by code and placed on the exact frame of the movement.','Node and FFmpeg',INK),
'editor':('motion-video-editor','Motion Video Editor','Cuts the pauses, adds captions and sound, and waits for your yes before the final render.','HyperFrames and FFmpeg',W_),
'stage':('ultimate-3d-animation-studio','Ultimate 3D Animation Studio','Turns an idea into a finished 3D film, with characters, voices, lip-sync and music.','Python, Blender and FFmpeg',INK),
'hoops':('prompt-motion-studio','Prompt Motion Studio','Takes a video from first idea to export: storyboard, AI prompts, motion, color and sound.','Claude skill with Python checks',INK),
'prompt':('prompt-engineering-master','Prompt Engineering Master','Writes, debugs, tests and secures prompts for Claude, GPT, Gemini and open-weight models.','Claude skill with test sets',INK),
'social':('social-graphics','Social Media Graphics Designer','Designs posts, carousels, stories and ads, checks each one, and exports the files.','Claude skill with Python and HTML',INK)}
def cardtext(t,d,m,c,w=410,h=322):
    b=text(t,27,230,'d7',24 if width(t,'d7',24)<352 else 22,c,ls=-.2);p,k=para(d,27,255,'s4',15.8,c,354,1.36);assert k<=2,(t,k)
    return svg_rgba(w,h,b+p+text(m,27,302,'s6',14.2,c),2)
MARI='#FFC23A';PLUM='#6B1F4A';PALE='#DDE2FF'
import subprocess
def save_avif(path,fr,mask,crf=30,fps=25,preset=5):
    h,w=fr[0].shape[:2];h-=h%2;w-=w%2
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(fps),'-i','-','-filter_complex','[0:v]split[a][b];[a]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le[c];[b]alphaextract,scale=in_range=pc:out_range=pc,format=gray10le[m]','-map','[c]','-map','[m]','-c:v:0','libsvtav1','-crf:v:0',str(crf),'-preset:v:0',str(preset),'-g:v:0','500','-color_primaries','bt709','-color_trc','iec61966-2-1','-colorspace','bt709','-color_range:v:1','pc','-c:v:1','libaom-av1','-crf:v:1','12','-b:v:1','0','-cpu-used:v:1','8','-g:v:1','500','-loop','0',path],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for f in fr: p.stdin.write(np.dstack([f[:h,:w],mask[:h,:w]]).tobytes())
        p.stdin.close()
    except BrokenPipeError: pass
    e=p.stderr.read().decode();p.wait()
    if p.returncode: print(path,e[-600:])
    return os.path.getsize(path)
def ext(a,top=0,bot=0):
    """more wall above or more floor below, continuing the last colours smoothly"""
    def strip(row,n): r=cv2.GaussianBlur(row.mean(0,keepdims=True).astype(np.float32),(0,0),24,borderType=cv2.BORDER_REPLICATE);return np.repeat(r,n,0)
    p=[]
    if top:p.append(strip(a[:6],top))
    p.append(a.astype(np.float32))
    if bot:p.append(strip(a[-6:],bot))
    o=np.concatenate(p)
    return (o+.5).clip(0,255).astype(np.uint8)
MAIL='usman.dataforge@gmail.com'
def button(x,y,s,c=INK,bg=MARI):
    w=width(MAIL,'s6',s)+2*s*1.15;h=s*2.6
    return f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="9" fill="{bg}"/>'+text(MAIL,x+s*1.15,y+h/2+s*.33,'s6',s,c)
HERO='I turn messy websites into clean data, and build open-source Claude skills for video, sound and design.'
SHOP='A skincare shop starter with product pages, a cart, cash on delivery checkout and an admin page.'
def T_hero(): return text('Muhammad Usman',56,447,'d7',38,W_,ls=-.4)+text('Python developer and web scraper',56,480,'s5',18.5,MARI)+para(HERO,462,434,'s4',18.5,PALE,312,1.42)[0]
def T_hero_n(): return text('Muhammad Usman',24,254,'d7',35.5,W_,ls=-.4)+text('Python developer and web scraper',24,287,'s5',18.6,MARI)+para(HERO,24,322,'s4',18.2,PALE,362,1.42)[0]
def T_machine(): return text('Messy page in, clean table out',34,54,'d7',29,INK,ls=-.3)+text('Products are made up',790,53,'s4',14.5,'#3E4678','end')
def T_machine_n(): return text('Messy page in, clean table out',24,47,'d7',24.6,INK,ls=-.3)+text('Products are made up',24,72,'s4',15.2,'#3E4678')
def T_shop(): return text('Glowhance',36,122,'d7',38,PLUM,ls=-.4)+para(SHOP,36,157,'s4',17.6,'#4B1433',292,1.42)[0]+text('React, Vite, PHP and MySQL',36,253,'s6',14.6,'#4B1433')
def T_shop_n(): return text('Glowhance',24,293,'d7',28,PLUM,ls=-.3)+para(SHOP,24,320,'s4',16,'#4B1433',360,1.38)[0]+text('React, Vite, PHP and MySQL',24,372,'s6',14.4,'#4B1433')
def T_hello(): return text('Need data from a website?',36,118,'d7',31,W_,ls=-.4)+text('Send me the link and the columns you want.',36,150,'s4',18,PALE)+button(36,178,18)
def T_hello_n(): return text('Need data from a website?',24,322,'d7',27.6,W_,ls=-.3)+text('Send me the link and the columns you want.',24,352,'s4',17.4,PALE)+button(24,374,18.2)
# name: (file, roi, still time, wide text, narrow crop x0..x1, top add, bottom add, narrow text)
WIDE={'hero':('hero',(0,0,1236,612),5.72,T_hero,(26,1210),0,None,T_hero_n,398),
'machine':('scraping',(0,92,1236,640),7.88,T_machine,(0,1236),96,None,T_machine_n,None),
'shop':('glowhance',(500,0,1236,480),1.6,T_shop,(486,1236),0,None,T_shop_n,392),
'hello':('contact',(610,0,1236,480),1.0,T_hello,(566,1236),0,None,T_hello_n,442)}
def wide(name,var):
    f,roi,st,tw,(a,b),top,_,tn,hh=WIDE[name];src=frames(name,roi);out=[]
    if var=='wide':
        ov=None
        for im in src:
            if ov is None: H,Wd=im.shape[:2];ov=svg_rgba(824,round(H/1.5,2),tw(),1.5);ov=cv2.resize(ov,(Wd,H),interpolation=cv2.INTER_AREA) if ov.shape[:2]!=(H,Wd) else ov
            out.append(over(im,ov))
        return out,rmask(out[0].shape[1],out[0].shape[0],7.5,21)
    ov=None
    for im in src:
        im=im[:,a:b];s=820/im.shape[1];im=cv2.resize(im,(820,round(im.shape[0]*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
        H=(hh*2) if hh else im.shape[0]+top;H+=H%2
        im=ext(im,top,max(0,H-top-im.shape[0]))[:H]
        if ov is None: ov=svg_rgba(410,H/2,tn(),2)
        out.append(over(im,ov))
    return out,rmask(820,H,10,30)
def deliver(base,out,mask,still,q=80,crf=27):
    if out[0].shape[1]>1000: q=64
    a=save(OUT+base+'.webp',out,mask,q=q);b=save_avif(OUT+base+'.avif',out,mask,crf);Image.fromarray(np.dstack([out[still],mask])).save(OUT+base+'-still.webp',quality=86,method=6)
    print(f'{base:34s} {out[0].shape[1]}x{out[0].shape[0]} {len(out)} frames  webp {a/1e6:.2f} MB  avif {b/1e6:.2f} MB',flush=True)
LINKS={'link_mail':('link-email','Email me','usman.dataforge@gmail.com'),'link_kaggle':('link-kaggle','Kaggle','usmandatascientist'),'link_x':('link-x','X','@MUsman132')}
def link(name):
    f,t,v=LINKS[name];ov=svg_rgba(271,168,text(t,20,129,'d7',21,INK,ls=-.2)+text(v,20,151,'s5',14.6,INK),2)
    return f,[over(a,ov) for a in frames(name,(0,0,542,212))],rmask(542,336,10,26)
STILL={'sfx':15,'editor':12,'stage':56,'hoops':28,'prompt':100,'social':20}
if __name__=='__main__':
    for x in sys.argv[1].split(','):
        if x in LINKS: f,out,m=link(x);deliver(f,out,m,60)
        elif x in CARDS:
            f=CARDS[x][0];H=644;ov=cardtext(*CARDS[x][1:]);out=[over(ext(a,0,H-a.shape[0]),ov) for a in frames(x,(0,0,820,392))];deliver(f,out,rmask(820,H,10,30),STILL[x])
        else:
            for v in('wide','narrow'): out,m=wide(x,v);deliver(WIDE[x][0]+('' if v=='wide' else '-narrow'),out,m,round(WIDE[x][2]*25))
