#include <bits/stdc++.h>
#include <zlib.h>
#include <filesystem>
using namespace std;namespace fs=std::filesystem;typedef unsigned char u8;typedef pair<double,double> P;
static const double PI=M_PI;
struct Cell{vector<u8> r;vector<u8> p;uint32_t nr=0,np=0;};
static map<pair<int,int>,Cell> C;static mutex mx;
static vector<u8> gun(const string&f){gzFile g=gzopen(f.c_str(),"rb");vector<u8> o;u8 b[1<<16];int n;while((n=gzread(g,b,sizeof b))>0)o.insert(o.end(),b,b+n);gzclose(g);return o;}
static uint64_t rv(const u8*b,size_t&i,size_t e){uint64_t n=0;int s=0;while(i<e){u8 c=b[i++];n|=(uint64_t)(c&127)<<s;s+=7;if(c<128)break;}return n;}
static double MZ0=log(tan(PI/4+39.918*PI/360))*180/PI;
static double A(const vector<P>&Q){double a=0;for(size_t i=0,j=Q.size()-1;i<Q.size();j=i++)a+=Q[j].first*Q[i].second-Q[i].first*Q[j].second;return a/2;}
static void dp(const vector<P>&Q,int a,int b,double t,vector<char>&k){double m=0;int mi=-1;double dx=Q[b].first-Q[a].first,dy=Q[b].second-Q[a].second,l=hypot(dx,dy);for(int i=a+1;i<b;i++){double d=l<1e-9?hypot(Q[i].first-Q[a].first,Q[i].second-Q[a].second):fabs((Q[i].first-Q[a].first)*dy-(Q[i].second-Q[a].second)*dx)/l;if(d>m){m=d;mi=i;}}if(m>t){k[mi]=1;dp(Q,a,mi,t,k);dp(Q,mi,b,t,k);}}
static atomic<long> NB{0},NR{0},NP{0},NV{0};
static void put16(vector<u8>&v,unsigned x){v.push_back(x&255);v.push_back(x>>8);}
static void bina(vector<P>&Q,int h,map<pair<int,int>,Cell>&L){
  if(Q.size()>1&&Q.front()==Q.back())Q.pop_back();if(Q.size()<3)return;double a=A(Q);if(fabs(a)<.0028)return;if(a<0)reverse(Q.begin(),Q.end()),a=-a;
  // sadeleştir (1,1 m)
  int n=Q.size(),f=0;double m=0;for(int i=1;i<n;i++){double d=hypot(Q[i].first-Q[0].first,Q[i].second-Q[0].second);if(d>m){m=d;f=i;}}
  vector<P> R=Q;R.push_back(Q[0]);vector<char>k(n+1,0);k[0]=k[f]=k[n]=1;dp(R,0,f,.012,k);dp(R,f,n,.012,k);vector<P>S;for(int i=0;i<n;i++)if(k[i])S.push_back(R[i]);if(S.size()<3)return;
  double ba=1e9,bw=0,bl=0,bx=0,by=0,bt=0;for(size_t i=0;i<S.size();i++){P u=S[i],v=S[(i+1)%S.size()];double l=hypot(v.first-u.first,v.second-u.second);if(l<.02&&S.size()>4)continue;double c=(v.first-u.first)/l,s=(v.second-u.second)/l,x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(auto&p:S){double x=p.first*c+p.second*s,y=-p.first*s+p.second*c;x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y);}double q=(x1-x0)*(y1-y0);if(q<ba){ba=q;bw=x1-x0;bl=y1-y0;double X=(x0+x1)/2,Y=(y0+y1)/2;bx=X*c-Y*s;by=X*s+Y*c;bt=atan2(s,c);}}
  if(ba>1e8)return;h=max(1,min(255,h?h:8));double r=a/ba;NB++;
  bool rect=bw<1.27&&bl<1.27&&(r>.84||a<.012||(r>.74&&a<.03));
  if(rect){double sc=sqrt(r);bw*=sc;bl*=sc;if(bw<bl){swap(bw,bl);bt+=PI/2;}while(bt<0)bt+=PI;while(bt>=PI)bt-=PI;int cx=floor(bx/20),cz=floor(by/20);Cell&c=L[{cx,cz}];unsigned X=min(4095,(int)((bx-cx*20)/20*4096)),Z=min(4095,(int)((by-cz*20)/20*4096));unsigned M=0;for(int i=0;i<12;i++)M|=((X>>i&1)<<(2*i))|((Z>>i&1)<<(2*i+1));
    u8 o[7]={(u8)(M>>16),(u8)(M>>8),(u8)M,(u8)max(1,min(255,(int)round(bw*200))),(u8)max(1,min(255,(int)round(bl*200))),(u8)((int)round(bt/PI*180)%180),(u8)h};c.r.insert(c.r.end(),o,o+7);c.nr++;NR++;}
  else{double x=0,y=0;for(auto&p:S)x+=p.first,y+=p.second;x/=S.size();y/=S.size();int cx=floor(x/20),cz=floor(y/20);vector<pair<int,int>>T;auto qq=[&](P p){return make_pair((int)round((p.first-cx*20)*200)+2000,(int)round((p.second-cz*20)*200)+2000);};T.push_back(qq(S[0]));for(size_t i=1;i<S.size();i++){auto e=qq(S[i]);while(1){int dx=e.first-T.back().first,dy=e.second-T.back().second,mm=max(abs(dx),abs(dy));if(!mm)break;if(mm<=127){T.push_back(e);break;}double g=127./mm;T.push_back({T.back().first+(int)(dx*g),T.back().second+(int)(dy*g)});}}
    if(T.size()<3||T.size()>250)return;for(auto&t:T)if(t.first<0||t.second<0||t.first>65535||t.second>65535)return;Cell&c=L[{cx,cz}];c.p.push_back(T.size());c.p.push_back(h);put16(c.p,T[0].first);put16(c.p,T[0].second);for(size_t i=1;i<T.size();i++){c.p.push_back((u8)(int8_t)(T[i].first-T[i-1].first));c.p.push_back((u8)(int8_t)(T[i].second-T[i-1].second));}c.np++;NP++;NV+=T.size();}
}
static void karo(const u8*b,size_t len,int TX,int TY,map<pair<int,int>,Cell>&L){size_t i=0;while(i<len){auto k=rv(b,i,len);int w=k&7,f=k>>3;if(w==0){rv(b,i,len);continue;}if(w!=2)return;size_t l=rv(b,i,len),s=i;i+=l;if(f!=3)continue;
  vector<pair<size_t,size_t>>F;vector<int>V;int ext=4096;size_t j=s,e=s+l;while(j<e){auto k2=rv(b,j,e);int w2=k2&7,f2=k2>>3;if(w2==0){auto v=rv(b,j,e);if(f2==5)ext=v;}else if(w2==2){size_t l2=rv(b,j,e);if(f2==2)F.push_back({j,j+l2});else if(f2==4){size_t q=j;int val=0;while(q<j+l2){auto k3=rv(b,q,j+l2);if((k3&7)==0)val=rv(b,q,j+l2);else if((k3&7)==2){size_t z=rv(b,q,j+l2);q+=z;}else if((k3&7)==1)q+=8;else q+=4;}V.push_back(val);}j+=l2;}else break;}
  for(auto&fe:F){size_t q=fe.first,e2=fe.second,g0=0,g1=0;int h=0;while(q<e2){auto k3=rv(b,q,e2);if((k3&7)==0)rv(b,q,e2);else{size_t z=rv(b,q,e2);if((k3>>3)==2){size_t t=q;rv(b,t,q+z);size_t vi=rv(b,t,q+z);if(vi<V.size())h=V[vi];}else if((k3>>3)==4)g0=q,g1=q+z;q+=z;}}
    int x=0,y=0;vector<P>Q;auto bit=[&](){if(Q.size()>=3&&A(Q)!=0){bina(Q,h,L);}Q.clear();};double N=16384;bool ilk=true;
    while(g0<g1){auto c=rv(b,g0,g1);int id=c&7,n=c>>3;if(id==7){if(ilk){bit();ilk=false;}else Q.clear();continue;}if(id==1&&Q.size())Q.clear();for(int t=0;t<n&&g0<g1;t++){auto dx=rv(b,g0,g1),dy=rv(b,g0,g1);x+=(int)(dx>>1)^-(int)(dx&1);y+=(int)(dy>>1)^-(int)(dy&1);double lo=(TX+x/(double)ext)/N*360-180,mr=180*(1-2*(TY+y/(double)ext)/N);Q.push_back({(lo-32.853)*852,-(mr-MZ0)*852});}}
    if(ilk)bit();}}}
static void vi(vector<u8>&o,uint32_t v){while(v>127){o.push_back(v&127|128);v>>=7;}o.push_back(v);}
static map<pair<int,int>,vector<u8>> K;
int main(){vector<string>F;for(auto&d:fs::recursive_directory_iterator("/home/claude/binatum/11"))if(d.path().extension()==".bin")F.push_back(d.path());atomic<size_t>q{0};vector<thread>T;for(int t=0;t<2;t++)T.emplace_back([&]{map<pair<int,int>,Cell>L;auto dok=[&]{lock_guard<mutex>g(mx);for(auto&[k,c]:L){Cell&d=C[k];d.r.insert(d.r.end(),c.r.begin(),c.r.end());d.p.insert(d.p.end(),c.p.begin(),c.p.end());d.nr+=c.nr;d.np+=c.np;}L.clear();};size_t i;while((i=q++)<F.size()){auto d=gun(F[i]);string s=F[i];int Y=stoi(fs::path(s).stem()),X=stoi(fs::path(s).parent_path().filename());int n=d[0]|d[1]<<8;size_t o=2+6*n;for(int j=0;j<n;j++){int a=d[2+6*j],b=d[3+6*j];uint32_t l;memcpy(&l,&d[4+6*j],4);karo(&d[o],l,X*8+a,Y*8+b,L);o+=l;}if(i%8==0)dok();}dok();});for(auto&t:T)t.join();
  fprintf(stderr,"bina %ld dik %ld cokgen %ld kose %ld hucre %zu\n",(long)NB,(long)NR,(long)NP,(long)NV,C.size());
  // hücre içi: sırala, tekrarı at, sütunlara ayır
  long nr=0,np=0;for(auto&[k,c]:C){vector<array<u8,7>>R(c.nr);memcpy(R.data(),c.r.data(),c.r.size());sort(R.begin(),R.end());vector<array<u8,7>>U;for(auto&r:R){if(U.size()&&U.back()[0]==r[0]&&U.back()[1]==r[1]&&abs(U.back()[2]-r[2])<2)continue;U.push_back(r);}
    set<vector<u8>>PS;for(size_t i=0;i<c.p.size();){size_t l=6+2*(c.p[i]-1);PS.insert(vector<u8>(c.p.begin()+i,c.p.begin()+i+l));i+=l;}
    vector<u8>o;vi(o,U.size());vi(o,PS.size());uint32_t pr=0;for(auto&r:U){uint32_t m=r[0]<<16|r[1]<<8|r[2];vi(o,m-pr);pr=m;}for(int s:{3,4,5,6})for(auto&r:U)o.push_back(r[s]);for(auto&p:PS)o.insert(o.end(),p.begin(),p.end());nr+=U.size();np+=PS.size();K[k]=o;}
  fprintf(stderr,"tekil dik %ld cokgen %ld\n",nr,np);
  FILE*f=fopen("hucre.bin","wb");for(auto&[k,o]:K){int h[3]={k.first,k.second,(int)o.size()};fwrite(h,4,3,f);fwrite(o.data(),1,o.size(),f);}fclose(f);}
