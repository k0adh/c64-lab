// A small CRT display for the IIe's non-square samples. Input is raw frame data.
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <array>
#include <algorithm>
using namespace std;
using u8=uint8_t;
const int P=1128,Q=192,W=1200,H=900,SZ=W*H*3;
struct rgb {
 float r=0,g=0,b=0;
 rgb operator+(rgb y)const{return{r+y.r,g+y.g,b+y.b};}
 rgb operator-(rgb y)const{return{r-y.r,g-y.g,b-y.b};}
 rgb operator*(float k)const{return{r*k,g*k,b*k};}
};
float sat(float x){return min(1.f,max(0.f,x));}
using Buf=vector<rgb>;
void blur(Buf& x,int a,int b) {
 Buf t(P*Q);
 for(int j=0;j<Q;++j) {
  rgb s;for(int i=-a;i<P+a;i++){
   if(i<P-a)s=s+x[j*P+i+a];
   if(i>a)s=s-x[j*P+i-a-1];
   if(i>=0&&i<P)t[j*P+i]=s*(1.f/(2*a+1));
  }
 }
 for(int i=0;i<P;++i) {
  rgb s;for(int j=-b;j<Q+b;j++){
   if(j<Q-b)s=s+t[(j+b)*P+i];
   if(j>b)s=s-t[(j-b-1)*P+i];
   if(j>=0&&j<Q)x[j*P+i]=s*(1.f/(2*b+1));
  }
 }
}
struct ray{int i;float u,v,glow,scan,mask;};
vector<ray> beams(W*H);
void project(){
 for(int y=0;y<H;++y)for(int x=0;x<W;++x){
  float a=(x+.5f-W/2)/(P/2),b=(y+.5f-H/2)/(Q*2);
  float u=(a*(.986f+.009f*a*a+.015f*b*b)+1)*P*.5f-.5f;
  float v=(b*(.993f+.011f*a*a+.006f*b*b)+1)*Q*.5f-.5f;
  float scan=.949f+.064f*cosf(v*6.28318530718f);
  float mask=sat((1.077f-sqrtf(a*a*a*a*a*a*a*a*.39f+b*b*b*b*b*b*b*b*.39f))/.20f);
  if(u<0 || v<0 ||u>=P-1 ||v>=Q-1){beams[y*W+x]={0,0,0,0,0,mask};continue;}
  float frac=v-int(v);
  frac=sat((frac-.132f)/.736f);
  frac=frac*frac*(3-2*frac);
  beams[y*W+x]={int(v)*P+int(u),u-int(u),frac,1.03f-.064f*(a*a+b*b),scan,mask};
 }
}
rgb fetch(const Buf& source,const ray& l){
 auto b=&source[l.i];
 return (b[0]*(1-l.u)+b[1]*l.u)*(1-l.v)+(b[P]*(1-l.u)+b[P+1]*l.u)*l.v;
}
u8 lim(float x){return (u8)min(255.f,max(0.f,x+.5f));}
void render(u8* pixels,u8* out){
 Buf source(P*Q);for(int i=0;i<P*Q;i++){
  float r=pixels[i*3],g=pixels[i*3+1],b=pixels[i*3+2];
  source[i]={max(0.f,r*1.018f-.047f*g+.026f*b),max(.0f,g*1.003f-.04f*r+.037f*b),max(0.f,b*.973f+.04f*g-.01f*r)};
 }
 Buf soft=source;blur(soft,1,0);
 for(int i=2;i<P*Q-2;i++){
   soft[i]=soft[i]*.68f+source[i]*.32f;
   soft[i].r=soft[i].r*.76f+source[i-1].r*.24f;
   soft[i].b=soft[i].b*.73f+source[i+1].b*.27f;
 }
 Buf fog=source;blur(fog,5,1);blur(fog,4,1);Buf bloom=fog;blur(bloom,21,5);blur(bloom,18,4);
 for(int i=0;i<W*H;i++){
  auto l=beams[i];rgb col={5.7f,5.8f,14.f};
  if(l.glow>0){col=col+(fetch(soft,l)*(.85f*l.scan)+fetch(fog,l)*.158f+fetch(bloom,l)*.14f)*l.glow;}
  col=col*(.48f+.52f*l.mask);
  out[3*i]=lim(col.r);out[3*i+1]=lim(col.g);out[3*i+2]=lim(col.b);
 }
}
int main(){project();vector<u8> screen(P*Q*3),display(SZ);
 while(fread(screen.data(),1,screen.size(),stdin)==screen.size()){
   render(screen.data(),display.data());fwrite(display.data(),1,SZ,stdout);
 }
}
