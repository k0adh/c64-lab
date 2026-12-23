// 960 fields, 32 beats and two 32-pose banks of actual Apple IIe captures.
// Scene changes follow a horizontal TV wipe; the road position stays in phase.
#include <array>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <vector>
#include <cstdio>
#include <algorithm>
using namespace std;
using u8=unsigned char;
constexpr int W=1200,H=900,ROW=W*3,SZ=H*ROW;
inline float ramp(float v){return min(1.f,max(0.f,v));}
inline u8 channel(float x){return (u8)min(255.f,max(0.f,x+.5f));}
unsigned hash32(unsigned x){ x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16;return x;}
float rnd(unsigned s){return float(hash32(s)&65535)/65535;}
int main(){
    FILE *f=fopen("display.rgb","rb");if(!f){perror("display.rgb");return 1;}
    vector<u8> frame(SZ*64),out(SZ);
    if(fread(frame.data(),SZ,64,f)!=64){fprintf(stderr,"Need 64 complete screens\n");return 1;}
    fclose(f);
    for(int k=0;k<960;k++){
        int a=k/5%32,b=(a+31)%32;
        // Small persistence on the first field of each new pose.
        float persistence=(k%5==0)?.115f:0.f;
        float pulse=1.0f+.026f*expf(-.205f*(k%30));
        float barloc=fmodf(k*3.75f+290,1200.f)-150;
        int stage=(k>=240&&k<720);
        bool wipe=(k>=231&&k<=250)||(k>=711&&k<=730);
        float cut=(k<480 ? k-231 : k-711)*(H+140.f)/19-70.f;
        for(int y=0;y<H;y++){
            int delta=0,bank=stage; float flare=0;
            if(wipe) {
                float dy=y-cut;
                bank=dy<0 ? (k<480) : (k>480);
                float w=expf(-.0008f*(dy*dy));
                delta=roundf(w*(7.5f*sinf(.19f*dy+.4f*k)+rnd(y+3276*k)*4-2));
                flare=15.f*w+29.f*expf(-.15f*(dy*dy));
            }
            float v=(y-barloc)/57.f;
            float scan=expf(-v*v);
            float luma=pulse+.017f*scan+.004f*(rnd(y*8192+k*5047)-.5f);
            const u8* cur=frame.data()+SZ*(a+32*bank)+ROW*y;
            const u8* old=frame.data()+SZ*(b+32*bank)+ROW*y;
            u8* dst=out.data()+ROW*y;
            unsigned n=hash32(y+88099*k);
            for(int i=0;i<W;i++){
                int x=delta?clamp(i+delta,0,W-1):i;
                n=n*1664525u+1013904223u;
                float grit=(int(n>>24)-128)*(.009f+flare*.0012f);
                int rc=3*x;
                float v1=cur[rc]*(1-persistence)+old[rc]*persistence;
                float v2=cur[rc+1]*(1-persistence)+old[rc+1]*persistence;
                float v3=cur[rc+2]*(1-persistence)+old[rc+2]*persistence;
                dst[3*i]=channel(v1*luma+grit+.42f*flare);
                dst[3*i+1]=channel(v2*luma+grit+.66f*flare);
                dst[3*i+2]=channel(v3*luma+grit+flare);
            }
        }
        if(fwrite(out.data(),1,SZ,stdout)!=SZ)return 1;
    }
}
