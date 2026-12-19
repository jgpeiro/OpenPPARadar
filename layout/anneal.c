// simulated-annealing placement: courtyard overlap, forbidden area, wire length, pin-to-pin pulls
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define MP 320
#define MN 340
typedef struct{int fixed,reg,np,rot; float x,y,bx0,by0,bx1,by1; int net[212]; float px[212],py[212];}Part;
static Part P[MP]; static int n,nn,na; static float nw[MN]; static int A[600][4]; static float aw[600];
static int W,H,R; static int *S; static float G=.25;
static int nl[MN][420][2],nc[MN]; static int pa[MP][60],pc[MP];
static unsigned long long s0=88172645463325252ULL; static inline double rnd(){s0^=s0<<13;s0^=s0>>7;s0^=s0<<17;return (s0>>11)/9007199254740992.0;}
static inline void rt(int r,float x,float y,float*u,float*v){switch(r&3){case 0:*u=x;*v=y;break;case 1:*u=y;*v=-x;break;case 2:*u=-x;*v=-y;break;default:*u=-y;*v=x;}} // KiCad +90 = ccw on screen, y down
static inline void box(Part*p,float*b){float a,c,d,e;rt(p->rot,p->bx0,p->by0,&a,&c);rt(p->rot,p->bx1,p->by1,&d,&e);b[0]=p->x+fminf(a,d);b[2]=p->x+fmaxf(a,d);b[1]=p->y+fminf(c,e);b[3]=p->y+fmaxf(c,e);}
static inline void pin(int i,int k,float*x,float*y){float u,v;rt(P[i].rot,P[i].px[k],P[i].py[k],&u,&v);*x=P[i].x+u;*y=P[i].y+v;}
static float blocked(int i){float b[4];box(&P[i],b);int x0=floorf(b[0]/G),y0=floorf(b[1]/G),x1=ceilf(b[2]/G),y1=ceilf(b[3]/G);float pen=0;if(x0<0||y0<0||x1>W||y1>H)return 400;int*s=S+(long)P[i].reg*(W+1)*(H+1);return (s[y1*(W+1)+x1]-s[y0*(W+1)+x1]-s[y1*(W+1)+x0]+s[y0*(W+1)+x0])*G*G;}
static float MR[32];
static float over(int i){float b[4],c[4],o=0,M=MR[P[i].reg];box(&P[i],b);for(int j=0;j<n;j++){if(j==i||P[j].reg!=P[i].reg)continue;box(&P[j],c);float dx=fminf(b[2],c[2])-fmaxf(b[0],c[0])+M,dy=fminf(b[3],c[3])-fmaxf(b[1],c[1])+M;if(dx>0&&dy>0)o+=dx*dy+.3*fminf(dx,dy);}return o;}
static float wl(int k){float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;if(nw[k]==0||nc[k]<2)return 0;for(int j=0;j<nc[k];j++){float x,y;pin(nl[k][j][0],nl[k][j][1],&x,&y);x0=fminf(x0,x);x1=fmaxf(x1,x);y0=fminf(y0,y);y1=fmaxf(y1,y);}return nw[k]*(x1-x0+y1-y0);}
static float att(int a){float x,y,u,v;pin(A[a][0],A[a][1],&x,&y);pin(A[a][2],A[a][3],&u,&v);return aw[a]*hypotf(x-u,y-v);}
static float wire(int i){float c=0;int seen[212],m=0;for(int k=0;k<P[i].np;k++){int q=P[i].net[k];if(q<0)continue;int d=0;for(int j=0;j<m;j++)d|=seen[j]==q;if(d)continue;seen[m++]=q;c+=wl(q);}for(int j=0;j<pc[i];j++)c+=att(pa[i][j]);return c;}
int main(int c,char**v){FILE*f=fopen(v[1],"r");double N=atof(v[2]);s0+=atoi(v[3])*7919ULL;if(fscanf(f,"%d %d %d %d %d %d",&n,&nn,&na,&W,&H,&R)!=6)return 1;
 for(int i=0;i<R;i++)fscanf(f,"%f",&MR[i]);
 for(int i=0;i<nn;i++)fscanf(f,"%f",&nw[i]);
 for(int i=0;i<n;i++){Part*p=P+i;fscanf(f,"%d %d %f %f %d %f %f %f %f %d",&p->fixed,&p->reg,&p->x,&p->y,&p->rot,&p->bx0,&p->by0,&p->bx1,&p->by1,&p->np);for(int k=0;k<p->np;k++){fscanf(f,"%d %f %f",&p->net[k],&p->px[k],&p->py[k]);int q=p->net[k];if(q>=0&&nc[q]<420){nl[q][nc[q]][0]=i;nl[q][nc[q]++][1]=k;}}}
 for(int i=0;i<na;i++){fscanf(f,"%d %d %d %d %f",&A[i][0],&A[i][1],&A[i][2],&A[i][3],&aw[i]);pa[A[i][0]][pc[A[i][0]]++]=i;if(A[i][2]!=A[i][0])pa[A[i][2]][pc[A[i][2]]++]=i;}
 S=calloc((long)R*(W+1)*(H+1),4);for(int r=0;r<R;r++)for(int y=0;y<H;y++){static char l[4000];fscanf(f,"%s",l);int*s=S+(long)r*(W+1)*(H+1);for(int x=0;x<W;x++)s[(y+1)*(W+1)+x+1]=(l[x]=='1')+s[y*(W+1)+x+1]+s[(y+1)*(W+1)+x]-s[y*(W+1)+x];}
 int mv[MP],m=0;for(int i=0;i<n;i++)if(!P[i].fixed)mv[m++]=i;
 double T0=20,T1=.02;for(double t=0;t<N;t++){double fr=t/N,T=T0*pow(T1/T0,fr),L=2+60*fr*fr;int i=mv[(int)(rnd()*m)];Part o=P[i];double e0=wire(i)+L*(over(i)+2*blocked(i));int j=-1;Part o2;double r=rnd();
  double d=.1+14*pow(1-fr,2);
  if(r<.12){j=mv[(int)(rnd()*m)];if(j==i||P[j].reg!=P[i].reg)continue;o2=P[j];e0+=wire(j)+L*(over(j)+2*blocked(j));float tx=P[i].x,ty=P[i].y;P[i].x=P[j].x;P[i].y=P[j].y;P[j].x=tx;P[j].y=ty;}
  else if(r<.3)P[i].rot=(P[i].rot+1+(int)(rnd()*3))&3;else{P[i].x+=d*(2*rnd()-1);P[i].y+=d*(2*rnd()-1);P[i].x=roundf(P[i].x*20)/20;P[i].y=roundf(P[i].y*20)/20;if(rnd()<.1)P[i].rot=(int)(rnd()*4)&3;}
  double e1=wire(i)+L*(over(i)+2*blocked(i));if(j>=0)e1+=wire(j)+L*(over(j)+2*blocked(j));
  if(e1>e0&&rnd()>exp((e0-e1)/T)){P[i]=o;if(j>=0)P[j]=o2;}}
 double w=0,ov=0,bl=0;for(int k=0;k<nn;k++)w+=wl(k);for(int k=0;k<na;k++)w+=att(k);for(int i=0;i<n;i++)if(!P[i].fixed){ov+=over(i);bl+=blocked(i);}
 fprintf(stderr,"wire %.1f overlap %.2f blocked %.2f\n",w,ov,bl);for(int i=0;i<n;i++)printf("%d %.4f %.4f %d %.3f %.3f\n",i,P[i].x,P[i].y,P[i].rot,P[i].fixed?0:over(i),P[i].fixed?0:blocked(i));}
