// cloud, seen from straight above and lit from above: a tile of it that repeats, marched through properly so that the light goes in and comes back out
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 1024
#define D 128
static unsigned R=77;static float rnd(){R^=R<<13;R^=R>>17;R^=R<<5;return (R>>8)/16777216.f;}
static float L3[64][64][64];
static inline float vn(float x,float y,float z,int px,int py){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);float u=x-i,v=y-j,w=z-k;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);int i1=((i+1)%px+px)%px&63,j1=((j+1)%py+py)%py&63,k1=(k+1)&63;i=(i%px+px)%px&63;j=(j%py+py)%py&63;k&=63;
  #define P(a,b,c) L3[a][b][c]
  return ((P(i,j,k)*(1-u)+P(i1,j,k)*u)*(1-v)+(P(i,j1,k)*(1-u)+P(i1,j1,k)*u)*v)*(1-w)+((P(i,j,k1)*(1-u)+P(i1,j,k1)*u)*(1-v)+(P(i,j1,k1)*(1-u)+P(i1,j1,k1)*u)*v)*w;}
static float HF[N*N];
static void ball(float cx,float cy,float r,float sq){float base=HF[((int)(cy*N)%N)*N+((int)(cx*N)%N)];int q=(int)(r*N)+1,ix=(int)(cx*N),iy=(int)(cy*N);for(int b=-q;b<=q;b++)for(int a=-q;a<=q;a++){float dd=(a*a+b*b)/(r*r*N*N);if(dd>=1)continue;int i=((iy+b+N)%N)*N+((ix+a+N)%N);float h=base-r*.30f*sq+r*sq*sqrtf(1-dd);if(h>HF[i])HF[i]=h;}}
static float smo(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float A[N*N],B[N*N],H[N*N],T[N*N],S[N*N],S2[N*N],den[N*N];
int main(int c,char**v){int kind=atoi(v[1]);for(int i=0;i<64;i++)for(int j=0;j<64;j++)for(int k=0;k<64;k++)L3[i][j][k]=rnd();
  for(int i=0;i<N*N;i++){T[i]=1;S[i]=0;H[i]=0;A[i]=B[i]=0;}
  if(kind==0){for(int y=0;y<N;y++)for(int x=0;x<N;x++)HF[y*N+x]=.030f+.040f*vn(x*5.f/N,y*5.f/N,3,5,5);
    for(int i=0;i<70;i++){float a=rnd(),b=rnd();if(vn(a*3,b*3,9,3,3)<.42f)continue;ball(a,b,.035f+.075f*rnd()*rnd(),.62f);}
    for(int i=0;i<900;i++)ball(rnd(),rnd(),.012f+.026f*rnd(),.72f);for(int i=0;i<3600;i++)ball(rnd(),rnd(),.005f+.011f*rnd(),.70f);
    float m=0;for(int i=0;i<N*N;i++)if(HF[i]>m)m=HF[i];for(int i=0;i<N*N;i++)HF[i]*=.236f/m;}
  // the sun is nearly overhead: it slides a little with every slice
  float sx=kind?.55f:.95f,sy=kind?.20f:.45f;
  for(int z=0;z<D;z++){float h=1-(z+.5f)/D;     // 1 is the top
    #pragma omp parallel for schedule(dynamic,16)
    for(int y=0;y<N;y++)for(int x=0;x<N;x++){float X=(float)x/N,Y=(float)y/N,d;
      if(kind==0){   // heaped: heads on heads on heads
        float n1=vn(X*30,Y*30,h*9,30,30)-.5f,n2=vn(X*62,Y*62,h*19+4,62,62)-.5f;int xi=(int)(x+n1*13+N)%N,yi=(int)(y+n2*9+N)%N;float t=(HF[yi*N+xi]+n1*.026f+n2*.015f-h*.24f)/.034f;d=t<=0?0:(t>1?1:t*t*(3-2*t));float q=vn(X*48,Y*48,h*22,48,48)*.6f+vn(X*60+3,Y*60,h*40+5,60,60)*.4f;d*=(.35f+1.0f*q)*.058f;}
      else{   // drawn out: ice, combed by the wind into long tails
        float wv=(vn(X*3,Y*3,1,3,3)-.5f)*.16f+(vn(X*7,Y*9,3,7,9)-.5f)*.05f;float y2=Y+wv,x2=X+(vn(X*3+5,Y*5,2,3,5)-.5f)*.2f;
        float a=vn(x2*2,y2*9,h*.5f,2,9)*.6f+vn(x2*4,y2*23,h*.8f+3,4,23)*.4f;float f1=vn(x2*2,y2*62,h*1.6f,2,62),f2=vn(x2*5+.5f*vn(X*8,Y*8,1,8,8),y2*62+31*x2*0+h*2+.37f,h*2.5f+4,5,62),f3=vn(x2*7,(y2+.13f)*64*2,h*3+9,7,64),f4=vn(x2*17,(y2+.41f)*64*3,h*4+2,17,64),f5=vn(x2*4,(y2+.7f)*64*4,h*2+12,4,64);
        float w=.30f*f1+.24f*f2+.20f*f3+.12f*f4+.14f*f5;float e=smo(.44f,.74f,a);d=(e*.9f+.12f*a)*smo(.36f,.66f,w*.86f+e*.12f)*smo(0,.3f,h)*smo(1,.6f,h)*.085f;}
      den[y*N+x]=d;}
    #pragma omp parallel for
    for(int y=0;y<N;y++)for(int x=0;x<N;x++){int i=y*N+x;float d=den[i],tau=d,li=S[i];float l=.50f*expf(-li)+.32f*expf(-li*.30f)+.18f*expf(-li*.08f);l*=1-.35f*expf(-d*22);float e=expf(-tau);float a=T[i]*(1-e);A[i]+=a;B[i]+=a*l;H[i]+=a*h;T[i]*=e;}
    // the light goes on down, sideways a little, spreading
    #pragma omp parallel for
    for(int y=0;y<N;y++)for(int x=0;x<N;x++){float px=x-sx,py=y-sy;int i=(int)floorf(px),j=(int)floorf(py);float u=px-i,w=py-j;
      #define G(a,b) S[(((b)+N)%N)*N+((a)+N)%N]
      float q=(G(i,j)*(1-u)+G(i+1,j)*u)*(1-w)+(G(i,j+1)*(1-u)+G(i+1,j+1)*u)*w;float bl=(G(i-1,j)+G(i+1,j)+G(i,j-1)+G(i,j+1))*.25f;S2[y*N+x]=q*.90f+bl*.10f+den[y*N+x]*1.35f;}
    memcpy(S,S2,sizeof S);}
  char nm[32];sprintf(nm,"c%d.f32",kind);FILE*f=fopen(nm,"wb");fwrite(A,4,N*N,f);fwrite(B,4,N*N,f);fwrite(H,4,N*N,f);fclose(f);}
