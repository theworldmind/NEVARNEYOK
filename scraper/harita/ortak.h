#include <bits/stdc++.h>
#include <zlib.h>
using namespace std;typedef unsigned char u8;typedef pair<double,double> P;typedef pair<int,int> I2;
static const double PI=M_PI;static double mzl(double l){return log(tan(PI/4+l*PI/360))*180/PI;}static const double M0=mzl(39.918);
static P dun(double la,double lo){return {(lo-32.853)*852,-(mzl(la)-M0)*852};}
static vector<u8> gun(const string&f){gzFile g=gzopen(f.c_str(),"rb");vector<u8> o;vector<u8>b(1<<20);int n;while((n=gzread(g,b.data(),b.size()))>0)o.insert(o.end(),b.begin(),b.begin()+n);gzclose(g);return o;}
static uint64_t rv(const u8*b,size_t&i){uint64_t n=0;int s=0;while(1){u8 c=b[i++];n|=(uint64_t)(c&127)<<s;s+=7;if(c<128)return n;}}
static int64_t zz(uint64_t v){return (int64_t)(v>>1)^-(int64_t)(v&1);}
template<class T>static void dp(const vector<T>&Q,int a,int b,double t,vector<char>&k){vector<I2>S{{a,b}};while(S.size()){auto[a,b]=S.back();S.pop_back();if(b-a<2)continue;double m=0;int mi=-1,dx0;(void)dx0;double dx=Q[b].first-Q[a].first,dy=Q[b].second-Q[a].second,l=hypot(dx,dy);for(int i=a+1;i<b;i++){double ex=Q[i].first-Q[a].first,ey=Q[i].second-Q[a].second,u=l<1e-9?0:(ex*dx+ey*dy)/(l*l);u=u<0?0:u>1?1:u;double d=hypot(ex-u*dx,ey-u*dy);if(d>m){m=d;mi=i;}}if(m>t){k[mi]=1;S.push_back({a,mi});S.push_back({mi,b});}}}
