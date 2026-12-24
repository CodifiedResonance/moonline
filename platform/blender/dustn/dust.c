// dust, as it looks in front of a light. tileable. R: how much of it there is (billows, folded over and over). G: threads drawn out along the flow. B: fine grain, to eat the edges
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#define N 2048
static float R[N*N],G[N*N],B[N*N];
static inline uint32_t hs(int x,int y,int s){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline int wr(int a,int p){a%=p;return a<0?a+p:a;}
static float gn(float x,float y,int px,int py,int s){int ix=(int)floorf(x),iy=(int)floorf(y);float fx=x-ix,fy=y-iy,v[4];
  for(int k=0;k<4;k++){int dx=k&1,dy=k>>1;uint32_t h=hs(wr(ix+dx,px),wr(iy+dy,py),s);float a=(h&0xffff)/65536.f*6.2831853f;v[k]=cosf(a)*(fx-dx)+sinf(a)*(fy-dy);}
  float u=fx*fx*fx*(fx*(fx*6-15)+10),w=fy*fy*fy*(fy*(fy*6-15)+10);return ((v[0]+(v[1]-v[0])*u)*(1-w)+(v[2]+(v[3]-v[2])*u)*w)*1.5f;}
static float fb(float x,float y,int px,int py,int o,int s,float g){float a=1,t=0,n=0;for(int i=0;i<o;i++){t+=a*gn(x,y,px,py,s+i*17);n+=a;x*=2;y*=2;px*=2;py*=2;a*=g;}return t/n;}
static float bl(float x,float y,int px,int py,int o,int s,float g){float a=1,t=0,n=0;for(int i=0;i<o;i++){float v=fabsf(gn(x,y,px,py,s+i*17));t+=a*v;n+=a;x*=2;y*=2;px*=2;py*=2;a*=g;}return t/n;}
static int cf(const void*a,const void*b){float d=*(float*)a-*(float*)b;return d<0?-1:d>0;}
static void rank(float*F){int m=1<<16;float*q=malloc(m*4);for(int i=0;i<m;i++)q[i]=F[(size_t)hs(i,7,3)%(N*N)];qsort(q,m,4,cf);
  #pragma omp parallel for
  for(int i=0;i<N*N;i++){int lo=0,hi=m-1;while(lo<hi){int c=(lo+hi)/2;if(q[c]<F[i])lo=c+1;else hi=c;}F[i]=(float)lo/m;}free(q);}
int main(){
  #pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){float u=(float)i/N,v=(float)j/N;
    float w1=fb(u*3,v*3,3,3,5,11,.5),w2=fb(u*3+1.7f,v*3+9.2f,3,3,5,23,.5);
    float W1=fb(u*3,v*3,3,3,2,11,.5),W2=fb(u*3+1.7f,v*3+9.2f,3,3,2,23,.5),a=u*4+W1*.20f,b=v*4+W2*.20f;float w3=fb(a*2,b*2,8,8,4,41,.55),w4=fb(a*2+3.1f,b*2+7.7f,8,8,4,53,.55);
    float c=a+w3*.07f,d=b+w4*.07f;
    float body=fb(c,d,4,4,8,71,.56),bil=bl(c*2,d*2,8,8,7,97,.58);                  // big shapes, and the folded billows on them
    R[j*N+i]=body*1.15f+bil*.80f+.30f*bl(c*6,d*6,24,24,5,131,.62)+.10f*fb(c*16,d*16,64,64,4,133,.6);
    // threads: noise pulled out long, in v, and combed by a slow warp
    float tu=u*24+w1*2.2f+w3*.55f,tv=v*2+w2*.35f;float r1=1-fabsf(fb(tu,tv,24,2,5,151,.62))*2.4f,r2=1-fabsf(fb(tu*2.7f+4,tv*2+1,-1<0?1<<20:1,1<<20,1,171,.5));
    (void)r2;float f2=1-fabsf(fb(tu*3,tv*3,72,6,4,191,.6))*2.4f;G[j*N+i]=.55f*powf(fmaxf(r1,0),3)+.45f*powf(fmaxf(f2,0),3)+.35f*fb(u*6+w1,v*2,6,2,4,211,.5);
    B[j*N+i]=fb(u*40+w3*2,v*40+w4*2,40,40,5,231,.62);}
  rank(R);rank(G);rank(B);FILE*f=fopen("dustn/dust.raw","wb");fwrite(R,4,N*N,f);fwrite(G,4,N*N,f);fwrite(B,4,N*N,f);fclose(f);return 0;}
