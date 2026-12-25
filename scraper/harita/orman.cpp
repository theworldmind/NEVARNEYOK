// Ülke örtüsü: 2 km hücre, 100x100 nokta (20 m), 6 sınıf -> hücre hücre sıkıştırılmış. 0 çıplak/yapı 1 çim 2 ağaç 3 su 4 çalı 5 tarla
#include "ortak.h"
#include "rc.h"
int main(int c,char**v){ifstream f(v[1],ios::binary);vector<char>b(istreambuf_iterator<char>(f),{});int n=atoi(v[2]);const int*K=(int*)b.data();const u8*D=(u8*)b.data()+8*(size_t)n;const int N=100,CX=216*32*8;Mod M=yeniM(CX);RC r(M);long tot=0;
 for(int g=0;g<2;g++){FILE*o=g?fopen("ortu.kod","wb"):0;for(int q=0;q<n;q+=g?1:3){vector<u8>V(D+(size_t)q*N*N,D+(size_t)(q+1)*N*N),U=V;
  for(int t=0;t<2;t++){for(int y=0;y<N;y++)for(int x=0;x<N;x++){int s[6]={0},k=V[y*N+x];for(int j=max(0,y-1);j<=min(N-1,y+1);j++)for(int i=max(0,x-1);i<=min(N-1,x+1);i++)s[V[j*N+i]]++;int m=k;for(int a=0;a<6;a++)if(s[a]>s[m])m=a;U[y*N+x]=s[k]<=(k==2?1:t?2:3)?m:k;}V=U;}
  r.yeni();for(int y=0;y<N;y++)for(int x=0;x<N;x++){int i=y*N+x,w=x?V[i-1]:0,a=y?V[i-N]:0,nw=x&&y?V[i-N-1]:0,ne=y&&x<N-1?V[i-N+1]:a,ww=x>1?V[i-2]:w,nn=y>1?V[i-2*N]:a,n2=y&&x<N-2?V[i-N+2]:ne;r.agac(((w+a*6+ne*36)*32+(nw==w)+(nw==a)*2+(ww==w)*4+(nn==a)*8+(n2==ne)*16)*8,3,V[i]);}
  auto B=r.bit_();if(g){int z[3]={K[2*q],K[2*q+1],(int)B.size()};fwrite(z,4,3,o);fwrite(B.data(),1,B.size(),o);tot+=B.size();}}if(!g){ogren(M);r.a=M.p0;r.b=M.p0;}else fclose(o);}
 FILE*m=fopen("ortu.mod","wb");fwrite(M.p0.data(),2,CX,m);fclose(m);printf("{\"hucre\":%d,\"mb\":%.2f}\n",n,tot/1e6);}
