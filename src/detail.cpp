// Foamfish-sky-Realms. Offline block-state path preview. All materials are procedural.
#include <array>
#include <cstdint>
#include <sstream>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>
#include <cstdlib>
using namespace std;
struct v{
 double x,y,z;
 v operator+(v a)const{return {x+a.x,y+a.y,z+a.z};}
 v operator-(v a)const{return {x-a.x,y-a.y,z-a.z};}
 v operator*(double k)const{return {x*k,y*k,z*k};}
 v operator*(v a)const{return {x*a.x,y*a.y,z*a.z};}
 double dot(v a)const{return x*a.x+y*a.y+z*a.z;}
 v cross(v a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 v unit()const{return (*this)*(1/sqrt(dot(*this)));}
};
v mix(v a,v b,double t){return a+(b-a)*clamp(t,0.,1.);}
thread_local unsigned state=23;
double randf(){state=state*1664525+1013904223;return double(state>>8)/16777216;}
double noise(int x,int y,int z){
 unsigned a=unsigned(x)*21347923u+unsigned(y)*56874617u+unsigned(z)*132397u;
 a^=a>>16;a*=0x7feb384d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return double(a)/4294967295.;
}
double clouds(double x,double z){
 int a=floor(x),b=floor(z);double u=x-a,t=z-b;u=u*u*(3-2*u);t=t*t*(3-2*t);
 return (noise(a,8,b)*(1-u)+noise(a+1,8,b)*u)*(1-t)+(noise(a,8,b+1)*(1-u)+noise(a+1,8,b+1)*u)*t;
}

// DDA first visits 8^3 macrocells, then exact boxes in nonempty blocks.
using byte_t=unsigned char;
static byte_t grid[1152][1152][1152],busy[144][144][144];
static byte_t glow[576][576][576];
struct Box {v lo,hi;};
struct Model {
 string name;v color;bool glass=false,rod=false,lamp=false,liquid=false;
 Box parts[2];int count=0;
 void add(v a,v b){parts[count++]={a,b};}
};
Model models[256];
double fract(double a){return a-floor(a);}
double sq(double v){return v*v;}
double sat(double a){return clamp(a,0.,1.);}
v unitAxis(int axis,double s){return axis==0?v{s,0,0}:axis==1?v{0,s,0}:v{0,0,s};}
void palette(ifstream &in){
 string name,hex;int i=0;
 while(in>>name>>hex){
    Model &m=models[i++];
    auto has=[&](const string &s){return name.find(s)!=string::npos;};
    auto stop=name.find('[');m.name=name.substr(0,stop);
    int rgb=stoi(hex,0,16);
    m.color={double(rgb>>16),double((rgb>>8)&255),double(rgb&255)};
    m.glass=has("glass");m.rod=has("end_rod");
    m.lamp=has("lantern")||has("froglight")||m.rod||has("shroomlight")||has("magma_block");m.liquid=has("water");
    if(has("_slab")){
       double a=has("type=top")?.5:0.;m.add({0,a,0},{1,a+.5,1});
    }else if(has("_stairs")){
       m.add({0,0,0},{1,.5,1});
       m.add({has("east")?.5:0,.5,has("south")?.5:0},
             {has("west")?.5:1,1,has("north")?.5:1});
    }else if(m.rod){
       int ax=(has("west")||has("east"))?0:(has("north")||has("south"))?2:1;
       bool neg=has("down")||has("west")||has("north");
       auto segment=[&](double w,double h0,double h1){
          if(neg){double t=h0;h0=1-h1;h1=1-t;}
          m.add(v{.5-w,.5-w,.5-w}+unitAxis(ax,h0-.5+w),
                v{.5+w,.5+w,.5+w}+unitAxis(ax,h1-.5-w));
       };
       segment(2./16,0,1./16);segment(1./16,1./16,1);
    }else if(m.liquid)m.add({0,0,0},{1,.89,1});
 }
}
void prepare(){
 #pragma omp parallel for schedule(static) num_threads(10)
 for(int Y=0;Y<144;Y++){
   for(int y=Y*8;y<Y*8+8;y++)for(int z=0;z<1152;z++)for(int x=0;x<1152;x++){
      int id=grid[y][z][x];if(!id)continue;busy[Y][z>>3][x>>3]=1;
      if(models[id].lamp)glow[y>>1][z>>1][x>>1]=255;
   }
 }
 // Separable max falloff on a half-resolution light volume.
 for(int pass=0;pass<3;pass++){
   int stride=pass==0?1:pass==1?576:331776;
   int count=pass==2?576:576;
   auto g=reinterpret_cast<byte_t*>(glow);
   #pragma omp parallel for schedule(static) num_threads(10)
   for(int i=0;i<576*576*576/count;i++){
      int base=(i/stride)*(stride*count)+i%stride;
      for(int j=1;j<count;j++){
         int k=base+j*stride;g[k]=max(int(g[k]),g[k-stride]-39);
      }
      for(int j=count-2;j>=0;j--){
         int k=base+j*stride;g[k]=max(int(g[k]),g[k+stride]-39);
      }
   }
 }
}
double illuminance(v cell){
 double x=clamp((cell.x+575)*.5,0.,574.999),y=clamp((cell.y+63)*.5,0.,574.999),z=clamp((cell.z+575)*.5,0.,574.999);
 double sum=0;
 for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)
   sum+=glow[int(y)+a][int(z)+b][int(x)+c]*(a?fract(y):1-fract(y))*(b?fract(z):1-fract(z))*(c?fract(x):1-fract(x));
 return sum/255.;
}
struct Hit{double t;int id;v n;int part;};
bool intersect(v o,v inv,Box b,double &t,v &n){
 v a=(b.lo-o)*inv,c=(b.hi-o)*inv;
 double tx=min(a.x,c.x),ty=min(a.y,c.y),tz=min(a.z,c.z);
 double start=max({tx,ty,tz}),end=min({max(a.x,c.x),max(a.y,c.y),max(a.z,c.z)});
 if(start<0||start>=t||start>end)return false;
 n=start==tx?unitAxis(0,inv.x<0?1:-1):start==ty?unitAxis(1,inv.y<0?1:-1):unitAxis(2,inv.z<0?1:-1);
 t=start;return true;
}
Hit ray(v o,v d,double limit=4000,bool ignoreGlass=false){
 o=o+v{576,64,576};
 v inv={1/(d.x+1e-14),1/(d.y+1e-14),1/(d.z+1e-14)};
 double t=max({0.,((inv.x<0?1152:0)-o.x)*inv.x,((inv.y<0?1152:0)-o.y)*inv.y,((inv.z<0?1152:0)-o.z)*inv.z});
 int sx=inv.x>0?1:-1,sy=inv.y>0?1:-1,sz=inv.z>0?1:-1;
 double ax=abs(inv.x),ay=abs(inv.y),az=abs(inv.z);
 v n={0,1,0};
 while(t<limit){
    v a=o+d*(t+1e-6);
    int x=floor(a.x),y=floor(a.y),z=floor(a.z);
    if((unsigned)x>=1152||(unsigned)y>=1152||(unsigned)z>=1152)break;
    int X=x>>3,Y=y>>3,Z=z>>3;
    if(!busy[Y][Z][X]){
       double tx=(8*(X+(sx>0))-o.x)*inv.x,ty=(8*(Y+(sy>0))-o.y)*inv.y,tz=(8*(Z+(sz>0))-o.z)*inv.z;
       t=min({tx,ty,tz});
       n=t==tx?unitAxis(0,-sx):t==ty?unitAxis(1,-sy):unitAxis(2,-sz);
       continue;
    }
    double tx=(x+(sx>0)-o.x)*inv.x,ty=(y+(sy>0)-o.y)*inv.y,tz=(z+(sz>0)-o.z)*inv.z;
    do{
       int id=grid[y][z][x];
       if(id && !(ignoreGlass&&models[id].glass)){
          auto &m=models[id];
          if(!m.count)return {t,id,n,0};
          double best=limit;v N={};int part=-1;
          auto local=o-v{double(x),double(y),double(z)};
          for(int k=0;k<m.count;k++)if(intersect(local,inv,m.parts[k],best,N))part=k;
          if(part>=0)return {best,id,N,part};
       }
       if(tx<ty&&tx<tz){x+=sx;t=tx;tx+=ax;n={-double(sx),0,0};}
       else if(ty<tz){y+=sy;t=ty;ty+=ay;n={0,-double(sy),0};}
       else{z+=sz;t=tz;tz+=az;n={0,0,-double(sz)};}
    }while((x>>3)==X&&(y>>3)==Y&&(z>>3)==Z&&t<limit);
 }
 return {limit,0,{},0};
}
// Original procedural surface patterns. Reduce fine textures below their projected pixel size.
struct Paint{v base;double edge;};
Paint sampleFace(Hit h,v p,double footprint){
 auto &m=models[h.id];v color=m.color,n=h.n;
 v c=p-n*.0001;
 int X=floor(c.x),Y=floor(c.y),Z=floor(c.z);
 double u=fract(n.x?p.z:p.x),w=fract(n.y?p.z:p.y);
 double seed=noise(X,Y,Z),grain=noise(int(16*u)+X*32,int(16*w)+Y*32,Z)-.5;
 double side=min({u,w,1-u,1-w}),lod=sat((.6-footprint)*2.0);
 double seam=1.-sat(side/(.023+min(.012,footprint*.16)));
 double detail=1,join=.12,shade=1+(seed-.5)*.065;
 int id=h.id;
 if(id==9||id==77){
    double v1=clouds(floor(u*16)*.24+seed*7,floor(w*16)*.25+seed*4);
    detail+=(v1-.5)*(id==9?.155:.24)+grain*(id==9?.047:.145);
    if(id==9){color={229,226,220};detail-=.056*sat(1-abs(v1-.43)*12);}
 }else if(id==11||id==13){
    if(!n.y){
        double groove=fract(u*(id==11?4:8));
        detail+=(groove<.20?-.143:groove<.45?.047:0)+grain*.027;
        if(id==11&&w<.06)detail-=.06;
    }else detail-=.10*(fract(side*8)<.25);
 }else if(id==5){
    double brick=min(abs(w-.5),abs(fract(u+(w>.5?.5:0.))-.5));
    if(brick<.034)detail*=.66;
    detail+=grain*.13;
 }else if(id==78){
    color={196,206,218};detail+=.07*w;
    if(side<.061)detail*=side<.022?.73:1.09;
    join=.22;
 }else if(id==48&&!n.y){
    int j=int(u*9),row=w>=.5;
    double y=fract(w*2),book=noise(j+X,row+Y,Z);
    static v colors[]={{48,98,112},{144,61,50},{50,65,102},{170,112,47},{97,55,66},{84,112,95}};
    if(y<.095||y>.91)color={152,95,49};
    else if(y>.62+book*.29)color={54,31,20};
    else if(fract(u*9)<.10)color={47,26,23};
    else color=(abs(y-.23)<.047||abs(y-.54)<.035)?v{226,179,98}:colors[int(book*6)];
    join=.23;
 }else if(id==29||id==47||id==49||id==50||id==51||id==66||(id>=61&&id<=64)){
    double a=id==29?u:w,b=id==29?w:u;
    detail+=.26*(clouds(floor(a*24),floor(b*16)/9+seed)-.5);
    if(fract(a*4)<.075)detail*=.74;
 }else if(m.glass){
    if(id<=70)color=id==69?v{100,203,234}:v{204,231,241};
    if(fract(u+w*.8)<.085)detail+=.15;
    join=.30;
 }else if(id==16||id==44){
    detail=side<.092?.76:1;
 }else if(m.rod){
    join=0;color=h.part==0?v{104,95,122}:v{254,250,230};
 }else if(id==81)detail+=grain*.17;
 else detail+=grain*.034;
 return {color*(shade*(1+(detail-1)*lod)*(1-seam*join*(.4+.6*lod))),seam};
}

bool night=false;int theme=0;
double pixel;
v sun=v{-.92,.66,.355}.unit();
v sky(v d){
 double h=sat(d.y),g=pow(sat(d.dot(sun)),9);
 if(theme==0){double a=clouds(d.x*5,d.y*12)*.55+clouds(d.x*15,d.y*32)*.35+clouds(d.x*32,d.y*65)*.10;return mix({253,118,52},{33,10,28},sat(h*1.82+.05+(a-.49)*.64))+v{80,39,10}*(sat(a-.48));}
 if(night){
    double star=noise(floor(d.x*930),floor(d.y*930),floor(d.z*930));
    return mix({50,69,119},{6,11,32},pow(h,.49)*1.3)+v{195,207,238}*(star>.998?.85:0.);
 }
 v c=mix({244,219,198},{61,136,205},pow(h,.54)*1.4);
 c=mix(c,{29,79,146},h*.9);
 double u=d.x/(h+.08)*3,w=d.z/(h+.08)*6.1;
 double a=clouds(u,w)*.55+clouds(u*3,w*3)*.27+clouds(u*9,w*9)*.13+clouds(u*24,w*24)*.05;
 return mix(c,{249,239,229},sat((a-.5)*3)*sat(h*9)*.86)+v{81,57,33}*g;
}
v seaOfClouds(v o,v d){
 double u=d.x*2.5/(-d.y+.046)+o.x*.002,w=d.z*2.5/(-d.y+.046)+o.z*.002;
 double f=sat(-d.y*6.5);
 double k=0,a=.52;
 for(int i=0;i<6;i++){k+=a*clouds(u,w);double s=u;u=1.86*u-w;w=1.86*w+s;a*=.49;}
 if(theme==0)return mix({245,110,52},mix({43,14,31},{158,48,26},sat((k-.25)*1.6)),f);
 if(night)return mix({50,69,119},{9,19,56},f)+v{26,34,45}*((k-.45)*f);
 v c=mix({79,131,184},{149,184,216},sat((k-.16)*2.2));
 c=mix(c,{244,230,216},sat((k-.49)*3.25));
 return mix({244,219,198},c,f);
}
v environment(v o,v d){return d.y>0?sky(d):seaOfClouds(o,d);}
v hemisphere(v n){
 double t=randf()*6.2831853,b=2*randf()-1,r=sqrt(1-b*b);
 return (n+v{r*cos(t),b,r*sin(t)}).unit();
}
v render(v o,v d,int q,int depth=0){
 Hit hit=ray(o,d,4000,depth==1);
 if(!hit.id||hit.t>2550||o.y+d.y*hit.t<-55)return environment(o,d);
 v p=o+d*hit.t,n=hit.n;auto &m=models[hit.id];
 auto paint=sampleFace(hit,p,pixel*hit.t);
 v outside=p+n*.0004;
 double L=illuminance(p),ao=0,vis=0,lambert=max(0.,n.dot(sun));
 int count=depth?2:q;
 double phase=randf(),offset=randf();
 for(int k=0;k<count;k++){
   double b=(k+offset)/count,t=6.283185307*(phase+.618033989*k);
   double sx=sqrt(b)*cos(t),sy=sqrt(b)*sin(t),sz=sqrt(1-b);
   v r=n.x?v{n.x*sz,sx,sy}:n.y?v{sy,n.y*sz,sx}:v{sx,sy,n.z*sz};
   auto occ=ray(outside,r,16,true);
   if(occ.id)ao+=(1-occ.t/16)*(.54+.46/(1+occ.t));
 }
 ao/=count;
 if(lambert>0){
   int taps=depth?1:(q>=6?2:1);
   for(int k=0;k<taps;k++){
     v jitter=v{randf()-.5,randf()-.5,randf()-.5}*.016;
     if(!ray(outside,sun+jitter,760,true).id)vis+=lambert/taps;
   }
 }
 double open=1-ao*.85,up=1+.23*n.y+.075*n.x-.035*n.z;
 v ambient=night?v{.108,.184,.346}:v{.495,.572,.684};
 v direct=night?v{.17,.23,.32}:v{.74,.605,.46};
 v lighting=ambient*(open*up)+direct*vis;
 lighting=lighting+v{.95,.93,.82}*((night?1.02:.52)*L*L*(.86+.14*open));
 v c=paint.base*lighting;
 if(theme==0)c=paint.base*(v{.84,.72,.91}*(open*up)+v{1.45,1.01,.77}*vis)+v{109,11,2}*(L*L);
 if(m.glass||m.liquid){
    double fresnel=.04+.96*pow(1-abs(d.dot(n)),5);
    v reflect=d-n*(2*d.dot(n));
    double frame=paint.edge;
    v tint=hit.id==69?v{.53,.85,.99}:hit.id==68?v{.85,.95,1}:v{.96,.99,1};
    if(theme==0){tint={1,.17,.08};c=hypot(d.x,d.z)>0?mix(c,paint.base,.4):c;}
    if(theme==2&&m.name=="pink_stained_glass")tint={1,.72,.85};
    if(m.liquid)tint={.22,.68,.85};
    v behind=c;
    if(!depth){
       if(m.liquid){
          reflect.x+=.035*(clouds(p.x*1.25,p.z*2.5)-.5);
          behind=render(outside,reflect,2,2);
       }else behind=render(p+d*.0004,d,2,1);
    }
    double weight=(m.liquid?.53:(hit.id==70?.88:.67))*(1-.79*frame);
    c=mix(c,behind*tint,weight);
    c=mix(c,environment(p,reflect),.075+.45*fresnel);
    c=c+(theme==0?v{255,36,4}:theme==2?v{255,146,160}:v{100,189,218})*(L*.38);
 }
 if(m.lamp){
    v hue=hit.id==16?v{181,255,255}:hit.id==44?v{255,228,239}:v{255,243,205};
    if(theme==0)hue=m.rod?v{255,222,155}:m.name=="magma_block"?v{218,42,7}:v{255,103,11};
    c=m.rod&&!hit.part?c:hue*((night?1.36:1.1)*(1-.12*paint.edge));
 }
 double fog=1-exp(-(night?.00039:.00036)*max(0.,hit.t-235.));
 if(theme==0)return mix(c,{102,33,40},1-exp(-.00024*max(0.,hit.t-280.)));
 return mix(c,night?v{50,67,117}:v{159,192,224},fog);
}
double film(double value){
 value=max(0.,value);
 if(value>202)value=202+53*(1-exp(-(value-202)/57));
 return clamp(value,0.,255.);
}
int main(int argc,char **argv){
 if(argc<12)return 1;
 ifstream input(getenv("DRAFT")?"model.bin":"verified.bin",ios::binary);input.read((char*)grid,sizeof(grid));if(!input)return 2;
 ifstream f("colors.txt");if(!f)return 3;palette(f);prepare();
 night=argc>=13;theme=atoi(getenv("THEME")?getenv("THEME"):"0");
 int w=atoi(argv[2]),h=atoi(argv[3]),q=atoi(argv[4]);
 v eye={atof(argv[5]),atof(argv[6]),atof(argv[7])},target={atof(argv[8]),atof(argv[9]),atof(argv[10])};
 v dir=(target-eye).unit(),right=dir.cross({0,1,0}).unit(),up=right.cross(dir);
 pixel=tan(atof(argv[11])*3.14159265/360)*2/w;
 vector<byte_t> buf(w*h*3);
 #pragma omp parallel for schedule(dynamic,2) num_threads(10)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    state=unsigned(1+x+y*w)*12123u;
    v c={};int side=q<3?1:q<10?2:3;
    for(int j=0;j<side*side;j++){
        double a=side==1?.5:randf()*.87+.065,b=side==1?.5:randf()*.87+.065;
        double u=(x+(j%side+a)/side-w*.5)*pixel,t=(h*.5-y-(j/side+b)/side)*pixel;
        c=c+render(eye,(dir+right*u+up*t).unit(),q)*(1./(side*side));
    }
    int idx=(y*w+x)*3;
    for(double k:{c.x,c.y,c.z})buf[idx++]=byte_t(film(k)+.5);
 }
 ofstream out(argv[1],ios::binary);out<<"P6\n"<<w<<" "<<h<<"\n255\n";out.write((char*)buf.data(),buf.size());
 return out?0:4;
}
