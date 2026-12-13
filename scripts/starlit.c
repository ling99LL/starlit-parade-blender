/* Starlit Parade • deterministic headless CPU rasterizer for the supplied
   scene. C11 + Clang vector extensions. No graphics device, window or GPU API.
   Inputs: evaluated world transforms, triangles, lamps, UVs & material data.
   This is a compact approximation of the scene's shader, not an EEVEE plug-in. */
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
typedef float V __attribute__((ext_vector_type(3)));
typedef float F4 __attribute__((ext_vector_type(4)));
#define vec(x,y,z) ((V){(x),(y),(z)})
static inline float dot(V a,V b){ V c=a*b; return c.x+c.y+c.z; }
static inline float sq(float x){return x*x;}
static inline float sat(float x){return fminf(1,fmaxf(0,x));}
static inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
static inline V norm(V a){return a*(1.f/sqrtf(fmaxf(dot(a,a),1.e-20f)));}
static inline V cross(V a,V b){return a.yzx*b.zxy-a.zxy*b.yzx;}
static inline V mix(V a,V b,float x){return a+(b-a)*x;}
static inline V read3(const float *p){return vec(p[0],p[1],p[2]);}
static inline float peak(V a){return fmaxf(a.x,fmaxf(a.y,a.z));}
static inline float low(V a){return fminf(a.x,fminf(a.y,a.z));}
typedef struct {int w,h; F4 *texels;} Texture;
typedef struct {V p,c,x,y,z; float d,sp,r2,spot,blend; } Light;
typedef struct { float type,r,g,b,inten,metal,rough,ior; } Mat;
typedef struct {float x,y,z,iw; V p; F4 uv; } Vert;
typedef struct {int a,b,c,mat;} Tri;
typedef struct {V color; float z;} Pix;
static Texture tex[8];
static Light lamps[16];
static V eye,eyeZ;
static int perspective,nlights,W,H;
static float kLight,kNormal,kClay,kRough,exposure;
static float roughness[4097],srgb[32769];
static int *start,*list;
static Vert *points;
static Tri *faces;
static Mat *mats;
static F4 *frame;
enum {ART=1,BIRD=2,CARD=3,EMIT=4,SKY=5,BURST=6,TRIM=7};
API void texture(int id,int w,int h,F4 *p){tex[id]=(Texture){w,h,p};}
static inline V sample(int id,float u,float v){
    Texture t=tex[id];
    float x=fminf(t.w-1.001f,fmaxf(0,t.w*u-.5f)),y=fminf(t.h-1.001f,fmaxf(0,t.h*v-.5f));
    int i=(int)x,j=(int)y;
    F4 *a=t.texels+i+j*t.w,*b=a+t.w;
    return mix(mix(a[0].xyz,a[1].xyz,x-i),mix(b[0].xyz,b[1].xyz,x-i),y-j);
}
static inline V print(float u,float v,float dx,float dy){
    if(dx<.29f/2268 && dy<.29f/4032)return sample(1,u,v);
    if(dx>.62f/2268 || dy>.62f/4032){
        dx*=1.31f;dy*=1.31f;
        V sum=(V)0;
        for(int j=-1;j<=1;j++)
            for(int i=-1;i<=1;i++)sum+=sample(1,u+i*dx,v+j*dy);
        return sum*(1.f/9);
    }
    return (sample(1,u-dx,v-dy)+sample(1,u-dx,v+dy)+sample(1,u+dx,v-dy)+sample(1,u+dx,v+dy))*.25f;
}
static inline V illum(V p,V n,V base,float rough,float metal,float ior,V glow){
    V view=perspective?norm(eye-p):eyeZ;
    float nv=fmaxf(.075f,dot(view,n));
    float aa=sq(sq(rough)), horizon=sq(sq(1.f-nv));
    V f0=mix((V)(.071f*ior),base,metal);
    V diffuse=vec(.008,.01,.021),spec=(V)0;
    for(int i=0;i<nlights;i++){
        Light a=lamps[i];V dl=a.p-p;
        float d2=dot(dl,dl);
        V l=dl*(1.f/sqrtf(d2));
        float nl=dot(l,n);
        if(nl<=0)continue;
        float fall=dot(a.z,l);
        if(fall<=0)continue;
        if(a.spot>0){
            float ang=fall/sqrtf(sq(dot(a.x,l))+sq(dot(a.y,l))+sq(fall));
            fall=smooth((ang-a.spot)*a.blend)*.25f;
            if(fall<=0)continue;
        }
        float energy=fall*.10132118f/(d2+a.r2*.43f);
        V irrad=a.c*energy;
        diffuse+=irrad*(nl*a.d);
        V halfv=norm(view+l);
        float nh=sat(dot(n,halfv)),vh=sat(dot(view,halfv));
        float a2=fminf(1,aa+.22f*a.r2/d2);
        float dist=a2/sq(nh*nh*(a2-1)+1);
        float fres=sq(sq(1-vh))*(1-vh);
        float vis=.5f/(nl*sqrtf(sq(nv)*(1-a2)+a2)+nv*sqrtf(sq(nl)*(1-a2)+a2));
        spec+=irrad*((1-fres)*f0+fres)*(a.sp*dist*vis*nl);
    }
    return base*(glow+diffuse*(1-metal)*(.828f+.36f*metal))+spec*(.78f+.37f*metal)+f0*(.011f+.03f*horizon);
}
static inline V surface(int kind,V p,F4 t,V n,float dx,float dy){
    float u=t.x,v=t.y;
    V base=print(u,v,dx,dy);
    if(kind==CARD)return illum(p,n,base,.33f,0,.27f,vec(.56,.52,.59));
    V bump=sample(3,u,v)*2.f-1.f;
    if(kind==BIRD)return illum(p,norm(mix(vec(0,0,1),bump,.57f)),base,.49f,0,.27f,vec(.60,.53,.47));
    if(t.z>.0001f)base=mix(base,sample(5,u,v),sat(t.z));
    V pigment=mix(base,vec(.57,.61,.69),kClay);
    V normal=norm(mix(vec(0,0,1),bump,kNormal*t.w));
    float r=dot(sample(4,u,v),vec(.2126,.7152,.0722));
    float rough=.51f+kRough*(roughness[(int)(sat(r)*4096+.5f)]-.51f);
    float ior=.018f+.387f*smooth((dot(pigment,vec(.2126,.7152,.0722))-.012f)/.348f);
    V mat=illum(p,normal,pigment,rough,0,ior,vec(.33,.322,.403));
    return mix(base,mat,kLight);
}
#define ROWS 16
#define AA 4
#define SAMPLES (AA*AA)
API void init(int w,int h,int verts,Tri *tri,Mat *mat,int *offsets,int *indices,F4 *rgb){
    W=w;H=h;
    if(points)free(points);
    points=calloc(verts,sizeof(Vert)); faces=tri; mats=mat; start=offsets; list=indices;frame=rgb;
    for(int i=0;i<=4096;i++)roughness[i]=.18f+.70f*powf(i/4096.f,1.31f);
    for(int i=0;i<=32768;i++){
        float c=i/32768.f;
        srgb[i]=255*(c<.0031308f?12.92f*c:1.055f*powf(c,1.f/2.4f)-.055f);
    }
}
API void setup(float *cam,int count,float *data){
    eye=read3(cam);eyeZ=read3(cam+3);perspective=(int)cam[6];
    kLight=cam[7];kNormal=cam[8];kClay=cam[9];kRough=cam[10];exposure=cam[11];
    nlights=count;
    for(int i=0;i<count;i++,data+=20)
        lamps[i]=(Light){read3(data),read3(data+3),read3(data+6),read3(data+9),read3(data+12),
            data[15],data[16],data[17],data[18],data[19]};
}
static inline float transform(float *m,V p){return dot(read3(m),p)+m[3];}
API void project(int offset,int count,float *v,float *m,float *proj){
    Vert *out=points+offset;
    for(int i=0;i<count;i++,v+=8,out++){
        V a=read3(v);
        V p=vec(transform(m,a),transform(m+4,a),transform(m+8,a));
        float iw=1.f/transform(proj+12,p);
        out->p=p;out->iw=iw;
        out->x=(transform(proj,p)*iw+1)*(.5f*W);
        out->y=(1-transform(proj+4,p)*iw)*(.5f*H);
        out->z=dot(eyeZ,eye-p);
        out->uv=(F4){v[3],v[4],v[5],v[6]};
    }
}
/* Grid positions are in full pixel units.  Each band is rasterized independently. */
API int bins(int facecount,int capacity){
    int nb=(H+ROWS-1)/ROWS,offset[1024]={0};
    for(int pass=0;pass<2;pass++){
        for(int i=0;i<facecount;i++){
            Tri t=faces[i]; Vert *a=points+t.a,*b=points+t.b,*c=points+t.c;
            int y0=(int)fmaxf(0,fminf(a->y,fminf(b->y,c->y)))/ROWS;
            int y1=(int)fminf(H-1,fmaxf(a->y,fmaxf(b->y,c->y)))/ROWS;
            for(int j=y0;j<=y1;j++){
                if(pass==0)offset[j]++;
                else list[offset[j]++]=i;
            }
        }
        if(!pass){
            start[0]=0;
            for(int j=0;j<nb;j++){start[j+1]=start[j]+offset[j];offset[j]=start[j];}
            if(start[nb]>capacity)return -start[nb];
        }
    }
    return start[nb];
}

static inline void raster(int band,Pix *pix,int fi){
    Tri tri=faces[fi];Mat mat=mats[tri.mat]; int kind=(int)mat.type;
    if(kind==BURST && mat.inten<.0001f)return;
    Vert a=points[tri.a],b=points[tri.b],c=points[tri.c];
    float x1=b.x-a.x,y1=b.y-a.y,x2=c.x-a.x,y2=c.y-a.y;
    float det=x1*y2-x2*y1;
    if(fabsf(det)<.000001f)return;
    int simple=(kind==ART || kind==SKY);
    float rate=simple?1:AA;
    int ymin=band*ROWS;
    int x0=(int)fmaxf(0,fminf(a.x,fminf(b.x,c.x))*rate);
    int xe=(int)fminf(W*rate-1,fmaxf(a.x,fmaxf(b.x,c.x))*rate);
    int y0=(int)fmaxf(ymin*rate,fminf(a.y,fminf(b.y,c.y))*rate);
    int ye=(int)fminf(fminf(H,ymin+ROWS)*rate-1,fmaxf(a.y,fmaxf(b.y,c.y))*rate);
    if(xe<x0 || ye<y0)return;
    float inv=1.f/det;
    V n=vec(0,0,1),flat=vec(mat.r,mat.g,mat.b)*mat.inten;
    if(kind==CARD || kind==TRIM){
        n=norm(cross(b.p-a.p,c.p-a.p));
        V centre=(a.p+b.p+c.p)*(1.f/3);
        if(dot(n,eye-centre)<0)n=-n;
    }
    float dx=0,dy=0;
    if(kind<=CARD){
        F4 dt=b.uv-a.uv,ds=c.uv-a.uv;
        F4 du=(dt*y2-ds*y1)*inv;
        F4 dv=(ds*x1-dt*x2)*inv;
        dx=.245f*sqrtf(sq(du.x)+sq(dv.x))/rate;
        dy=.245f*sqrtf(sq(du.y)+sq(dv.y))/rate;
        dx=fminf(dx,1.4f/2268);dy=fminf(dy,1.4f/4032);
    }
    float step=1/rate;
    for(int j=y0;j<=ye;j++){
        float ry=(j+.5f)*step-a.y;
        for(int i=x0;i<=xe;i++){
            float rx=(i+.5f)*step-a.x;
            float w1=(rx*y2-ry*x2)*inv, w2=(ry*x1-rx*y1)*inv;
            float w0=1-w1-w2;
            if(w0<-.000035f || w1<-.000035f || w2<-.000035f)continue;
            int x=simple?i:i/AA,y=simple?j:j/AA;
            Pix *px=pix+SAMPLES*((y-ymin)*W+x)+(simple?0:AA*(j%AA)+i%AA);
            w0*=a.iw;w1*=b.iw;w2*=c.iw;
            float q=1.f/(w0+w1+w2);w0*=q;w1*=q;w2*=q;
            float z=a.z*w0+b.z*w1+c.z*w2;
            if(px->z<=z)continue;
            V col=flat;
            if(kind==SKY || kind==BURST){
                col=(a.uv.xyz*w0+b.uv.xyz*w1+c.uv.xyz*w2)*mat.inten;
                if(kind==BURST){px->color+=col;continue;}
            }else if(kind==TRIM){
                V p=a.p*w0+b.p*w1+c.p*w2;
                V nn=n;
                if(a.uv.w>.9f){
                    nn=norm(a.uv.xyz*w0+b.uv.xyz*w1+c.uv.xyz*w2);
                    if(dot(nn,eye-p)<0)nn=-nn;
                }
                col=illum(p,nn,vec(mat.r,mat.g,mat.b),mat.rough,mat.metal,mat.ior,(V)mat.inten);
                col*=fminf(1.f,3.25f/fmaxf(.0001f,peak(col)));
            }else if(kind<=CARD){
                F4 st=a.uv*w0+b.uv*w1+c.uv*w2;
                V p=a.p*w0+b.p*w1+c.p*w2;
                col=surface(kind,p,st,n,dx,dy);
                if(kind==BIRD)col=mix(px->color,col,sat(st.z));
            }
            px->color=col;px->z=z;
            if(simple)for(int k=1;k<SAMPLES;k++)px[k]=px[0];
        }
    }
}
API void draw(int band){
    Pix *p=malloc(sizeof(Pix)*SAMPLES*W*ROWS);
    int amount=W*(int)fminf(H-ROWS*band,ROWS);
    for(int j=0;j<SAMPLES*amount;j++)p[j]=(Pix){vec(.008,.010,.021),9999};
    for(int k=start[band];k<start[band+1];k++)raster(band,p,list[k]);
    F4 *dest=frame+ROWS*band*W;
    for(int i=0;i<amount;i++){
        Pix *r=p+SAMPLES*i;
        V c=(V)0;
        for(int k=0;k<SAMPLES;k++)c+=r[k].color;
        c*=1.f/SAMPLES;
        dest[i]=(F4){c.x,c.y,c.z,1};
    }
    free(p);
}
/* Low frequency bloom is filtered in linear light on two scales. */
API void bloom(F4 *coarse,int w,int h){
    F4 *a=calloc(w*h,sizeof(F4));
    F4 *b=calloc(w*h,sizeof(F4));
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        V c=frame[j*W+i].xyz;
        float k=peak(c);
        if(k>1.00f){
            V e=c*(fminf(1.f,2.3f/k)*smooth((k-1.f)*4.35f)/64.f);
            a[(j/8)*w+i/8]+=(F4){e.x,e.y,e.z,0};
        }
    }
    for(int iter=0;iter<8;iter++){
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            int p=j*w+i;
            b[p]=a[p]*.5f+(a[i>0?p-1:p]+a[i<w-1?p+1:p])*.25f;
        }
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            int p=j*w+i;
            a[p]=b[p]*.5f+(b[j>0?p-w:p]+b[j<h-1?p+w:p])*.25f;
            if(iter==1)coarse[p]=.07f*a[p];
            if(iter==7)coarse[p]+=.085f*a[p];
        }
    }
    free(a);free(b);texture(7,w,h,coarse);
}
static inline float random01(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;return (x&65535)/65536.f;}
static inline uint8_t encode(float c,float noise){return (uint8_t)fminf(255,srgb[(int)(sat(c)*32768+.5f)]+noise);}
API void finish(int band,unsigned char *out){
    int y0=band*ROWS,y1=(int)fminf(y0+ROWS,H);
    for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){
        int i=y*W+x;
        V c=(frame[i].xyz+sample(7,(x+.5f)/(tex[7].w*8),(y+.5f)/(tex[7].h*8)))*exposure;
        float floor=low(c);c-=floor<.08f?floor-6.25f*floor*floor:.04f;
        float mx=peak(c);
        if(mx>.76f){
            float top=1.f-.0576f/(mx-.52f);
            c=mix(c*(top/mx),(V)top,1-1.f/(.15f*(mx-top)+1));
        }
        float noise=random01(i);
        out[3*i]=encode(c.x,noise);out[3*i+1]=encode(c.y,noise);out[3*i+2]=encode(c.z,noise);
    }
}
