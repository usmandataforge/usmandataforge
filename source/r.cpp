// Small CPU path tracer: Embree for rays, OIDN for noise. Rect lights with MIS, sky dome, glazed/metal/glass/emissive
// surfaces, textures, thin-lens focus, per-ray motion blur, optional region of interest.
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.hpp>
#include <vector>
#include <cmath>
#include <thread>
#include <atomic>
#include <cstring>
#include <cstdio>
#include <algorithm>
#include <immintrin.h>
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V norm(V a){float l=len(a);return l>1e-20f?a*(1/l):V{0,1,0};}
static inline float mx(V a){return std::max(a.x,std::max(a.y,a.z));}
static inline V lerp(V a,V b,float t){return a*(1-t)+b*t;}
static const float PI=3.14159265358979f;
struct Mesh{RTCScene sc=nullptr;std::vector<V>v,n;std::vector<float>uv;std::vector<unsigned>ix;};
struct Mat{V col;float rough,f0,metal;V emit;int tex;float trans,ior;V absorb;float camvis;};
struct Tex{int w,h;std::vector<float>d;};
struct Inst{int mesh,mat;float m0[12],m1[12],n0[9],n1[9];bool mov;};
struct Light{V c,u,v,e,n;float area;};
static RTCDevice dev=nullptr;static RTCScene top=nullptr;static oidn::DeviceRef od;
static std::vector<Mesh>meshes;static std::vector<Mat>mats;static std::vector<Tex>texs;static std::vector<Inst>inst;static std::vector<Light>lights;
static V camp,camf,camr,camu;static float tanfov,aper,focusd,shx=0,shy=0;static V envz,envh,envg;static float clampv=6;
static void invT(const float*m,float*o){ // inverse transpose of 3x3 in row-major 3x4
 float a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],h=m[9],i=m[10];
 float A=e*i-f*h,B=-(d*i-f*g),C=d*h-e*g,det=a*A+b*B+c*C;float s=det>=0?1.f:-1.f; (void)s;
 float k=fabsf(det)>1e-30f?1/det:0;
 o[0]=A*k;o[1]=B*k;o[2]=C*k;o[3]=-(b*i-c*h)*k;o[4]=(a*i-c*g)*k;o[5]=-(a*h-b*g)*k;o[6]=(b*f-c*e)*k;o[7]=-(a*f-c*d)*k;o[8]=(a*e-b*d)*k;}
extern "C"{
void r_init(){if(dev)return;dev=rtcNewDevice("threads=2");od=oidn::newDevice(oidn::DeviceType::CPU);od.commit();}
static void build(Mesh&m){
 if(m.sc)rtcReleaseScene(m.sc);
 m.sc=rtcNewScene(dev);rtcSetSceneBuildQuality(m.sc,RTC_BUILD_QUALITY_MEDIUM);
 RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
 float*vb=(float*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,m.v.size());memcpy(vb,m.v.data(),m.v.size()*12);
 unsigned*ib=(unsigned*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,m.ix.size()/3);memcpy(ib,m.ix.data(),m.ix.size()*4);
 rtcCommitGeometry(g);rtcAttachGeometry(m.sc,g);rtcReleaseGeometry(g);rtcCommitScene(m.sc);}
int r_mesh(int id,int nv,const float*v,const float*n,const float*uv,int nt,const unsigned*t){
 if(id<0){id=meshes.size();meshes.emplace_back();}
 Mesh&m=meshes[id];m.v.assign((V*)v,(V*)v+nv);m.n.assign((V*)n,(V*)n+nv);m.uv.assign(uv,uv+2*nv);m.ix.assign(t,t+3*nt);build(m);return id;}
int r_mat(const float*p,int tex){Mat m;m.col={p[0],p[1],p[2]};m.rough=p[3];m.f0=p[4];m.metal=p[5];m.emit={p[6],p[7],p[8]};m.trans=p[9];m.ior=p[10];m.absorb={p[11],p[12],p[13]};m.camvis=p[14];m.tex=tex;mats.push_back(m);return mats.size()-1;}
int r_tex(int w,int h,const float*rgba){Tex t;t.w=w;t.h=h;t.d.assign(rgba,rgba+4*w*h);texs.push_back(std::move(t));return texs.size()-1;}
void r_lights(int n,const float*p){lights.clear();for(int i=0;i<n;i++,p+=12){Light l;l.c={p[0],p[1],p[2]};l.u={p[3],p[4],p[5]};l.v={p[6],p[7],p[8]};l.e={p[9],p[10],p[11]};V x=cross(l.u,l.v);l.area=4*len(x);l.n=norm(x);lights.push_back(l);}}
void r_env(const float*p){envz={p[0],p[1],p[2]};envh={p[3],p[4],p[5]};envg={p[6],p[7],p[8]};}
void r_cam(const float*p){camp={p[0],p[1],p[2]};V t={p[3],p[4],p[5]};camf=norm(t-camp);camr=norm(cross(camf,V{0,1,0}));camu=cross(camr,camf);tanfov=tanf(p[6]*.5f*PI/180);aper=p[7];focusd=p[8]>0?p[8]:len(t-camp);shx=p[9];shy=p[10];}
void r_scene(int n,const int*mm,const float*x0,const float*x1,const unsigned char*mov){
 if(top)rtcReleaseScene(top);
 top=rtcNewScene(dev);rtcSetSceneBuildQuality(top,RTC_BUILD_QUALITY_MEDIUM);inst.resize(n);
 for(int i=0;i<n;i++){Inst&I=inst[i];I.mesh=mm[2*i];I.mat=mm[2*i+1];memcpy(I.m0,x0+12*i,48);memcpy(I.m1,x1+12*i,48);I.mov=mov[i];invT(I.m0,I.n0);if(I.mov)invT(I.m1,I.n1);
  RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(g,meshes[I.mesh].sc);rtcSetGeometryTimeStepCount(g,I.mov?2:1);
  rtcSetGeometryTransform(g,0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,I.m0);if(I.mov)rtcSetGeometryTransform(g,1,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,I.m1);
  rtcCommitGeometry(g);rtcAttachGeometryByID(top,g,i);rtcReleaseGeometry(g);}
 rtcCommitScene(top);}
}
static inline unsigned h32(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline unsigned hc(unsigned a,unsigned b){return h32(a^(h32(b)+0x9e3779b9u+(a<<6)+(a>>2)));}
static inline unsigned rev(unsigned x){x=__builtin_bswap32(x);x=((x&0x0f0f0f0f)<<4)|((x>>4)&0x0f0f0f0f);x=((x&0x33333333)<<2)|((x>>2)&0x33333333);x=((x&0x55555555)<<1)|((x>>1)&0x55555555);return x;}
static inline unsigned lk(unsigned x,unsigned s){x+=s;x^=x*0x6c50b47cu;x^=x*0xb82f1e52u;x^=x*0xc7afe638u;x^=x*0x8d22f6e6u;return x;}
static inline unsigned nus(unsigned x,unsigned s){return rev(lk(rev(x),s));}
static inline unsigned sob1(unsigned i){unsigned r=0;for(unsigned v=1u<<31;i;i>>=1,v^=v>>1)if(i&1)r^=v;return r;}
struct Smp{unsigned seed,i,d;
 inline void two(float&a,float&b){unsigned s=hc(seed,d++);unsigned j=nus(i,s);unsigned x=rev(j),y=sob1(j);a=nus(x,hc(s,1))*2.3283063e-10f;b=nus(y,hc(s,2))*2.3283063e-10f;a=std::min(a,.999999f);b=std::min(b,.999999f);}
};
static inline V env(V d){float t=d.y;if(t>=0){t=sqrtf(t);return lerp(envh,envz,t);}t=std::min(1.f,-t*4);return lerp(envh,envg,t);}
static inline void basis(V n,V&a,V&b){float s=copysignf(1.f,n.z),c=-1/(s+n.z),d=n.x*n.y*c;a={1+s*n.x*n.x*c,s*d,-s*n.x};b={d,s+n.y*n.y*c,-n.y};}
static inline float Dg(float nh,float a){float a2=a*a,d=nh*nh*(a2-1)+1;return a2/(PI*d*d+1e-12f);}
static inline float G1(float nv,float a){float a2=a*a;return 2*nv/(nv+sqrtf(a2+(1-a2)*nv*nv)+1e-9f);}
static inline float lightpdf(const Light&l,V p,V d,float t){float c=-dot(l.n,d);return c>1e-6f?t*t/(l.area*c):0;}
static bool hitlight(V o,V d,float tmax,float&t,int&id){id=-1;t=tmax;for(size_t i=0;i<lights.size();i++){const Light&l=lights[i];float dn=dot(l.n,d);if(dn>=-1e-6f)continue;float k=dot(l.c-o,l.n)/dn;if(k<=1e-3f||k>=t)continue;V p=o+d*k-l.c;float a=dot(p,l.u)/dot(l.u,l.u),b=dot(p,l.v)/dot(l.v,l.v);if(fabsf(a)<=1&&fabsf(b)<=1){t=k;id=i;}}return id>=0;}
static V shadow(V o,V d,float tmax,float time){ // glass lets tinted light through
 V T{1,1,1};float t0=1e-3f;
 for(int k=0;k<8;k++){RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=t0;r.ray.tfar=tmax;r.ray.time=time;r.ray.mask=-1;r.ray.flags=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
  static thread_local RTCIntersectArguments a;rtcInitIntersectArguments(&a);a.flags=RTC_RAY_QUERY_FLAG_INCOHERENT;rtcIntersect1(top,&r,&a);
  if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return T;const Mat&m=mats[inst[r.hit.instID[0]].mat];
  if(m.trans<=0)return{0,0,0};T=T*lerp(V{1,1,1},m.col,.5f)*.93f;t0=r.ray.tfar+1e-3f;if(t0>=tmax)return T;}
 return T;}
static bool haveglass=false;
static inline V vis(V o,V d,float tmax,float time){
 if(haveglass)return shadow(o,d,tmax,time);
 RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=1e-3f;r.tfar=tmax;r.time=time;r.mask=-1;r.flags=0;
 RTCOccludedArguments a;rtcInitOccludedArguments(&a);rtcOccluded1(top,&r,&a);return r.tfar<0?V{0,0,0}:V{1,1,1};}
static V trace(V o,V d,Smp&s,float time,int maxd,V&alb,V&nrm){
 V L{0,0,0},T{1,1,1};bool delta=true;float ppdf=1;bool got=false;float tn=1e-3f;
 for(int dep=0;dep<=maxd;dep++){
  RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=1e30f;r.ray.time=time;r.ray.mask=-1;r.ray.flags=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
  RTCIntersectArguments a;rtcInitIntersectArguments(&a);if(dep==0)a.flags=RTC_RAY_QUERY_FLAG_COHERENT;rtcIntersect1(top,&r,&a);
  bool hit=r.hit.geomID!=RTC_INVALID_GEOMETRY_ID;
  if(dep>0){float tl;int id;if(hitlight(o,d,hit?r.ray.tfar:1e30f,tl,id)){float w=1;if(!delta){float pl=lightpdf(lights[id],o,d,tl);w=ppdf*ppdf/(ppdf*ppdf+pl*pl);}V c=T*lights[id].e*w;if(!delta||dep>1){float m=mx(c);if(m>clampv)c=c*(clampv/m);}L=L+c;return L;}}
  if(!hit){V e=env(d);V c=T*e;L=L+c;if(!got){alb={std::min(1.f,e.x),std::min(1.f,e.y),std::min(1.f,e.z)};}return L;}
  const Inst&I=inst[r.hit.instID[0]];const Mesh&M=meshes[I.mesh];const Mat&m=mats[I.mat];
  const unsigned*ix=&M.ix[3*r.hit.primID];float u=r.hit.u,v=r.hit.v,w=1-u-v;
  V n=M.n[ix[0]]*w+M.n[ix[1]]*u+M.n[ix[2]]*v;V ng{r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z};
  float N[9];if(I.mov){for(int k=0;k<9;k++)N[k]=I.n0[k]*(1-time)+I.n1[k]*time;}else memcpy(N,I.n0,36);
  auto tr=[&](V q){return V{N[0]*q.x+N[1]*q.y+N[2]*q.z,N[3]*q.x+N[4]*q.y+N[5]*q.z,N[6]*q.x+N[7]*q.y+N[8]*q.z};};
  n=norm(tr(n));ng=norm(tr(ng));V p=o+d*r.ray.tfar;V vw=d*-1;
  V col=m.col;float ta=0;V em=m.emit;
  if(m.tex>=0){const Tex&t=texs[m.tex];float tu=M.uv[2*ix[0]]*w+M.uv[2*ix[1]]*u+M.uv[2*ix[2]]*v,tv=M.uv[2*ix[0]+1]*w+M.uv[2*ix[1]+1]*u+M.uv[2*ix[2]+1]*v;
   if(tu>=0&&tu<=1&&tv>=0&&tv<=1){float x=tu*t.w-.5f,y=tv*t.h-.5f;int x0=(int)floorf(x),y0=(int)floorf(y);float fx=x-x0,fy=y-y0;float c[4]={0,0,0,0};
    for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=std::clamp(x0+i,0,t.w-1),Y=std::clamp(y0+j,0,t.h-1);float q=(i?fx:1-fx)*(j?fy:1-fy);const float*z=&t.d[4*(Y*t.w+X)];for(int k=0;k<4;k++)c[k]+=q*z[k];}
    ta=c[3];col=lerp(col,V{c[0],c[1],c[2]},ta);if(mx(m.emit)>0)em=lerp(m.emit,V{c[0],c[1],c[2]}*mx(m.emit),ta);}}
  bool back=dot(ng,vw)<0;
  if(m.trans>0){ // smooth coloured glass
   V nn=back?n*-1:n;if(dot(nn,vw)<0)nn=back?ng*-1:ng;float eta=back?m.ior:1/m.ior;float c=std::min(1.f,dot(nn,vw));float k=1-eta*eta*(1-c*c);
   if(back){float t=r.ray.tfar;T=T*V{expf(-m.absorb.x*t),expf(-m.absorb.y*t),expf(-m.absorb.z*t)};}
   float F=1;if(k>0){float ct=sqrtf(k);float rs=(eta*c-ct)/(eta*c+ct),rp=(c*eta-0)/(1);(void)rp;float r1=(c-ct/eta*1.f)/(c+ct/eta);(void)r1;float n1=back?m.ior:1,n2=back?1:m.ior;float a1=(n1*c-n2*ct)/(n1*c+n2*ct),a2=(n1*ct-n2*c)/(n1*ct+n2*c);(void)rs;F=.5f*(a1*a1+a2*a2);}
   if(!got){alb={1,1,1};nrm=nn;got=true;}
   float a1,a2;s.two(a1,a2);if(a1<F){d=norm(d+nn*(2*c));}else{d=norm(d*eta+nn*(eta*c-sqrtf(k)));if(!back)T=T*m.col;}
   o=p;tn=2e-4f;delta=true;ppdf=1;if(dep>=maxd-1&&maxd<14&&mx(T)>.05f&&dep<12)maxd++;continue;}
  tn=1e-3f;
  if(back){n=n*-1;ng=ng*-1;}
  if(dot(n,vw)<.02f)n=norm(n+vw*(.02f-dot(n,vw)));
  if(mx(em)>0&&!back){V c=T*em;if(dep>0){float q=mx(c);if(q>clampv)c=c*(clampv/q);}L=L+c;}
  V F0=lerp(V{m.f0,m.f0,m.f0},col,m.metal);V dc=col*(1-m.metal);float al=std::max(.0015f,m.rough*m.rough);if(dep>0)al=std::max(al,.02f);
  if(!got){alb=dc+F0*.5f;if(mx(em)>0)alb=V{std::min(1.f,em.x),std::min(1.f,em.y),std::min(1.f,em.z)};nrm=n;got=true;}
  float nv=std::max(1e-3f,dot(n,vw));float fc=powf(1-nv,5);V Fv=F0+(V{1,1,1}-F0)*fc*(1-m.rough*.7f);
  float ps;{float a=mx(Fv),b=mx(dc)*(1-mx(Fv));ps=a/(a+b+1e-6f);if(b>0)ps=std::clamp(ps,.12f,.9f);else ps=1;}
  V off=p+ng*1e-3f;
  auto bsdf=[&](V l,float&pdf){float nl=dot(n,l);pdf=0;if(nl<=0||dot(ng,l)<=0)return V{0,0,0};V h=norm(l+vw);float nh=std::max(0.f,dot(n,h)),vh=std::max(1e-4f,dot(vw,h));float D=Dg(nh,al),g1=G1(nv,al),g=g1*G1(nl,al);float f5=powf(1-vh,5);V F=F0+(V{1,1,1}-F0)*f5*(1-m.rough*.7f);V sp=F*(D*g/(4*nl*nv+1e-7f));V df=dc*(V{1,1,1}-Fv)*(1/PI);pdf=ps*(D*g1/(4*nv))+(1-ps)*nl/PI;return (sp+df)*nl;};
  if(dep==maxd)return L;
  // direct light
  if(!lights.empty()){int nL=lights.size();int from=0,to=nL;float mul=1;if(dep>0&&nL>1){float a1,a2;s.two(a1,a2);from=std::min(nL-1,(int)(a1*nL));to=from+1;mul=nL;}
   for(int i=from;i<to;i++){const Light&l=lights[i];float a1,a2;s.two(a1,a2);V q=l.c+l.u*(2*a1-1)+l.v*(2*a2-1);V ld=q-off;float dist=len(ld);ld=ld*(1/dist);float cl=-dot(l.n,ld);if(cl<=0)continue;float pb;V f=bsdf(ld,pb);if(mx(f)<=0)continue;float pl=dist*dist/(l.area*cl);V vs=vis(off,ld,dist*.999f,time);if(mx(vs)<=0)continue;float wt=pl*pl/(pl*pl+pb*pb);V c=T*f*vs*l.e*(wt*mul/pl);if(dep>0){float q2=mx(c);if(q2>clampv)c=c*(clampv/q2);}L=L+c;}}
  // bounce
  float a1,a2,b1,b2;s.two(a1,a2);s.two(b1,b2);V l;V tx,ty;basis(n,tx,ty);
  if(b1<ps){V ve{dot(vw,tx),dot(vw,ty),dot(vw,n)};V vh=norm(V{al*ve.x,al*ve.y,ve.z});float ls=vh.x*vh.x+vh.y*vh.y;V t1=ls>1e-12f?V{-vh.y,vh.x,0}*(1/sqrtf(ls)):V{1,0,0};V t2=cross(vh,t1);float rr=sqrtf(a1),ph=2*PI*a2;float q1=rr*cosf(ph),q2=rr*sinf(ph);float S=.5f*(1+vh.z);q2=(1-S)*sqrtf(std::max(0.f,1-q1*q1))+S*q2;V nh=t1*q1+t2*q2+vh*sqrtf(std::max(0.f,1-q1*q1-q2*q2));V h=norm(V{al*nh.x,al*nh.y,std::max(1e-6f,nh.z)});V hw=tx*h.x+ty*h.y+n*h.z;l=d+hw*(2*dot(vw,hw));}
  else{float rr=sqrtf(a1),ph=2*PI*a2;l=tx*(rr*cosf(ph))+ty*(rr*sinf(ph))+n*sqrtf(std::max(0.f,1-a1));}
  l=norm(l);float pdf;V f=bsdf(l,pdf);if(pdf<=1e-9f||mx(f)<=0)return L;
  T=T*f*(1/pdf);delta=false;ppdf=pdf;
  if(dep>=1){float q=std::min(.95f,mx(T));if(b2>=q)return L;T=T*(1/q);}
  o=off;d=l;}
 return L;}
extern "C" void r_render(int W,int H,int X0,int Y0,int X1,int Y1,int spp,int maxd,float*rgb,float*alb,float*nrm){
 haveglass=false;for(auto&i:inst)if(mats[i.mat].trans>0)haveglass=true;
 std::atomic<int>row(Y0);
 auto work=[&](){_MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON);_MM_SET_DENORMALS_ZERO_MODE(_MM_DENORMALS_ZERO_ON);
  for(;;){int y=row++;if(y>=Y1)break;for(int x=X0;x<X1;x++){V c{0,0,0},A{0,0,0},N{0,0,0};unsigned sd=hc(x*1973u+9277u,y*26699u+13u);
   for(int i=0;i<spp;i++){Smp s{sd,(unsigned)i,0};float a,b,l1,l2,t,t2;s.two(a,b);s.two(l1,l2);s.two(t,t2);
    float px=((x+a)/W*2-1)*W/H*tanfov+shx*tanfov,py=(1-(y+b)/H*2)*tanfov+shy*tanfov;V d=camf+camr*px+camu*py;V o=camp;
    if(aper>0){V f=camp+d*focusd;float rr=sqrtf(l1)*aper,ph=2*PI*l2;o=camp+camr*(rr*cosf(ph))+camu*(rr*sinf(ph));d=f-o;}
    d=norm(d);V al{0,0,0},no{0,0,0};V L=trace(o,d,s,t,maxd,al,no);if(!(L.x==L.x&&L.y==L.y&&L.z==L.z))L={0,0,0};float m=mx(L);if(m>24)L=L*(24/m);c=c+L;A=A+al;N=N+no;}
   float k=1.f/spp;int j=3*(y*W+x);c=c*k;A=A*k;N=N*k;rgb[j]=c.x;rgb[j+1]=c.y;rgb[j+2]=c.z;alb[j]=A.x;alb[j+1]=A.y;alb[j+2]=A.z;nrm[j]=N.x;nrm[j+1]=N.y;nrm[j+2]=N.z;}}};
 std::thread th(work);work();th.join();}
extern "C" int r_denoise(int W,int H,float*rgb,float*alb,float*nrm,float*out,int hq){
 static int cw=0,ch=0,cq=-1;static oidn::FilterRef f;
 static oidn::BufferRef b[4];
 if(W!=cw||H!=ch||hq!=cq){cw=W;ch=H;cq=hq;for(int i=0;i<4;i++)b[i]=od.newBuffer(size_t(W)*H*12);f=od.newFilter("RT");f.setImage("color",b[0],oidn::Format::Float3,W,H);f.setImage("albedo",b[1],oidn::Format::Float3,W,H);f.setImage("normal",b[2],oidn::Format::Float3,W,H);f.setImage("output",b[3],oidn::Format::Float3,W,H);f.set("hdr",true);f.set("quality",hq?oidn::Quality::High:oidn::Quality::Balanced);f.commit();}
 size_t n=size_t(W)*H*12;memcpy(b[0].getData(),rgb,n);memcpy(b[1].getData(),alb,n);memcpy(b[2].getData(),nrm,n);f.execute();const char*e;if(od.getError(e)!=oidn::Error::None){fprintf(stderr,"oidn %s\n",e);return 1;}memcpy(out,b[3].getData(),n);return 0;}
