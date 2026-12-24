import uharfbuzz as hb, math, os, tempfile
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from functools import lru_cache
HERE=os.path.dirname(os.path.abspath(__file__))
B=os.path.join(HERE,'node_modules/@fontsource/')
FILES={'d5':'funnel-display/files/funnel-display-latin-500-normal.woff2','d7':'funnel-display/files/funnel-display-latin-700-normal.woff2',
 's4':'funnel-sans/files/funnel-sans-latin-400-normal.woff2','s5':'funnel-sans/files/funnel-sans-latin-500-normal.woff2','s6':'funnel-sans/files/funnel-sans-latin-600-normal.woff2'}
COB='#2136CF'; INK='#0B1240'; PAPER='#F2F4FF'; MARI='#FFC02E'; CORAL='#FF7457'; MINT='#3ED6B5'; LILAC='#B8A6FF'; SKY='#86C9FF'; PEACH='#FFD9CB'; PLUM='#6B1F4A'

@lru_cache(None)
def font(k):
    t=TTFont(B+FILES[k]); t.flavor=None; p=os.path.join(tempfile.gettempdir(),f'{k}.ttf'); t.save(p)
    f=hb.Font(hb.Face(hb.Blob.from_file_path(p))); return t,t.getGlyphSet(),t.getGlyphOrder(),f,t['head'].unitsPerEm
def shape(s,k):
    t,gs,order,f,upm=font(k); b=hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f,b,{'kern':True,'liga':True})
    return [(order[i.codepoint],p.x_advance,p.x_offset) for i,p in zip(b.glyph_infos,b.glyph_positions)]
def width(s,k,size,ls=0):
    return sum(a for _,a,_ in shape(s,k))*size/font(k)[4]+ls*len(s)
def text(s,x,y,k,size,fill,anchor='start',ls=0,extra=''):
    t,gs,order,f,upm=font(k); sc=size/upm
    w=width(s,k,size,ls)
    x0=x-(w if anchor=='end' else w/2 if anchor=='middle' else 0)
    pen=SVGPathPen(gs,ntos=lambda v:('%.2f'%v).rstrip('0').rstrip('.'))
    for g,a,o in shape(s,k):
        gs[g].draw(TransformPen(pen,(sc,0,0,-sc,x0+o*sc,y))); x0+=a*sc+ls
    return f'<path d="{pen.getCommands()}" fill="{fill}"{(" "+extra) if extra else ""}/>'
def wrap(s,k,size,maxw):
    out=[];cur=''
    for w in s.split():
        c=(cur+' '+w).strip()
        if width(c,k,size)<=maxw: cur=c
        else: out.append(cur);cur=w
    return out+[cur]
def para(s,x,y,k,size,fill,maxw,lh=1.4,anchor='start'):
    ls=wrap(s,k,size,maxw); return ''.join(text(l,x,y+i*size*lh,k,size,fill,anchor) for i,l in enumerate(ls)),len(ls)

# --- modules: one cell, several glazed shapes. (cx,cy) is the cell centre, s its size, g the grout
def n(v): return ('%.2f'%v).rstrip('0').rstrip('.')
def mod(ch,s,g=1.4):
    a=s/2-g/2; r=2*a
    if ch=='S': return f'M{n(-a)} {n(-a)}H{n(a)}V{n(a)}H{n(-a)}Z'
    q={'a':(-1,-1),'b':(1,-1),'c':(1,1),'d':(-1,1)}
    if ch in q:                           # quarter disc centred on a corner
        sx,sy=q[ch]; cx,cy=sx*a,sy*a
        return f'M{n(cx)} {n(cy)}L{n(-cx)} {n(cy)}A{n(r)} {n(r)} 0 0 {1 if sx*sy>0 else 0} {n(cx)} {n(-cy)}Z'
    t={'A':(-1,-1),'B':(1,-1),'C':(1,1),'D':(-1,1)}
    if ch in t:
        sx,sy=t[ch]; cx,cy=sx*a,sy*a
        return f'M{n(cx)} {n(cy)}L{n(-cx)} {n(cy)}L{n(cx)} {n(-cy)}Z'
    if ch=='o': return f'M{n(-a)} 0A{n(a)} {n(a)} 0 1 1 {n(a)} 0A{n(a)} {n(a)} 0 1 1 {n(-a)} 0Z'
LET={
'U':['S.S','S.S','S.S','S.S','bSa'],
'S':['cSS','S..','bSd','..S','SSa'],
'M':['SDCS','SBAS','S..S','S..S','S..S'],
'A':['cSd','S.S','SSS','S.S','S.S'],
'N':['SD.S','SBDS','S.BS','S..S','S..S'],
}
def card_path(x,y,w,h,big,R=54,r=6):
    """rectangle with one large quarter-round corner, like the tiles. big in tl,tr,br,bl"""
    c={k:(R if k==big else r) for k in('tl','tr','br','bl')}
    return (f'M{n(x+c["tl"])} {n(y)}H{n(x+w-c["tr"])}A{c["tr"]} {c["tr"]} 0 0 1 {n(x+w)} {n(y+c["tr"])}V{n(y+h-c["br"])}A{c["br"]} {c["br"]} 0 0 1 {n(x+w-c["br"])} {n(y+h)}'
            f'H{n(x+c["bl"])}A{c["bl"]} {c["bl"]} 0 0 1 {n(x)} {n(y+h-c["bl"])}V{n(y+c["tl"])}A{c["tl"]} {c["tl"]} 0 0 1 {n(x+c["tl"])} {n(y)}Z')
RM='@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
def svg(w,h,title,desc,css,body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
            f'<style>{css}{RM}</style>{body}</svg>')
def save(name,s):
    p=os.path.join(HERE,'..','assets',f'{name}.svg'); open(p,'w').write(s); print(name,len(s)//1024,'KB')
