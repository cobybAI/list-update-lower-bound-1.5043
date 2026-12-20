/* Exact converter check for general n (used for n=6):
   1. step-cost table by bucket-Dijkstra on the explicit 3-phase move graph, compared with the closed form;
   2. full-information DP for IC^(m) = T_{n-1}^m ... T_1^m:
      min over online strategies of E[ON - I_after] - I_before - 3/2 v, for every starting online list
      (offline list = identity w.l.o.g. by relabelling). Integer arithmetic scaled by 2^(#request slots).
   usage: conv_n n m */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int n, NP;
static int *P;            /* NP x n */
static int fact[10];
static int rankp(const int *p){ int r=0; for(int i=0;i<n;i++){int c=0; for(int j=i+1;j<n;j++) if(p[j]<p[i]) c++; r+=c*fact[n-1-i];} return r; }
static int posx(const int *p,int x){ for(int i=0;i<n;i++) if(p[i]==x) return i; return -1; }
static int invd(const int *p,const int *q){ int pp[10],pq[10]; for(int i=0;i<n;i++){pp[p[i]]=i;pq[q[i]]=i;} int c=0;
  for(int a=0;a<n;a++) for(int b=0;b<n;b++) if(pp[a]<pp[b] && pq[b]<pq[a]) c++; return c; }
static void gen(int k,int *used,int *cur,int *cnt){ if(k==n){ memcpy(P+(*cnt)*n,cur,n*sizeof(int)); (*cnt)++; return; }
  for(int a=0;a<n;a++) if(!used[a]){used[a]=1;cur[k]=a;gen(k+1,used,cur,cnt);used[a]=0;} }
int main(int argc,char**argv){
  n=atoi(argv[1]); int m=atoi(argv[2]);
  fact[0]=1; for(int i=1;i<10;i++) fact[i]=fact[i-1]*i; NP=fact[n];
  P=malloc(sizeof(int)*NP*n); int used[10]={0},cur[10],cnt=0; gen(0,used,cur,&cnt);
  for(int i=0;i<NP;i++) if(rankp(P+i*n)!=i){printf("rank error\n");return 1;}
  int *INV=malloc(sizeof(int)*NP*NP);
  for(int i=0;i<NP;i++) for(int j=0;j<NP;j++) INV[i*NP+j]=invd(P+i*n,P+j*n);
  int *SW=malloc(sizeof(int)*NP*(n-1));
  for(int i=0;i<NP;i++) for(int k=0;k<n-1;k++){ int q[10]; memcpy(q,P+i*n,n*sizeof(int)); int t=q[k];q[k]=q[k+1];q[k+1]=t; SW[i*(n-1)+k]=rankp(q);}
  /* step cost */
  int *C=malloc(sizeof(int)*n*NP*NP); long mism=0;
  int V=3*NP; int *dist=malloc(sizeof(int)*V); int maxd=200; int **bk=malloc(sizeof(int*)*maxd); int *bn=calloc(maxd,sizeof(int));
  for(int d=0;d<maxd;d++) bk[d]=malloc(sizeof(int)*V*12);
  for(int x=0;x<n;x++) for(int s=0;s<NP;s++){
    for(int v=0;v<V;v++) dist[v]=1<<29; memset(bn,0,sizeof(int)*maxd);
    dist[s]=0; bk[0][bn[0]++]=s;
    for(int d=0;d<maxd;d++){ for(int ii=0;ii<bn[d];ii++){ int u=bk[d][ii]; if(dist[u]!=d) continue; int ph=u/NP, pu=u%NP;
        #define RELAX(vv,cc) { int _v=(vv),_c=(cc); if(_c<dist[_v]){dist[_v]=_c; bk[_c][bn[_c]++]=_v;} }
        if(ph==0||ph==2) for(int k=0;k<n-1;k++) RELAX(ph*NP+SW[pu*(n-1)+k], d+1);
        if(ph==0) RELAX(NP+pu, d+posx(P+pu*n,x));
        if(ph==1){ int k=posx(P+pu*n,x); for(int t=0;t<=k;t++){ int q[10],r=0; for(int i=0;i<n;i++) if(i!=k) q[r++]=P[pu*n+i];
              int w[10]; for(int i=0,j=0;i<n;i++){ if(i==t) w[i]=x; else w[i]=q[j++]; } RELAX(2*NP+rankp(w), d); } }
    } }
    for(int t=0;t<NP;t++){ int c=dist[2*NP+t]; C[(x*NP+s)*NP+t]=c;
      const int *p=P+s*n,*q=P+t*n; int k=posx(p,x), qx=posx(q,x), bad=0; for(int i=0;i<k;i++) if(posx(q,p[i])>qx) bad++;
      if(c!=k+INV[s*NP+t]-bad) mism++; }
  }
  printf("n=%d: step-cost Dijkstra vs closed form: %ld mismatches over %ld triples\n", n, mism, (long)n*NP*NP);
  /* converter DP */
  int pcs[200],L=0; for(int k=n-1;k>=1;k--) for(int r=0;r<m;r++) for(int j=0;j<k;j++) pcs[L++]=j;
  int64_t S=(int64_t)1<<L;
  int64_t *G=malloc(sizeof(int64_t)*NP*NP), *NG=malloc(sizeof(int64_t)*NP*NP), *t1=malloc(sizeof(int64_t)*NP), *t2=malloc(sizeof(int64_t)*NP), *tot=malloc(sizeof(int64_t)*NP);
  for(int t=0;t<NP;t++) for(int s=0;s<NP;s++) G[t*NP+s]=-(int64_t)INV[s*NP+t]*S;
  int *front=malloc(sizeof(int)*NP*n);
  for(int t=0;t<NP;t++) for(int j=0;j<n;j++){ int q[10],r=1; q[0]=P[t*n+j]; for(int i=0;i<n;i++) if(i!=j) q[r++]=P[t*n+i]; front[t*n+j]=rankp(q); }
  int exact=1;
  for(int ip=L-1;ip>=0;ip--){ int j=pcs[ip];
    for(int t=0;t<NP;t++){ int x=P[t*n+j]; const int *Cx=C+(size_t)x*NP*NP; const int64_t *Gf=G+(size_t)front[t*n+j]*NP;
      for(int s=0;s<NP;s++){ int64_t b=INT64_MAX; const int *row=Cx+(size_t)s*NP; for(int u=0;u<NP;u++){ int64_t c=Gf[u]+S*row[u]; if(c<b) b=c;} t1[s]=b; }
      for(int s=0;s<NP;s++){ int64_t b=INT64_MAX; const int *row=Cx+(size_t)s*NP; for(int u=0;u<NP;u++){ int64_t c=t1[u]+S*row[u]; if(c<b) b=c;} t2[s]=b; }
      for(int s=0;s<NP;s++){ int64_t z=G[t*NP+s]+t2[s]; if(z%2) exact=0; tot[s]=z/2; }
      for(int s=0;s<NP;s++){ int64_t b=INT64_MAX; const int *row=Cx+(size_t)s*NP; for(int u=0;u<NP;u++){ int64_t c=tot[u]+S*row[u]; if(c<b) b=c;} NG[t*NP+s]=b; }
    }
    int64_t *tmp=G; G=NG; NG=tmp; }
  long v=0; for(int k=1;k<n;k++) v+= (long)m*k*(k-1)/2;
  int64_t worst=INT64_MAX; int ws=-1;
  for(int s=0;s<NP;s++){ int64_t sl=2*(G[0*NP+s]-(int64_t)INV[s*NP+0]*S)-3*v*S; if(sl<worst){worst=sl;ws=s;} }
  printf("n=%d m=%d v=%ld: min over %d starting lists of 2*(E[ON-I_after]-I_before)-3v = %lld/2^%d (argmin list #%d), halvings exact=%d\n", n,m,v,NP,(long long)worst,L,ws,exact);
  return 0; }
