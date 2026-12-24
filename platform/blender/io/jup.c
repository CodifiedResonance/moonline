// Jupiter, stirred: its own winds, east and west in bands, carrying colour for a long while, with storms rolling between them.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 2048
#define H 1024
static float a[3][W*H],b[3][W*H],ux[W*H],uy[W*H],psi[W*H];
static unsigned R=99;static float rnd(){R^=R<<13;R^=R>>17;R^=R<<5;return (R>>8)/16777216.f;}
static float lat[256][256];
static float vn(float x,float y,int px){int i=(int)floorf(x),j=(int)floorf(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
 #define L(p,q) lat[(((p)%px)+px)%px&255][(q)&255]
 return (L(i,j)*(1-u)+L(i+1,j)*u)*(1-v)+(L(i,j+1)*(1-u)+L(i+1,j+1)*u)*v;}
// the jets, degrees north and metres a second, near enough to what Cassini tracked
static float J[][2]={{-90,0},{-72,5},{-64,32},{-58,-5},{-52,36},{-47,-3},{-43,32},{-38,-8},{-34,26},{-30,-18},{-26,42},{-19,-58},{-13,20},{-7,130},{-3,92},{0,80},{4,98},{7,105},{11,20},{16,-28},{19,-20},{23.5,150},{28,10},{31,-28},{35,32},{39,-20},{43,26},{47,-10},{52,34},{57,-5},{62,26},{67,-6},{74,18},{90,0}};
static float jet(float l){int n=sizeof J/sizeof J[0];for(int i=0;i<n-1;i++)if(l<=J[i+1][0]){float k=(l-J[i][0])/(J[i+1][0]-J[i][0]);k=k*k*(3-2*k);return J[i][1]*(1-k)+J[i+1][1]*k;}return 0;}
// zones and belts: how each latitude looks (linear)
static float C[][4]={{-90,.20,.17,.15},{-66,.23,.20,.17},{-56,.29,.25,.205},{-48,.26,.21,.165},{-41,.37,.32,.255},{-36,.30,.235,.175},{-31,.43,.375,.295},{-27,.34,.26,.185},{-22,.50,.455,.375},{-19.5,.46,.39,.30},{-17,.25,.145,.082},{-12,.285,.165,.092},{-8.5,.23,.135,.082},{-6.5,.50,.43,.32},{-3,.545,.49,.395},{2,.53,.465,.36},{6.2,.47,.39,.285},{8,.225,.135,.085},{12,.295,.175,.10},{16,.26,.155,.092},{19,.44,.37,.275},{23,.50,.45,.365},{27,.32,.235,.165},{31,.42,.36,.28},{36,.31,.25,.19},{42,.38,.325,.26},{48,.27,.225,.18},{58,.28,.24,.20},{68,.22,.19,.17},{90,.18,.155,.145}};
static void col(float l,float*o){int n=sizeof C/sizeof C[0];for(int i=0;i<n-1;i++)if(l<=C[i+1][0]){float k=(l-C[i][0])/(C[i+1][0]-C[i][0]);k=k*k*(3-2*k);for(int c=0;c<3;c++)o[c]=C[i][c+1]*(1-k)+C[i+1][c+1]*k;return;}}
int main(){
  for(int i=0;i<256;i++)for(int j=0;j<256;j++)lat[i][j]=rnd();
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float l=(y+.5f)/H*180-90;l+=1.5f*(vn(x*24.f/W,y*.05f,24)-.5f)+.9f*(vn(x*80.f/W,y*.14f+9,80)-.5f)+.5f*(vn(x*200.f/W,y*.4f,200)-.5f);float o[3];col(l<-90?-90:l>90?90:l,o);float t=.90f+.20f*vn(x*128.f/W,y*.33f,128);for(int c=0;c<3;c++)a[c][y*W+x]=o[c]*t;}
  // storms: ovals in the shear, small ones in strings, and the one everybody knows
  struct{float x,l,r,s;}V[120];int nv=0;
  #define ADD(X,Lat,Rr,S) V[nv].x=X,V[nv].l=Lat,V[nv].r=Rr,V[nv++].s=S
  ADD(1180,-22.4f,8.2f,1.0f);for(int i=0;i<8;i++)ADD(90+i*235+60*rnd(),-40.5f+rnd(),1.9f+.7f*rnd(),.55f);ADD(1520,-33.2f,3.2f,.75f);
  for(int i=0;i<22;i++)ADD(rnd()*W,15.5f+2*rnd(),.9f+1.2f*rnd(),-.45f);for(int i=0;i<34;i++){float l=(rnd()<.5f?-1:1)*(44+30*rnd());ADD(rnd()*W,l,.8f+1.1f*rnd(),(rnd()<.5f?-1:1)*.4f);}for(int i=0;i<16;i++)ADD(1260+rnd()*560,-14.5f+3*rnd(),.9f+1.3f*rnd(),(rnd()<.5f?-1:1)*.6f);
  for(int i=0;i<nv;i++){int cy=(int)((V[i].l+90)/180*H);float cl=cosf(V[i].l/57.3f);for(int y=cy-90;y<cy+90;y++)if(y>=0&&y<H)for(int x=0;x<W;x++){float dx=x-V[i].x;if(dx>W/2)dx-=W;if(dx<-W/2)dx+=W;dx=dx*180/H*cl/1.7f;float dy=(y+.5f)/H*180-90-V[i].l,d=sqrtf(dx*dx+dy*dy)/V[i].r;if(d<1.15f){float k=1-(d-.75f)/.4f;k=k<0?0:k>1?1:k;static float QW[3]={.50f,.45f,.37f},QR[3]={.36f,.135f,.062f},QB[3]={.13f,.075f,.05f};float*q=i==0?QR:V[i].s<0?QB:QW;float g=i==0?(1-.25f*sinf(d*17)*(d>.3f)):1;for(int c=0;c<3;c++)a[c][y*W+x]+=k*(q[c]*g-a[c][y*W+x])*(i==0?.95f:.7f);}}}
  int IT=1500;for(int it=0;it<IT;it++){
    if(it%25==0){float T=it*.004f;
      #pragma omp parallel for
      for(int y=0;y<H;y++)for(int x=0;x<W;x++){float cl=cosf(((y+.5f)/H*180-90)/57.3f),e=(vn(x*40.f/W+T,y*40.f/1024*1.6f+T*.7f,40)-.5f)*20+(vn(x*110.f/W-T,y*110.f/1024*1.6f,110)-.5f)*9.f+(vn(x*230.f/W,y*230.f/1024*1.5f-T,230)-.5f)*3.4f;psi[y*W+x]=e*(.25f+.75f*cl);}
      for(int i=0;i<nv;i++){int cy=(int)((V[i].l+90)/180*H);float cl=cosf(V[i].l/57.3f);for(int y=cy-110;y<cy+110;y++)if(y>=0&&y<H)for(int x=0;x<W;x++){float dx=x-V[i].x;if(dx>W/2)dx-=W;if(dx<-W/2)dx+=W;if(fabsf(dx)>200)continue;dx=dx*180/H*cl/1.7f;float dy=(y+.5f)/H*180-90-V[i].l,d2=(dx*dx+dy*dy)/(V[i].r*V[i].r);if(d2<9)psi[y*W+x]+=V[i].s*(V[i].l<0?1:-1)*V[i].r*5.2f*expf(-d2*.9f);}}
      for(int y=1;y<H-1;y++)for(int x=0;x<W;x++){float l=(y+.5f)/H*180-90,vm=0;for(int i=0;i<1;i++){float dx=x-V[i].x,dy=l-V[i].l;dx*=180.f/H/1.7f;float d=sqrtf(dx*dx+dy*dy)/V[i].r;vm=d<1.5f?1-(d<.9f?0:(d-.9f)/.6f):0;}
        ux[y*W+x]=(psi[(y+1)*W+x]-psi[(y-1)*W+x])*.5f+jet(l)*.0050f*(1-vm);uy[y*W+x]=-(psi[y*W+(x+1)%W]-psi[y*W+(x+W-1)%W])*.5f*.8f;}}
    float dt=.55f;
    #pragma omp parallel for
    for(int y=1;y<H-1;y++){for(int x=0;x<W;x++){int k=y*W+x;float px=x-dt*ux[k],py=y-dt*uy[k];if(py<0)py=0;if(py>H-2.01f)py=H-2.01f;int i=(int)floorf(px),j=(int)py;float u=px-i,v=py-j;int i0=((i%W)+W)%W;
      // sharp: a cubic each way, or the stirring just turns to fog
      float wu[4]={-.5f*u+u*u-.5f*u*u*u,1-2.5f*u*u+1.5f*u*u*u,.5f*u+2*u*u-1.5f*u*u*u,-.5f*u*u+.5f*u*u*u},wv[4]={-.5f*v+v*v-.5f*v*v*v,1-2.5f*v*v+1.5f*v*v*v,.5f*v+2*v*v-1.5f*v*v*v,-.5f*v*v+.5f*v*v*v};
      for(int c=0;c<3;c++){float s=0,mn=9,mx=-9;for(int q=1;q<3;q++){int yy=j+q-1;yy=yy>H-1?H-1:yy;float*r=a[c]+yy*W;float r1=r[i0],r2=r[(i0+1)%W];mn=fminf(mn,fminf(r1,r2));mx=fmaxf(mx,fmaxf(r1,r2));}for(int q=0;q<4;q++){int yy=j+q-1;yy=yy<0?0:yy>H-1?H-1:yy;float*r=a[c]+yy*W;s+=wv[q]*(wu[0]*r[(i0+W-1)%W]+wu[1]*r[i0]+wu[2]*r[(i0+1)%W]+wu[3]*r[(i0+2)%W]);}b[c][k]=s<mn?mn:s>mx?mx:s;}}}
    // it is fed as it is stirred, so the bands stay bands
    #pragma omp parallel for
    for(int y=1;y<H-1;y++){float l=(y+.5f)/H*180-90,o[3];for(int x=0;x<W;x++){float dx=(x-V[0].x)*180.f/H/1.7f,dy=l-V[0].l,d=sqrtf(dx*dx+dy*dy)/V[0].r;float k=d<1.05f?.0f:.00075f;float ll=l+2.4f*(vn(x*60.f/W,y*.11f+it*.002f,60)-.5f)*2;col(ll,o);float t=.78f+.44f*vn(x*230.f/W+it*.01f,y*.5f,230);for(int c=0;c<3;c++){float q=b[c][y*W+x];q+=k*(o[c]*t-q);a[c][y*W+x]=q<0?0:q;}}}
  }
  FILE*f=fopen("jup.f32","wb");for(int c=0;c<3;c++)fwrite(a[c],4,W*H,f);fclose(f);
}
