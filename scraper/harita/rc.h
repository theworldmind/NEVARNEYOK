// ikili aralık kodlayıcı (LZMA düzeni), iki hızlı uyarlama, eğitilmiş başlangıç olasılıkları
struct Mod{vector<uint16_t> p0;vector<double> n0,n1;bool egit=true;};
struct RC{Mod&M;vector<uint16_t>a,b;vector<u8> o;uint64_t low=0;uint32_t rg=0xFFFFFFFF;u8 cache=0;uint64_t cs=1;vector<int>dk;
 RC(Mod&m):M(m){a=m.p0;b=m.p0;}
 void yeni(){for(int i:dk){a[i]=M.p0[i];b[i]=M.p0[i];M.p0[i]|=0;}for(int i:dk)isv[i]=0;dk.clear();o.clear();low=0;rg=0xFFFFFFFF;cache=0;cs=1;}
 vector<char>isv;
 void sh(){if((uint32_t)low<0xFF000000u||(low>>32)){u8 c=cache;do{o.push_back(c+(u8)(low>>32));c=0xFF;}while(--cs);cache=(u8)(low>>24);}cs++;low=(low&0x00FFFFFF)<<8;}
 // p: bitin 0 olma olasılığı (16 bit)
 void bit(int c,int v){if(isv.empty())isv.resize(a.size());if(!isv[c]){isv[c]=1;dk.push_back(c);}(v?M.n1:M.n0)[c]++;uint32_t p=((uint32_t)a[c]+b[c])>>5;p=p<32?32:p>4064?4064:p;uint32_t bd=(rg>>12)*p;if(!v){rg=bd;a[c]+=(65535-a[c])>>5;b[c]+=(65535-b[c])>>7;}else{low+=bd;rg-=bd;a[c]-=a[c]>>5;b[c]-=b[c]>>7;}while(rg<(1u<<24)){rg<<=8;sh();}}
 void duz(uint32_t v,int n){while(n--){rg>>=1;if(v>>n&1)low+=rg;while(rg<(1u<<24)){rg<<=8;sh();}}}
 void agac(int c,int n,int v){int m=1;while(n--){int t=v>>n&1;bit(c+m,t);m=m*2+t;}}
 // üstel: 32 (uzunluk ağacı) + 26*3 bağlam = 110
 void eg(int c,uint32_t v){v++;int k=31-__builtin_clz(v);agac(c,5,k);int r=k;if(k>0){int t=v>>(k-1)&1;bit(c+32+k*3,t);r=k-1;if(k>1){int u=v>>(k-2)&1;bit(c+33+k*3+t,u);r=k-2;}}if(r>0)duz(v&((1u<<r)-1),r);}
 void sg(int c,int cs2,int v){eg(c,abs(v));if(v)bit(cs2,v<0);}
 vector<u8> bit_(){for(int i=0;i<5;i++)sh();vector<u8> q(o.begin()+1,o.end());while(q.size()&&q.back()==0)q.pop_back();return q;}
};
static const int EG=128;
static void ogren(Mod&M){for(size_t i=0;i<M.p0.size();i++){double p=(M.n0[i]+.4)/(M.n0[i]+M.n1[i]+.8);M.p0[i]=(uint16_t)min(65000.,max(500.,p*65536));M.n0[i]=M.n1[i]=0;}}
static Mod yeniM(int n){Mod M;M.p0.assign(n,32768);M.n0.assign(n,0);M.n1.assign(n,0);return M;}
