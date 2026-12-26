#include <bits/stdc++.h>
using namespace std;typedef unsigned char u8;
struct D{const vector<uint16_t>&P;vector<uint16_t>a,b;vector<int>dk;const u8*f;int p,e;uint32_t cd,rg;D(const vector<uint16_t>&P):P(P),a(P),b(P){}
 u8 al(){return p<e?f[p++]:(p++,0);}void ac(const u8*F,int n){for(int i:dk)a[i]=P[i],b[i]=P[i];dk.clear();f=F;p=0;e=n;cd=0;rg=~0u;for(int i=0;i<4;i++)cd=cd<<8|al();}
 int bit(int c){dk.push_back(c);uint32_t p=((uint32_t)a[c]+b[c])>>5;p=p<32?32:p>4064?4064:p;uint32_t bd=(rg>>12)*p;int v;if(cd<bd){rg=bd;v=0;a[c]+=(65535-a[c])>>5;b[c]+=(65535-b[c])>>7;}else{cd-=bd;rg-=bd;v=1;a[c]-=a[c]>>5;b[c]-=b[c]>>7;}while(rg<(1u<<24)){rg<<=8;cd=cd<<8|al();}return v;}
 int agac(int c,int n){int m=1;for(int i=0;i<n;i++)m=m*2+bit(c+m);return m-(1<<n);}};
int main(){ifstream f("ortu.kod.0",ios::binary);vector<char>B(istreambuf_iterator<char>(f),{});ifstream g("ortu.mod",ios::binary);vector<uint16_t>M(55296);g.read((char*)M.data(),110592);const int N=100,W=20700,H=8400;vector<u8>O((size_t)W*H*4,0),T((size_t)W*H,0);
 vector<array<int,3>>L;for(size_t i=0;i<B.size();){int z[3];memcpy(z,&B[i],12);L.push_back({(int)i+12,z[2],0});i+=12+z[2];}
 #pragma omp parallel
 {D d(M);vector<u8>V(N*N);
 #pragma omp for schedule(dynamic,64)
 for(size_t q=0;q<L.size();q++){int o=L[q][0],z[2];memcpy(z,&B[o-12],8);d.ac((u8*)&B[o],L[q][1]);for(int y=0;y<N;y++)for(int x=0;x<N;x++){int i=y*N+x,w=x?V[i-1]:0,a=y?V[i-N]:0,nw=x&&y?V[i-N-1]:0,ne=y&&x<N-1?V[i-N+1]:a,ww=x>1?V[i-2]:w,nn=y>1?V[i-2*N]:a,n2=y&&x<N-2?V[i-N+2]:ne;V[i]=d.agac(((w+a*6+ne*36)*32+(nw==w)+(nw==a)*2+(ww==w)*4+(nn==a)*8+(n2==ne)*16)*8,3);}
  int c0=(z[0]*20+6240)/.8+.5,r0=(z[1]*20+2880)/.8+.5;for(int y=0;y<25;y++)for(int x=0;x<25;x++){if(r0+y<0||r0+y>=H||c0+x<0||c0+x>=W)continue;int s[8]={0};for(int j=0;j<4;j++)for(int i=0;i<4;i++)s[V[(y*4+j)*N+x*4+i]]++;size_t k=(size_t)(r0+y)*W+c0+x;O[k*4]=min(255,s[1]*16);O[k*4+1]=min(255,s[2]*16);O[k*4+2]=min(255,s[5]*16);O[k*4+3]=min(255,s[4]*16);T[k]=min(255,s[3]*16)|1;}}}
 fwrite(O.data(),1,O.size(),fopen("oran.raw","wb"));fwrite(T.data(),1,T.size(),fopen("su.raw","wb"));}
