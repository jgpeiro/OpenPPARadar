// Negotiated-congestion grid router (PathFinder style). Any number of layers, several track widths, vias through all layers.
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
typedef int32_t I; typedef int16_t S; typedef uint8_t U;
static I W,H,L,NC; static long N; static double g;
static S **fix;      // [c*L+l] fixed copper dilated for track class c: 0 free, id, -1 blocked
static S *fixv;      // same for via centres (all layers together)
static U **occ; static U *occv;  // other routed nets, dilated
static uint16_t **hist; static uint16_t *histv; static I *mark; static I gen=0;
static double *rc; static double rv,cl,hh; // class half widths, via radius, clearance, minimum via-to-via centre distance
typedef struct{I id,cls,nt,plane,np; I *ts; I *cells; I *path; I pcap; I bad; I wcls;} Net; // terminals: cells[ts[t]..ts[t+1]) ; path: list of cells (l*N+c), -1 separates branches
static Net *net; static I nn;
static I *dx,*dy;
// disc tables
typedef struct{I n; I *off;} Disc; static Disc mk(double r){Disc d; I R=(I)floor(r/g); d.n=0; d.off=malloc(sizeof(I)*2*(2*R+3)*(2*R+3)); for(I y=-R;y<=R;y++)for(I x=-R;x<=R;x++) if((x*x+y*y)*g*g<=r*r+1e-9){d.off[2*d.n]=x;d.off[2*d.n+1]=y;d.n++;} return d;}
static Disc *TT; // [cs*NC+cr] track of class cs seen by class cr
static Disc *TV; // track class cs seen by vias
static Disc *VT; // via seen by track class cr
static Disc VV;
static inline void st8(U*m,long c,int s){ if(s>0){ if(m[c]<255)m[c]++; } else if(m[c])m[c]--; }
static void disc(U*m,long c,Disc*d,int s,I*mk_,I gn){ I x=c%W,y=c/W; for(I i=0;i<d->n;i++){ I a=x+d->off[2*i],b=y+d->off[2*i+1]; if(a<0||b<0||a>=W||b>=H)continue; long q=(long)b*W+a; if(mk_[q]==gn)continue; mk_[q]=gn; st8(m,q,s);} }
static int isvia(Net*n,I i){ if(i<=0||i>=n->np)return 0; I a=n->path[i-1],b=n->path[i]; return a>=0&&b>=0&&a%N==b%N&&a!=b; }
#define PEND(i) (n->plane>1&&(i+1==n->np||n->path[i+1]<0))
static void stamp(Net*n,int s){ if(!n->np)return; I k=0;
  for(I cr=0;cr<NC;cr++)for(I l=0;l<L;l++){ gen++; U*m=occ[cr*L+l]; for(I i=0;i<n->np;i++){ I p=n->path[i]; if(p<0){k=-1-p;continue;} if(p/N==l) disc(m,p%N,&TT[k*NC+cr],s,mark,gen); if(isvia(n,i)||PEND(i)) disc(m,p%N,&VT[cr],s,mark,gen);} }
  gen++; for(I i=0;i<n->np;i++){ I p=n->path[i]; if(p<0){k=-1-p;continue;} if(isvia(n,i)||PEND(i)) disc(occv,p%N,&VV,s,mark,gen); } for(I i=0;i<n->np;i++){ I p=n->path[i]; if(p<0){k=-1-p;continue;} disc(occv,p%N,&TV[k],s,mark,gen);} }
static int conflict(Net*n,int addh){ int c=0; I k=0; for(I i=0;i<n->np;i++){ I p=n->path[i]; if(p<0){k=-1-p;continue;} I l=p/N; long q=p%N; if(occ[k*L+l][q]){c++; if(addh&&hist[l][q]<60000)hist[l][q]+=addh;} if(isvia(n,i)||PEND(i)) if(occv[q]){c++; if(addh&&histv[q]<60000)histv[q]+=addh;} } return c; }
// heap
typedef struct{uint32_t f; I c;} HN; static HN *hp; static long hn,hcap;
static void push(uint32_t f,I c){ if(hn==hcap){hcap*=2;hp=realloc(hp,hcap*sizeof(HN));} long i=hn++; while(i){long p=(i-1)/2; if(hp[p].f<=f)break; hp[i]=hp[p]; i=p;} hp[i].f=f;hp[i].c=c; }
static HN pop(){ HN r=hp[0],x=hp[--hn]; long i=0; for(;;){long a=2*i+1; if(a>=hn)break; if(a+1<hn&&hp[a+1].f<hp[a].f)a++; if(hp[a].f>=x.f)break; hp[i]=hp[a]; i=a;} hp[i]=x; return r; }
static uint32_t *dist; static I *prev; static I *seen; static I sg=0; static U *tgt; static I *tg; static I tgg=0; static I *srcm;
static int lw[16]; // layer cost
static int viac=220;
// can a track of class k leave this terminal? (fixed copper only, cached)
static signed char *esc; static I *bfs; static I bg_=0; static I *bm;
static int escape(I id,I*cells,I n0,I k,I gi){ signed char*e=&esc[(long)gi*NC+k]; if(*e>=0)return *e; bg_++; I h=0,t=0; for(I i=0;i<n0&&t<3000;i++){I c=cells[i]; S v=fix[k*L+c/N][c%N]; if((v==0||v==id)&&bm[c]!=bg_){bm[c]=bg_;bfs[t++]=c;}}
  while(h<t&&t<6000){ I c=bfs[h++]; I l=c/N; long q=c%N; I x=q%W,y=q/W; S*f=fix[k*L+l]; for(int a=0;a<4;a++){I X=x+dx[a],Y=y+dy[a]; if(X<0||Y<0||X>=W||Y>=H)continue; long Q=(long)Y*W+X; S v=f[Q]; if(!(v==0||v==id))continue; I E_=l*N+Q; if(bm[E_]==bg_)continue; bm[E_]=bg_; bfs[t++]=E_;} }
  *e=t>=5000+0*n0||t>n0+2500; return *e; }
// route one net; for every branch the widest class that can reach is used; pres = present congestion factor
static int route(Net*n,I*cls,I ncl,I lv,double pres,int hard,I gi0){
  I id=n->id; n->np=0; I nt=n->nt; char*done=calloc(nt+1,1); if(!nt){free(done);return 1;} done[0]=1; I left=nt-1; 
  I ncs=0,ccap=1024; I*cs=malloc(ccap*4); 
  #define ADD(c) do{ if(ncs==ccap){ccap*=2;cs=realloc(cs,ccap*4);} cs[ncs++]=c; }while(0)
  for(I i=n->ts[0];i<n->ts[1];i++)ADD(n->cells[i]);
  int ok=1; int plane=n->plane>1; if(plane)left=1; I kk=lv;
  while(left>0){ I k=cls[kk]; sg++; tgg++; I bx0=W,bx1=-1,by0=H,by1=-1; I any=0;
    if(plane){ if(kk+1<ncl&&!escape(id,n->cells+n->ts[0],n->ts[1]-n->ts[0],k,gi0)){kk++;continue;} any=1; }
    if(!plane) for(I t=1;t<nt;t++) if(!done[t]){ if(kk+1<ncl&&!escape(id,n->cells+n->ts[t],n->ts[t+1]-n->ts[t],k,gi0+t))continue; any=1; for(I i=n->ts[t];i<n->ts[t+1];i++){ I c=n->cells[i]; if(kk+1<ncl){S v_=fix[k*L+c/N][c%N]; if(!(v_==0||v_==id))continue;} tg[c]=tgg*64+0; srcm[c]=t; I x=(c%N)%W,y=(c%N)/W; if(x<bx0)bx0=x; if(x>bx1)bx1=x; if(y<by0)by0=y; if(y>by1)by1=y; } }
    if(!any){ kk++; if(kk>=ncl){ok=0;break;} continue; }
    hn=0; 
    #define HEU(c) (plane?0:({I x_=((c)%N)%W,y_=((c)%N)/W; I a_=x_<bx0?bx0-x_:x_>bx1?x_-bx1:0,b_=y_<by0?by0-y_:y_>by1?y_-by1:0; (uint32_t)(a_>b_?a_*10+b_*4:b_*10+a_*4);}))
    for(I i=0;i<ncs;i++){ I c=cs[i]; if(seen[c]==sg)continue; if(kk+1<ncl){S v_=fix[k*L+c/N][c%N]; if(!(v_==0||v_==id))continue;} seen[c]=sg; dist[c]=0; prev[c]=-1; push(HEU(c),c);} 
    I goal=-1; long pops=0; uint32_t bg=0xffffffffu; I bgc=-1;
    while(hn){ HN h=pop(); I c=h.c; uint32_t d=dist[c]; if(h.f>d+HEU(c))continue; pops++; I l=c/N; long q=c%N; I x=q%W,y=q/W;
      if(plane){ if(h.f>=bg){goal=bgc;break;} S fv=fixv[q]; if((fv==0||fv==id)&&!(hard&&occv[q])&&tgt[q]){ uint32_t ex=(uint32_t)(occv[q]*pres*40+histv[q]); if(ex==0){goal=c;break;} if(d+ex<bg){bg=d+ex;bgc=c;} } }
      else if(tg[c]==tgg*64){ goal=c; break; }
      S*f=fix[k*L+l]; U*o=occ[k*L+l]; uint16_t*hh_=hist[l]; int pdx=0,pdy=0; if(prev[c]>=0&&prev[c]/N==l){ I pp=prev[c]%N; pdx=x-pp%W; pdy=y-pp/W; }
      for(int a=0;a<8;a++){ I X=x+dx[a],Y=y+dy[a]; if(X<0||Y<0||X>=W||Y>=H)continue; long Q=(long)Y*W+X; S v=f[Q]; if(!(v==0||v==id))continue; if(hard&&o[Q])continue; uint32_t w=(a<4?10:14)*lw[l]/10; w+= (uint32_t)(o[Q]*pres*10)+hh_[Q]/4; if((pdx||pdy)&&(dx[a]!=pdx||dy[a]!=pdy)) w+=(dx[a]*pdx+dy[a]*pdy>0)?6:40; I e=l*N+Q; uint32_t nd=d+w; if(seen[e]!=sg||nd<dist[e]){ seen[e]=sg; dist[e]=nd; prev[e]=c; push(nd+HEU(e),e);} }
      if(L>1){ S v=fixv[q]; if((v==0||v==id)&&!(hard&&occv[q])){ uint32_t w=viac+(uint32_t)(occv[q]*pres*40)+histv[q]; for(I m=0;m<L;m++){ if(m==l)continue; S fv=fix[k*L+m][q]; if(!(fv==0||fv==id))continue; I e=m*N+q; uint32_t nd=d+w; if(seen[e]!=sg||nd<dist[e]){ seen[e]=sg; dist[e]=nd; prev[e]=c; push(nd+HEU(e),e);} } } }
    }
    if(goal<0&&plane&&bgc>=0)goal=bgc;
    if(goal<0){ if(kk+1<ncl){kk++;continue;} ok=0;break;}
    // trace
    I m=0; for(I c=goal;c>=0;c=prev[c])m++; if(n->np+m+2>n->pcap){n->pcap=(n->np+m+2)*2; n->path=realloc(n->path,n->pcap*4);} 
    n->path[n->np++]=-1-k; I s=n->np; I i=m-1; for(I c=goal;c>=0;c=prev[c]){ n->path[s+i]=c; i--; ADD(c);} n->np+=m;
    if(plane){left=0;} else { I t=srcm[goal]; done[t]=1; for(I i2=n->ts[t];i2<n->ts[t+1];i2++)ADD(n->cells[i2]); left--; kk=lv; }
  }
  free(cs); free(done); if(!ok)n->np=0; return ok; }
// widths: per net a list of classes to try
int pf_init(I w,I h,I l,I nc,double g_,double*rc_,double rv_,double cl_,double hh,S**f,S*fv,U*planeok,int*lw_,int viac_){ W=w;H=h;L=l;NC=nc;N=(long)w*h;g=g_;rc=rc_;rv=rv_;cl=cl_;fix=f;fixv=fv;tgt=planeok;viac=viac_; for(I i=0;i<l;i++)lw[i]=lw_[i];
  static I DX[8]={1,-1,0,0,1,1,-1,-1},DY[8]={0,0,1,-1,1,-1,1,-1}; dx=DX;dy=DY; occ=malloc(sizeof(void*)*nc*l); for(I i=0;i<nc*l;i++)occ[i]=calloc(N,1); occv=calloc(N,1); hist=malloc(sizeof(void*)*l); for(I i=0;i<l;i++)hist[i]=calloc(N,2); histv=calloc(N,2); mark=calloc(N,4);
  TT=malloc(sizeof(Disc)*nc*nc);TV=malloc(sizeof(Disc)*nc);VT=malloc(sizeof(Disc)*nc); for(I a=0;a<nc;a++){for(I b=0;b<nc;b++)TT[a*nc+b]=mk(rc[a]+rc[b]+cl);TV[a]=mk(rc[a]+rv+cl);VT[a]=mk(rv+rc[a]+cl);} VV=mk(fmax(2*rv+cl,hh));
  hcap=1<<20;hp=malloc(hcap*sizeof(HN)); dist=malloc((size_t)L*N*4);prev=malloc((size_t)L*N*4);seen=calloc((size_t)L*N,4);tg=calloc((size_t)L*N,4);srcm=malloc((size_t)L*N*4); return 0; }
int pf_run(I n_,I*id,I*plane,I*nt,I*tsall,I*cells,I*ncls,I*clss,int iters,double tmax,I*status){ nn=n_; net=calloc(nn,sizeof(Net)); I a=0; clock_t t0=clock();
  for(I i=0;i<nn;i++){Net*n=net+i;n->id=id[i];n->plane=plane[i];n->nt=nt[i];n->ts=tsall+a;n->cells=cells;a+=nt[i]+1;}
  double pres=.5; I*cl0=malloc(nn*4);{I c=0;for(I i=0;i<nn;i++){cl0[i]=c;c+=ncls[i];}} I*lvl=calloc(nn,4); I*tg0=malloc(nn*4); {I c=0;for(I i=0;i<nn;i++){tg0[i]=c;c+=nt[i];} esc=malloc((long)c*NC+1); memset(esc,-1,(long)c*NC+1); bfs=malloc(4*40000); bm=calloc((size_t)L*N,4);}
  I*ord=malloc(nn*4); for(I i=0;i<nn;i++)ord[i]=i; I stall=0,best=1<<30; I*cc=malloc(4*4096); for(int it=0;it<iters;it++){ I bad=0,re=0,un=0; for(I o_=0;o_<nn;o_++){ I i=ord[o_]; Net*n=net+i; if(it){ stamp(n,-1); int c=conflict(n,0); if(!c&&n->np){stamp(n,1);continue;} }
      re++; int ok=route(n,clss+cl0[i],ncls[i],lvl[i],pres,0,tg0[i]); if(!ok){un++;n->np=0;} stamp(n,1);} 
    long tot=0; for(I i=0;i<nn;i++){ Net*n=net+i; if(!n->np){status[i]=2;continue;} stamp(n,-1); int c=conflict(n,it?12:4); stamp(n,1); status[i]=c?1:0; if(c){bad++;tot+=c; if(it>14&&(it%6)==0&&lvl[i]+1<ncls[i])lvl[i]++;} }
    fprintf(stderr,"iteration %d rerouted %d unroutable %d in conflict %d (%ld cells) pres %.1f %.0fs\n",it,re,un,bad,tot,pres,(double)(clock()-t0)/CLOCKS_PER_SEC); if(!bad)break; pres=pres*1.5; if(pres>400)pres=400;
    if(bad<best){best=bad;stall=0;}else stall++;
    if(stall>=2&&bad<=14&&it+4<iters){ /* stuck: take up everything around the trouble spots and lay it again, troubled nets first */
      I nc=0; char*fl=calloc(nn,1); for(I i=0;i<nn;i++)if(status[i]==1){ Net*n=net+i; fl[i]=2; stamp(n,-1); I k=0; for(I j=0;j<n->np&&nc<4096;j++){I p=n->path[j]; if(p<0){k=-1-p;continue;} if(occ[k*L+p/N][p%N]||((isvia(n,j)||PEND(j))&&occv[p%N]))cc[nc++]=p%N;} stamp(n,1);} 
      I rad=40+20*(it%4); for(I i=0;i<nn;i++)if(!fl[i]&&net[i].np){ Net*n=net+i; for(I j=0;j<n->np&&!fl[i];j+=3){I p=n->path[j]; if(p<0)continue; I x=(p%N)%W,y=(p%N)/W; for(I q=0;q<nc;q+=2)if(abs(x-cc[q]%W)<rad&&abs(y-cc[q]/W)<rad){fl[i]=1;break;}}}
      I m=0,nf=0; for(int f=2;f>=0;f--)for(I i=0;i<nn;i++)if(fl[i]==f){ord[m++]=i; if(f){nf++; stamp(net+i,-1); net[i].np=0;}} free(fl); pres=1.5; stall=0; best=1<<30; fprintf(stderr,"  taking up %d nets around the trouble spots\n",nf); } if((double)(clock()-t0)/CLOCKS_PER_SEC>tmax)break; }
  return 0; }
I pf_len(I i){return net[i].np;} I pf_cls(I i){return net[i].wcls;} void pf_get(I i,I*o){memcpy(o,net[i].path,net[i].np*4);} 
