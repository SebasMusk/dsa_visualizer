"""El trazador de C++: programas raros a propósito y errores típicos de concurso.

Si encuentras un programa que se rompe al dibujarlo, añádelo aquí.
"""
import platform
import random
import sys
import unittest

from cpp import ErrorDeCompilacion, Motor, falta, motor
from cpp.sistema import dice
from traza import NoCompila, trazar

H = '#include <bits/stdc++.h>\nusing namespace std;\n'
BIEN = {}
# Punteros que se han quedado señalando a donde ya hay otra cosa. El programa no los usa, así que mirarlos no puede romperlo
BIEN['nodo borrado y reusado'] = (H + 'struct N{ int v; N* sig; string s; };\nint main(){\n N* l=new N{1,nullptr,"a"};\n delete l;\n long long* a=new long long[6];\n for(int i=0;i<6;i++) a[i]=1000*i+1;\n cout<<a[1];\n}', '', '1001')
BIEN['list suelta reusada'] = (H + 'int main(){\n list<int>* l=new list<int>;\n l->push_back(3);\n delete l;\n long long* a=new long long[3];\n a[0]=1; a[1]=2; a[2]=3;\n cout<<a[1];\n}', '', '2')
BIEN['malloc de una clase sin construir'] = (H + 'struct P{ int x; vector<int> v; list<int> l; };\nint main(){\n P* p=(P*)malloc(sizeof(P));\n p->x=3;\n cout<<p->x;\n new (p) P();\n p->v.push_back(3);\n cout<<p->v[0];\n}', '', '33')
BIEN['reinterpret'] = (H + 'int main(){\n long long x[4]={1,2,3,4};\n list<int>* p=(list<int>*)x;\n string* s=(string*)x;\n map<int,int>* m=(map<int,int>*)x;\n int y=2;\n cout<<y;\n}', '', '2')
BIEN['puntero a un list local que ya no está'] = (H + 'list<int>* f(){ list<int> v{1,2,3}; list<int>* p=&v; return p; }\nint g(int n){ long long b[20]; for(int i=0;i<20;i++) b[i]=i+n; return b[3]; }\nint main(){\n list<int>* p=f();\n cout<<g(5);\n int x=g(7);\n cout<<x;\n}', '', '810')
BIEN['bits/extc++.h'] = ('#include <bits/extc++.h>\nusing namespace std;\nusing namespace __gnu_pbds;\nint main(){ tree<int,null_type,less<int>,rb_tree_tag,tree_order_statistics_node_update> t; t.insert(3); t.insert(5); cout<<t.order_of_key(5)<<*t.find_by_order(0); gp_hash_table<int,int> h; h[3]=4; cout<<h[3]; }','','134')
BIEN['M_PI'] = ('#include <cmath>\n#include <cstdio>\nint main(){ printf("%.3f", 2 * M_PI); }','','6.283')
BIEN['cabeceras de otros sistemas'] = ('#include <iostream>\n#include <malloc.h>\n#include <conio.h>\n#include <windows.h>\n#include <immintrin.h>\nusing namespace std;\nint main(){ int* p=(int*)malloc(8); p[1]=7; cout<<p[1]; free(p); }','','7')
if platform.machine().lower() in ("x86_64", "amd64") and int(dice("clang", "-dumpversion").split(".")[0] or 0) >= 18 and sys.platform != "win32":      # con solo g++ no se pueden dibujar
    BIEN['#pragma GCC target'] = ('#pragma GCC target("avx2,bmi2,popcnt,tune=native")\n#include <bits/stdc++.h>\n#include <immintrin.h>\nusing namespace std;\nint main(){ int n; cin>>n; cout<<_mm_popcnt_u32(n); }','7','3')
BIEN['define int ll'] = (H + '#define int long long\nsigned main(){ int n; cin>>n; int s=0; for(int i=1;i<=n;i++) s+=i; cout<<s<<endl; return 0; }','5','15')
BIEN['macros first second'] = (H + '#define f first\n#define s second\n#define pb push_back\n#define all(x) x.begin(),x.end()\nint main(){ vector<pair<int,int>> v; v.pb({2,1}); v.pb({1,3}); sort(all(v)); for(auto p:v) cout<<p.f<<p.s; }','','1321')
BIEN['vla'] = (H + 'int main(){ int n,m; cin>>n>>m; int a[n],g[n][m]; for(int i=0;i<n;i++){a[i]=i; for(int j=0;j<m;j++) g[i][j]=i*j;} int s=0; for(int i=0;i<n;i++) for(int j=0;j<m;j++) s+=g[i][j]+a[i]; cout<<s; }','3 4','30')
BIEN['switch con declaraciones'] = (H + 'int main(){ int q; cin>>q; int x=0; while(q--){ char c; cin>>c; switch(c){ case \'+\': x++; break; case \'-\': { int d=1; x-=d; break; } default: x*=2; } } cout<<x; }','4 + + * -','3')
BIEN['goto y do while'] = (H + 'int main(){ int i=0; otra: i++; if(i<3) goto otra; do i--; while(i>0); cout<<i; }','','0')
BIEN['ternarios y comas'] = (H + 'int f(int x){ return x<2?1:f(x-1)+f(x-2); } int main(){ int a=1,b=2; a++,b++; for(int i=0,j=5;i<j;i++,j--) a+=i,b+=j; cout<<f(6)<<" "<<a<<" "<<b; }','','13 5 15')
BIEN['lambda recursiva auto'] = (H + 'int main(){ auto f=[&](auto&& self,int n)->int{ if(n<=1) return 1; return n*self(self,n-1); }; cout<<f(f,5); }','','120')
BIEN['function con captura ='] = (H + 'int main(){ int k=3; function<int(int)> g=[=](int x){ int y=x*k; return y; }; cout<<g(4); }','','12')
BIEN['y_combinator'] = (H + 'template<class F> struct y_combinator_result{ F f; template<class... A> decltype(auto) operator()(A&&... a){ return f(ref(*this),forward<A>(a)...);} }; template<class F> decltype(auto) y_combinator(F&& f){ return y_combinator_result<decay_t<F>>{forward<F>(f)}; }\nint main(){ auto f=y_combinator([&](auto self,int n)->int{ return n?n+self(n-1):0; }); cout<<f(4); }','','10')
BIEN['plantilla variádica'] = (H + 'template<class... T> void lee(T&... a){ (cin>>...>>a); } template<class T> T suma(T a){return a;} template<class T,class... R> T suma(T a,R... r){return a+suma(r...);} int main(){ int a,b,c; lee(a,b,c); cout<<suma(a,b,c); }','1 2 3','6')
BIEN['herencia y virtual'] = (H + 'struct A{ int x=1; virtual int f(){return x;} virtual ~A(){} }; struct B:A{ int y=2; int f() override {return x+y;} }; int main(){ B b; A* p=&b; cout<<p->f(); unique_ptr<A> q=make_unique<B>(); cout<<q->f(); }','','33')
BIEN['unique_ptr arbol'] = (H + 'struct N{ int v; unique_ptr<N> l,r; N(int v):v(v){} }; void ins(unique_ptr<N>& t,int v){ if(!t) t=make_unique<N>(v); else if(v<t->v) ins(t->l,v); else ins(t->r,v);} int alto(const unique_ptr<N>& t){ return t?1+max(alto(t->l),alto(t->r)):0; } int main(){ unique_ptr<N> r; for(int x:{4,2,6,1,3}) ins(r,x); cout<<alto(r); }','','3')
BIEN['nodos en array'] = (H + 'struct N{int v; N *s;}; N pool[100]; int c=0; N* nuevo(int v){ N* p=&pool[c++]; p->v=v; p->s=0; return p;} int main(){ N* h=0; for(int i=0;i<4;i++){ N* p=nuevo(i); p->s=h; h=p;} int s=0; for(N* p=h;p;p=p->s) s=s*10+p->v; cout<<s; }','','3210')
BIEN['nodo en la pila'] = (H + 'struct N{int v; N* n;}; int f(){ N a{1,nullptr}, b{2,&a}; N* p=&b; int s=0; while(p){ s+=p->v; p=p->n;} return s; } int main(){ int t=0; for(int i=0;i<3;i++) t+=f(); cout<<t; }','','9')
BIEN['puntero colgante'] = (H + 'struct N{int v; N* n;}; int main(){ N* a=new N{1,nullptr}; N* b=a; delete a; N* c=new N{5,nullptr}; cout<<c->v<<(b!=nullptr); }','','51')
BIEN['new propio (bump)'] = (H + 'static char buf[1<<20]; void* operator new(size_t s){ static size_t i=sizeof buf; return (void*)&buf[i=(i-s)&~7]; } void operator delete(void*) noexcept {} void operator delete(void*,size_t) noexcept {}\nstruct N{int v; N* n;}; int main(){ N* h=0; for(int i=0;i<3;i++) h=new N{i,h}; int s=0; while(h){s+=h->v;h=h->n;} cout<<s; }','','3')
BIEN['bitset y complex'] = (H + 'int main(){ bitset<8> b(5); b<<=1; complex<double> z(1,2); z*=z; cout<<b<<" "<<z.real(); }','','00001010 -3')
BIEN['int128 y ull'] = (H + 'typedef unsigned long long ull; int main(){ __int128 x=1; for(int i=0;i<30;i++) x*=10; ull h=0; for(char c:string("hola")) h=h*131+c; cout<<(long long)(x%1000007)<<" "<<h; }','',None)
BIEN['string y char'] = (H + 'int main(){ string s; getline(cin,s); int c[26]={0}; for(char ch:s) if(isalpha(ch)) c[tolower(ch)-\'a\']++; cout<<max_element(c,c+26)-c; }','La casa azul','0')
BIEN['vector<bool>'] = (H + 'int main(){ int n=30; vector<bool> p(n+1,true); p[0]=p[1]=false; for(int i=2;i*i<=n;i++) if(p[i]) for(int j=i*i;j<=n;j+=i) p[j]=false; int c=0; for(int i=0;i<=n;i++) c+=p[i]; cout<<c; }','','10')
BIEN['set multiset it'] = (H + 'int main(){ multiset<int> s{3,1,3}; s.erase(s.find(3)); auto it=s.lower_bound(2); cout<<*it<<s.size(); map<string,vector<int>> m; m["a"].push_back(1); cout<<m["a"].size(); }','','321')
BIEN['iteradores de todas clases'] = (H + 'int main(){ set<int> s{1,2,3,4,5,6}; for(auto it=s.begin();it!=s.end();) if(*it%2) it=s.erase(it); else ++it; list<int> l{3,1,2}; auto a=l.begin(), b=next(a); l.splice(l.end(),l,a); l.erase(b); forward_list<int> f{7,8}; auto c=f.before_begin(); f.erase_after(c); unordered_map<string,int> u; u["x"]=1; auto d=u.find("y"), e=u.find("x"); deque<int> q{1,2,3}; auto g=q.end(); --g; array<int,3> h{4,5,6}; auto i=find(h.begin(),h.end(),5); vector<bool> j(2); auto k=j.begin(); vector<int> v{9,8,7}; auto m=v.rbegin(); ++m; set<int>::iterator nada; vector<int>::iterator otro; istream_iterator<int> n(cin), fin; multimap<int,int> o{{1,2},{1,3}}; auto [p,r]=o.equal_range(1); string t="hola"; auto w=t.find("a"); auto x=t.begin()+1; v.push_back(1); v.clear(); v.shrink_to_fit(); cout<<s.size()<<l.front()<<(d==u.end())<<e->second<<*g<<*i<<distance(p,r)<<w<<*x; }','','32113523o')
BIEN['iteradores guardados'] = (H + 'int main(){ list<pair<int,int>> l; unordered_map<int,list<pair<int,int>>::iterator> d; for(int i=0;i<4;i++){ l.push_front({i,i*i}); d[i]=l.begin(); } l.splice(l.begin(),l,d[1]); l.erase(d[0]); d.erase(0); vector<set<int>::iterator> v; set<int> s{5,6}; for(auto it=s.begin();it!=s.end();++it) v.push_back(it); v.push_back(s.end()); cout<<l.front().second<<d[3]->second<<*v[1]; }','','196')
BIEN['punteros a casillas'] = (H + 'int a[6]={1,4,9,16,25,36}; int suma(int* a,int n){ int s=0; for(int i=0;i<n;i++) s+=a[i]; return s; } void ordena(int* i,int* f){ for(int* p=i;p<f;p++) for(int* q=p+1;q<f;q++) if(*q<*p) swap(*p,*q); } int main(){ int* p=lower_bound(a,a+6,10); int b[4]={3,1,2,0}; ordena(b,b+4); int* nada=nullptr; double* d=new double[3](); d[1]=2; pair<int,int> x{1,2}; auto* y=&x; cout<<p-a<<suma(a+2,3)<<b[0]<<b[3]<<(nada==0)<<d[1]<<y->second; }','','35003122')
BIEN['pb_ds'] = ('#include <bits/stdc++.h>\n#include <ext/pb_ds/assoc_container.hpp>\n#include <ext/pb_ds/tree_policy.hpp>\n#include <ext/pb_ds/priority_queue.hpp>\nusing namespace std;\nusing namespace __gnu_pbds;\n'
    'template<class T> using Set = tree<T, null_type, less<T>, rb_tree_tag, tree_order_statistics_node_update>;\ntypedef tree<int, null_type, less_equal<int>, rb_tree_tag, tree_order_statistics_node_update> Multi;\n'
    'int main(){ Set<int> s; for(int x:{5,1,9,3}) s.insert(x); auto it=s.find_by_order(2); Multi m; for(int x:{2,2,2,7}) m.insert(x); gp_hash_table<int,int> h; h[4]+=3; '
    '__gnu_pbds::priority_queue<int> q; auto a=q.push(4); q.push(6); q.modify(a,9); cout<<*it<<s.order_of_key(9)<<m.order_of_key(7)<<m.order_of_key(2)<<h[4]<<q.top()<<(s.find_by_order(9)==s.end()); }','','5330391')
BIEN['archivos con fstream'] = (H + 'ifstream fin("vacas.in"); ofstream fout("vacas.out");\nint main(){ int n; fin>>n; string s; vector<int> v(n); for(int& x:v) fin>>x; getline(fin>>ws,s); fout<<accumulate(v.begin(),v.end(),0)<<s.size()<<"\\n"; fout.close(); }','3\n1 2 3\nhola que tal\n','612')
BIEN['archivos con freopen'] = (H + 'int main(){ freopen("vacas.in","r",stdin); freopen("vacas.out","w",stdout); ios::sync_with_stdio(false); cin.tie(nullptr); std::ifstream otro; otro.open("nada.txt"); int a,b; cin>>a>>b; cout<<a+b<<endl; FILE* f=fopen("x.txt","w"); fprintf(f,"%d",a*b); }','3 4','7 12')
BIEN['new de todas clases'] = (H + 'struct P{int x; string s="a"; ~P(){ x=0; }}; struct Vacio{}; int main(){ int n=3; int* a=new int[n]{1,2,3}; int** m=new int*[n]; for(int i=0;i<n;i++) m[i]=new int[2](); m[1][1]=5; list<int>* l=new list<int>[n]; l[2].push_back(4); P* p=new P[2]; p[1].x=7; int (*q)[4]=new int[2][4](); q[1][3]=6; string* s=new string[2]{"x","yz"}; bool* b=new bool[n](); char* c=new char[4]; strcpy(c,"abc"); int* cero=new int[0]; Vacio* e=new Vacio[5]; vector<int>* v=new vector<int>(3,8); auto u=make_unique<int[]>(4); u[2]=9; shared_ptr<int[]> w(new int[2]{1,2}); double* d=new double(2.5); int* fin=a+n; cout<<a[2]<<m[1][1]<<l[2].front()<<p[1].x<<p[0].s<<q[1][3]<<s[1]<<b[1]<<c<<(*v)[2]<<u[2]<<w[1]<<*d<<fin-a; for(int i=0;i<n;i++) delete[] m[i]; delete[] m; delete[] a; delete[] l; delete[] p; delete[] q; delete[] s; delete[] b; delete[] c; delete[] cero; delete[] e; delete v; delete d; int* otra=new int[50]; otra[0]=1; delete[] otra; }','','3547a6yz0abc8922.53')
BIEN['memoria de C'] = ('#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nstruct N { int v; struct N* s; };\nint main(void) { int n=3, i; int *a=(int*)malloc(n*sizeof(int)), *b=(int*)calloc(n,sizeof(int)); for(i=0;i<n;i++) a[i]=i; a=(int*)realloc(a,2*n*sizeof(int)); a[5]=9; struct N *p=(struct N*)malloc(sizeof(struct N)), *q=(struct N*)malloc(2*sizeof(struct N)); p->v=1; p->s=q; q[1].v=4; q[0].v=3; q[0].s=NULL; char *t=(char*)malloc(10); strcpy(t,"hola"); int *uno=(int*)malloc(sizeof(int)); *uno=2; void* nada=malloc(8); printf("%d%d%d%d%s%d",a[2],a[5],b[1],p->s->v,t,*uno); free(a); free(b); free(q); free(p); free(t); free(uno); free(nada); int free=3; printf("%d",free); return 0; }','','2903hola23')
BIEN['punteros raros'] = (H + 'struct Luego; struct T{ Luego* l=nullptr; int k=1; }; struct Luego{ int z=5; T* t; }; int doble(int x){ return 2*x; } struct S{ int a=3,b=4; }; int main(){ T t; t.l=new Luego; int (*f)(int)=doble; int S::*campo=&S::b; S s; void* v=&s; const char* nombres[]={"uno","dos"}; int x=1; int* p=&x; int** pp=&p; **pp=6; const int* const c=&x; volatile int w=2; int m[2][3]={{1,2,3},{4,5,6}}; int (*fila)[3]=m; ++fila; vector<int> z{1,2}; vector<int>* pz=&z; pz->push_back(3); auto* pf=&z.front(); reference_wrapper<int> r(x); r.get()++; int* suelto; cout<<f(2)<<s.*campo<<nombres[1]<<x<<*c<<w<<(*fila)[2]<<z.size()<<*pf<<t.l->z<<(v!=nullptr); (void)suelto; }','','44dos77263151')
BIEN['this en todas partes'] = (H + 'struct Base{ int b=1; int suma(int x){ b+=x; return b; } }; template<class T> struct Caja:Base{ vector<T> v; T total{}; static int cuantas(int k){ return k+1; } explicit Caja(int n):v(n,T(2)){ for(auto& x:v){ x+=1; total+=x; } } T mas() const { T s{}; for(const T& x:v) s+=x; return s; } int lam(){ int k=0; auto f=[&](int i){ k+=i; total+=i; return k; }; auto g=[this](int i){ total+=i; }; auto h=[k](int i){ int j=i+k; return j; }; g(1); return f(2)+h(1); } bool operator<(const Caja& o) const { return total<o.total; } ~Caja(){ int adios=1; (void)adios; } }; int main(){ Caja<int> c(3); vector<Caja<long long>> w; w.emplace_back(2); w.emplace_back(1); sort(w.begin(),w.end()); Caja<int>* p=new Caja<int>(1); auto q=make_unique<Caja<int>>(2); struct Dentro{ int k=0; void sube(){ k++; } } d; d.sube(); cout<<c.mas()<<c.lam()<<c.total<<c.suma(4)<<Caja<int>::cuantas(1)<<w[0].mas()<<p->mas()<<q->lam()<<Caja<int>(2).mas()<<d.k; delete p; }','','93125233361')
BIEN['optional, variant y comparadores'] = (H + 'struct P{int a; string n;}; int main(){ optional<int> o; o=4; optional<P> op=P{1,"z"}; optional<vector<int>> ov; variant<int,string,vector<int>> v=3; v="hola"; v=vector<int>{1,2}; any a=5; auto peor=[](int x,int y){ return x>y; }; priority_queue<int,vector<int>,decltype(peor)> q(peor); q.push(3); q.push(1); auto corta=[](const string& x,const string& y){ return x.size()<y.size(); }; set<string,decltype(corta)> s(corta); s.insert("hola"); s.insert("a"); map<int,int,greater<>> m{{1,2},{3,4}}; multimap<string,int> mm{{"a",1},{"a",2},{"b",3}}; unordered_multimap<int,int> um{{1,2},{1,3}}; unordered_multiset<int> us{1,1}; function<bool(int,int)> f=peor; vector<function<int(int)>> vf{[](int x){ return x+1; }}; cout<<*o<<op->n<<ov.has_value()<<get<2>(v).size()<<any_cast<int>(a)<<q.top()<<*s.begin()<<m.begin()->first<<mm.count("a")<<um.size()<<us.size()<<f(2,1)<<vf[0](1); }','','4z0251a322212')
BIEN['struct local y tuple'] = (H + 'int main(){ struct P{int a; string b;}; vector<P> v{{2,"x"},{1,"y"}}; sort(v.begin(),v.end(),[](const P& p,const P& q){return p.a<q.a;}); tuple<int,char,double> t{1,\'z\',2.5}; auto [i,c,d]=t; cout<<v[0].b<<i<<c<<d; }','','y1z2.5')
BIEN['try catch'] = (H + 'int main(){ vector<int> v(3); try { v.at(7)=1; } catch(const out_of_range& e){ int k=1; cout<<"mal"<<k; } }','','mal1')
BIEN['if else encadenado sin llaves'] = (H + 'int main(){ int x; cin>>x; if(x==1) cout<<"uno"; else if(x==2) cout<<"dos"; else if(x==3) { cout<<"tres"; } else cout<<"otro"; if(x>1) if(x>2) cout<<"!"; else cout<<"?"; }','3','tres!')
BIEN['solve con casos'] = (H + 'void solve(){ int n; cin>>n; vector<int> a(n); for(auto&x:a) cin>>x; int m=*max_element(a.begin(),a.end()); cout<<m<<"\\n"; } int main(){ ios::sync_with_stdio(0); cin.tie(0); int t; cin>>t; while(t--) solve(); }','2\n3 1 5 2\n2 9 4\n','5 9')
BIEN['constexpr y static'] = (H + 'constexpr int cuad(int x){ return x*x; } int cuenta(){ static int c=0; return ++c; } int main(){ constexpr int k=cuad(4); cuenta(); cuenta(); cout<<k<<cuenta(); }','','163')
BIEN['namespace y enum'] = (H + 'namespace geo { struct Pt{ int x,y; }; int cross(Pt a,Pt b){ return a.x*b.y-a.y*b.x; } } enum Color{ROJO,VERDE}; enum class D{A=5}; int main(){ geo::Pt p{1,2},q{3,4}; Color c=VERDE; D d=D::A; cout<<geo::cross(p,q)<<c<<(int)d; }','','-215')
BIEN['referencia y auto&'] = (H + 'int& mayor(int& a,int& b){ return a>b?a:b; } int main(){ int a=1,b=2; mayor(a,b)=7; auto& r=a; r+=3; cout<<a<<b; }','','47')
BIEN['tabulado raro'] = (H + 'int main()\n{\n\tint n = 3 ;\n\tfor( int i = 0 ; i < n ; ++ i )\n\t\tif( i % 2 == 0 )\n\t\t\tcout << i ;\n\t\telse\n\t\t\tcout << "-" ;\n\treturn 0 ;\n}','','0-2')
BIEN['comentarios traicioneros'] = (H + 'int main(){ int x=1; // for(;;) {\n /* return; } */ if(x) /* a */ x++; // b\n cout<<x; string s="}{;"; cout<<s.size(); }','','23')
BIEN['global con constructor'] = (H + 'struct G{ vector<int> v; G():v(3,7){} int s(){ int t=0; for(int x:v) t+=x; return t; } } g; int n=g.s(); int main(){ cout<<n; }','','21')
BIEN['inline asm pragma'] = ('#pragma GCC optimize("O3,unroll-loops")\n#pragma GCC target("avx2")\n'+H+'int main(){ int a[8]; iota(a,a+8,0); cout<<accumulate(a,a+8,0); }','','28')
BIEN['return con comas'] = (H + 'typedef long long ll; ll euclid(ll a, ll b, ll &x, ll &y) { if (!b) return x = 1, y = 0, a; ll d = euclid(b, a % b, y, x); return y -= a/b * x, d; } int main(){ ll x,y; cout<<euclid(30,18,x,y)<<" "<<x<<" "<<y; }','','6 -1 2')
BIEN['return con llaves'] = (H + 'pair<int,int> f(int a){ return {a,a+1}; } pair<int,int> g(int a){ return /* hola */ { a , a*2 }; } int main(){ auto [a,b]=f(3); cout<<a<<b<<g(4).second; }','','348')
BIEN['plantilla que solo se mueve'] = (H + 'template<class T> T pasa(T x){ return x; } int main(){ auto p=pasa(make_unique<int>(4)); cout<<*p; }','','4')
BIEN['macros con llaves'] = (H + '#define ADD { s+=i; }\n#define REP(i,n) for(int i=0;i<(n);i++)\n#define DBG(x) if(0) cerr<<x<<endl\nint main(){ int s=0; REP(i,5) if(i%2) ADD; REP(i,3) { DBG(i); s++; } int i=1; while(s<20) if(s>0) ADD\n cout<<s; }','','20')
BIEN['los unos de un bitset'] = (H + 'bitset<70> f(bitset<70> a){ return a<<1; } int main(){ bitset<70> b; b[3]=b[64]=1; b|=f(b); for(int i=b._Find_first();i<70;i=b._Find_next(i)) cout<<i<<" "; auto c=(b&~f(b))^bitset<70>(1); cout<<c._Find_first()<<c.count()<<bitset<70>()._Find_first(); }','','3 4 64 65 0370')
BIEN['recursión de cien mil niveles'] = (H + 'vector<int> g[200005]; int prof(int u,int p){ int m=0; for(int v:g[u]) if(v!=p) m=max(m,prof(v,u)); return m+1; } int main(){ int n=100000; for(int i=1;i<n;i++){ g[i].push_back(i+1); g[i+1].push_back(i);} cout<<prof(1,0); }','','100000')

M = '#include <bits/stdc++.h>\nusing namespace std;\n#define all(v) v.begin(), v.end()\n'
FALLAN = {}
FALLAN['desbordamiento'] = (H + 'int main(){\n int f=1;\n for(int i=1;i<20;i++)\n  f*=i;\n cout<<f; }',6,'Desbordamiento')
FALLAN['array global'] = (H + 'int a[5];\nint main(){\n int s=0;\n for(int i=0;i<=5;i++)\n  s+=a[i];\n cout<<s; }',7,'a[i]: i vale 5, y «a» tiene 5 (del 0 al 4)')
FALLAN['bitset'] = (H + 'int main(){\n bitset<10> b;\n int i=10;\n b[i-1]=b[i-3]^1;\n b[i]=1;\n cout<<b; }',7,'b[i]: i vale 10, y b tiene 10 (del 0 al 9)')
FALLAN['sin return'] = (H + 'int f(int x){\n if(x>0) return 1;\n}\nint main(){\n cout<<f(0); }',None,'return')
FALLAN['1<<40'] = (H + 'int main(){\n int k=40;\n long long x=1<<k;\n cout<<x; }',5,'1LL')
FALLAN['puntero nulo'] = (H + 'struct N{int v; N* n;};\nint main(){\n N* p=nullptr;\n cout<<p->v; }',6,'nulo')
FALLAN['pila vacía'] = (H + 'int main(){\n stack<int> s;\n cout<<s.top(); }',5,'s está vacía: s.top() no tiene nada que dar')
FALLAN['p[n] con new'] = (M + 'int main(){\n int n=3; int* p=new int[n];\n for(int i=0;i<=n;i++)\n  p[i]=i;\n cout<<p[1];\n}',7,'p[i]: i vale 3, y p tiene 3 (del 0 al 2)')
FALLAN['a[n] en una función con int a[]'] = (M + 'int suma(int a[],int n){\n int s=0;\n for(int i=0;i<=n;i++) s+=a[i];\n return s;\n}\nint main(){\n int v[4]={1,2,3,4};\n cout<<suma(v,4);\n}',6,'a[i]: i vale 4, y «a» tiene 4 (del 0 al 3)')
FALLAN['g[i][m] de una matriz con new'] = (M + 'int main(){\n int n=2,m=3; int** g=new int*[n];\n for(int i=0;i<n;i++) g[i]=new int[m];\n g[1][m]=0;\n cout<<g[0][0];\n}',7,'g[1][m]: m vale 3, y g[1] tiene 3 (del 0 al 2)')
FALLAN['un int a[n] que se pasa'] = (M + 'void pon(int* a,int n){\n for(int i=1;i<=n;i++) a[i]=i;\n}\nint main(){\n int n=3; int v[n];\n pon(v,n);\n cout<<v[1];\n}',5,'a[i]: i vale 3, y «a» tiene 3 (del 0 al 2)')
FALLAN['stoi'] = (H + 'int main(){\n string s="hola";\n cout<<stoi(s); }',5,'no hay ningún número')
FALLAN['assert'] = (H + 'int main(){\n int x=2;\n assert(x==3); }',5,'assert')
FALLAN['at()'] = (H + 'int main(){\n vector<int> v(2);\n cout<<v.at(5); }',5,'rango')
FALLAN['división'] = (H + 'int main(){\n int a=5,b=0;\n cout<<a%b; }',5,'cero')
FALLAN['imprime sin fin'] = (H + 'int main(){\n while(true)\n  cout<<"x"; }',(4,5),None)      # el bucle, o si no se sabe cuál es, donde escribe
FALLAN['begin de un set vacío'] = (M + 'int main(){\n set<int> v;\n cout<<*v.begin();\n}',6,'v está vacío: en v.begin() no hay nada')
FALLAN['rbegin de un multiset vacío'] = (M + 'int main(){\n multiset<long long> v;\n cout<<*v.rbegin();\n}',6,'v está vacío: en v.rbegin() no hay nada')
FALLAN['find que no está'] = (M + 'int main(){\n map<string,int> m{{"a",1}};\n auto it=m.find("b");\n cout<<it->second;\n}',7,'la búsqueda no ha encontrado nada')
FALLAN['find en un unordered_set'] = (M + 'int main(){\n unordered_set<int> s{1};\n cout<<*s.find(2);\n}',6,'la búsqueda no ha encontrado nada')
FALLAN['lower_bound de un set'] = (M + 'int main(){\n set<pair<int,int>> s{{1,2}};\n auto it=s.lower_bound({5,0});\n auto [a,b]=*it;\n cout<<a<<b;\n}',7,'la búsqueda no ha encontrado nada')
FALLAN['lower_bound de un vector'] = (M + 'int main(){\n vector<int> v{1,2};\n auto it=lower_bound(all(v),7);\n cout<<*it;\n}',7,'la búsqueda no ha encontrado nada')
FALLAN['max_element vacío'] = (M + 'int main(){\n vector<int> v;\n cout<<*max_element(v.begin(),v.end());\n}',6,'v está vacío')
FALLAN['prev(end) vacío'] = (M + 'int main(){\n set<char> v;\n cout<<*prev(v.end());\n}',6,'v está vacío: antes de v.end() no hay nada')
FALLAN['--it en el primero'] = (M + 'int main(){\n set<int> v{3,4,5};\n auto it=v.lower_bound(2);\n --it;\n cout<<*it;\n}',7,'ya está en el primero')
FALLAN['erase de lo que no está'] = (M + 'int main(){\n multiset<int> v{1};\n v.erase(v.find(3));\n cout<<v.size();\n}',6,'erase() de algo que no está')
FALLAN['un iterador ya borrado'] = (M + 'int main(){\n set<int> v{3,4,5};\n auto it=v.find(4);\n v.erase(it);\n cout<<*it;\n}',8,None)
FALLAN['bucle en sort'] = (H + 'int main(){\n vector<int> v(50);\n for(int i=0;;) { i=0; } }',5,'no acaba')
FALLAN['recursión sin fin'] = (H + 'int f(int x){\n return f(x+1)+1; }\nint main(){\n cout<<f(0); }',4,'recursión sin fin')
FALLAN['sin inicializar'] = (H + 'int main(){\n int x;\n int y=3;\n if(y>2) y++;\n cout<<y; }',None,None)


@unittest.skipIf(falta(), falta() or "")
class Cpp(unittest.TestCase):
    def test_un_ordenador_cargado(self):
        """El reloj corre y el programa no ha podido trabajar: no es que no acabe. Aquí duerme, que es lo mismo visto desde fuera."""
        duerme = H + "int main() {\nint n;\ncin >> n;\nthis_thread::sleep_for(chrono::milliseconds(%d));\nwhile (n %% 2) %s;\ncout << n << endl;\n}\n"
        t = trazar("cpp", duerme % (600, "n++"), "7\n", limite=.3)
        self.assertEqual((t["salida"], t["error"]), ("8\n", None))
        t = trazar("cpp", duerme % (600, "n += 2"), "7\n", limite=.3)
        self.assertEqual(t["error"]["tipo"], "timeout")

    def test_lo_que_devuelve_un_puntero_const(self):
        t = trazar("cpp", H + "const char* que(int x) { return x ? \"uno\" : \"otro\"; }\nconst int* sig(const int* p) { return p + 1; }\nint main() {\n int a[2] = {3, 8};\n cout << que(1) << *sig(a);\n}\n")
        self.assertEqual((t["salida"], [p["llamada"]["texto"] for p in t["pasos"] if p.get("llamada", {}).get("tipo") == "sale"]), ("uno8", ["que(x=1) → uno", "sig(p) → 8"]))

    def test_las_static_de_una_clase(self):
        """También las private, y sin dejar a ciegas a quien las usa. Las de una plantilla son varias, y no se enseñan."""
        t = trazar("cpp", H + "class C {\n static int cuantos;\n inline static vector<int> todos;\npublic:\n C() { cuantos++; todos.push_back(cuantos); }\n static int hay() { return cuantos + todos.size(); }\n};\n"
                              "int C::cuantos = 0;\nint main() {\n C a, b;\n cout << C::hay();\n}\n")
        self.assertEqual((t["salida"], t["error"], t.get("a_ciegas")), ("4", None, None))
        cambian = [p["cambia"] for p in t["pasos"] if "cambia" in p]
        self.assertEqual([c["cuantos"] for c in cambian if "cuantos" in c], [0, 1, 2])
        self.assertEqual([c["todos"] for c in cambian if "todos" in c], [[], [1], [1, 2]])
        t = trazar("cpp", H + "template <class T> struct L {\n static int n;\n L() { n++; }\n};\ntemplate <class T> int L<T>::n = 0;\nint main() {\n L<int> a, b;\n L<char> c;\n cout << L<int>::n;\n}\n")
        self.assertEqual((t["salida"], t["error"], t.get("a_ciegas")), ("2", None, None))

    def test_lo_que_captura_una_lambda(self):
        """[&]: dentro se ve cómo cambia lo de la función en la que está. [=]: su copia, y fuera sigue igual. [k = 0]: lo que estrena."""
        def cambios(captura, cuerpo, antes="int cuantos = 0, otra = 7;"):
            t = trazar("cpp", H + f"struct P {{ int x, y; }};\nint main() {{\n {antes}\n auto f = {captura} {{\n  {cuerpo}\n }};\n f(3);\n f(4);\n cout << \"fin\";\n}}\n")
            self.assertIsNone(t["error"])
            en_la_linea = [{k: v for k, v in p["cambia"].items() if k != "a"} for p in t["pasos"] if p.get("tras") == 7 and "cambia" in p and p.get("nivel")]
            return [c for c in en_la_linea if c], [p.get("quita", []) for p in t["pasos"] if p.get("llamada", {}).get("tipo") == "entra"][0]

        self.assertEqual(cambios("[&](int a)", "cuantos += a;"), ([{"cuantos": 3}, {"cuantos": 7}], ["otra"]))
        self.assertEqual(cambios("[&cuantos](int a)", "cuantos += a;"), ([{"cuantos": 3}, {"cuantos": 7}], ["otra"]))
        self.assertEqual(cambios("[&](int a)", "auto g = [&] { cuantos += a; }; g();")[1], ["otra"], "lo que usa otra lambda que hay dentro")
        self.assertEqual(cambios("[&](int a)", "lo += a;", "auto [lo, hi] = pair<int, int>(1, 9);"), ([{"lo": 4}, {"lo": 8}], ["hi"]))
        self.assertEqual(cambios("[&](int a)", "p.x += a;", "P p{1, 2};"), ([{"p.x": 4}, {"p.x": 8}], []))
        self.assertEqual(cambios("[&](int a)", "veces += a;", "static int veces = 1;")[0], [{"veces": 4}, {"veces": 8}])
        self.assertEqual([c for c in cambios("[=](int a) mutable", "cuantos += a;")[0]], [{"cuantos": 3}, {"cuantos": 7}])
        self.assertEqual([c["k"] for c in cambios("[k = 1](int a) mutable", "k += a;")[0] if "k" in c], [4, 8])
        t = trazar("cpp", H + "int main() {\n int n = 5;\n auto f = [=](int a) mutable { n += a; return n; };\n f(1);\n cout << n << f(2);\n}\n")
        self.assertEqual((t["salida"], self.ultimos(t)["n"]), ("58", 5), "la de fuera no ha cambiado")

    def test_una_lista_de_objetos_que_se_construyen(self):
        """P a[3]: el primer campo del primero está donde empieza la lista, y no por eso se llama como ella."""
        for tipo in ("P a[3];", "array<P, 3> a;", "vector<P> a(3);"):
            t = trazar("cpp", H + f"struct P {{\n int x, y;\n P(int x0 = 1, int y0 = 2) : x(x0), y(y0) {{}}\n}};\nint main() {{\n {tipo}\n a[1].x = 5;\n cout << a[1].x;\n}}\n")
            self.assertEqual([p["cambia"]["a"] for p in t["pasos"] if "a" in p.get("cambia", {})], [[{"x": 1, "y": 2}] * 3, [{"x": 1, "y": 2}, {"x": 5, "y": 2}, {"x": 1, "y": 2}]], tipo)
            self.assertNotIn("a[]", t["variables"])

    def test_cpp23(self):
        """Solo se usa C++23 cuando un programa lo necesita, y si algo de antes ya no vale en C++23, se vuelve."""
        de_23 = H + "struct Matriz { int d[9]; int& operator[](int i, int j) { return d[3 * i + j]; } };\nint main() {\n Matriz m{};\n m[1, 2] = 5;\n cout << m[1, 2] << byteswap(1u);\n}\n"
        de_antes = H + "int& el_mismo(int&& x) { return x; }\nint main() {\n cout << el_mismo(7);\n}\n"
        if not motor()._pasa_a("c++23"):
            self.skipTest("este compilador no tiene C++23")
        motor()._pasa_a("c++20")
        for codigo, sale, std in ((de_23, "516777216", "c++23"), (de_antes, "7", "c++20"), (de_23, "516777216", "c++23"), (H + "int main() { cout << 1; }\n", "1", "c++23")):
            t = trazar("cpp", codigo)
            self.assertEqual((t["error"], t["salida"], motor().std), (None, sale, std))
        with self.assertRaises(NoCompila) as e:              # si tampoco vale, el error es el del principio
            trazar("cpp", H + "int main() {\n cout << views::no_existe;\n}\n")
        self.assertIn("no_existe", e.exception.mensaje)
        motor()._pasa_a("c++20")

    def test_programas_raros(self):
        """Estilos de concurso que suelen romper estas herramientas: la salida tiene que ser la de siempre."""
        for nombre, (codigo, entrada, salida) in BIEN.items():
            with self.subTest(nombre):
                t = trazar("cpp", codigo, entrada)
                self.assertIsNone(t["error"])
                if salida is not None:
                    self.assertEqual(t["salida"].split(), salida.split())

    def test_errores(self):
        """Cada error se señala en su línea y se explica en castellano."""
        for nombre, (codigo, linea, mensaje) in FALLAN.items():
            with self.subTest(nombre):
                e = trazar("cpp", codigo, "", limite=.5)["error"]
                if nombre == "sin inicializar":
                    self.assertIsNone(e)
                    continue
                self.assertIsNotNone(e)
                if linea:
                    self.assertIn(e["linea"], linea if isinstance(linea, tuple) else (linea,))
                if mensaje and ("clang" in motor().cxx or not e["mensaje"].startswith("El programa se ha parado en esta línea")):      # g++ no dice el motivo
                    self.assertIn(mensaje, e["mensaje"])

    def test_iteradores_que_estan_bien(self):
        """Mirar si un iterador está al final no cambia nada de lo que hace un programa que los usa bien."""
        t = trazar("cpp", M + """struct P { int x; P* s; };
map<int, set<int>> g;
int f(set<int>& s) { return s.empty() ? -1 : *s.begin(); }
int main() {
  set<int> v{3, 1, 2}; map<string, vector<int>> m{{"a", {1, 2}}}; unordered_map<int, int> u{{1, 2}}; multiset<char> c{'x', 'y'}; set<long double> l{1.5L}; map<char, char> mc{{'a', 'b'}};
  int a = 2 * 3, b = a * (*v.begin());
  for (auto it = v.begin(); it != v.end(); ++it) cout << *it << " ";
  for (auto it = m.begin(); it != m.end(); it++) { it->second.push_back(5); cout << it->first << it->second.size() << *it->second.begin() << " "; }
  auto it = v.find(2); *it; cout << *it << *prev(v.end()) << *next(v.begin()) << *v.rbegin() << *--v.end() << " " << *--it << " ";
  cout << *c.begin() << *l.begin() << mc.begin()->second << (*mc.find('a')).second << mc.find('a')->first << " ";
  P p{4, nullptr}; P* q = &p; q->s = q; cout << q->s->s->x << (*q).x << " ";
  g[1].insert(7); cout << *g[1].begin() << g.begin()->second.size() << *g.begin()->second.begin() << f(g[1]) << f(g[2]) << " ";
  vector<int> w{5, 3, 9}; cout << *max_element(w.begin(), w.end()) << *min_element(all(w)); sort(all(w)); auto r = lower_bound(all(w), 4); cout << *r << r - w.begin(); if (r != w.end()) *r = 8; cout << w[1] << " ";
  auto h = v.insert(9); cout << *h.first << h.second; v.erase(v.begin()); cout << *v.begin(); u.find(1)->second = 6; cout << u[1] << " ";
  for (auto i = v.begin(); i != v.end();) if (*i % 2) i = v.erase(i); else i++;
  vector<set<int>> vs(2); vs[1].insert(4); vs[1].erase(vs[1].find(4)); cout << v.size() << vs[1].size() << b;
}
""")
        self.assertIsNone(t["error"])
        self.assertNotIn("a_ciegas", t)
        self.assertEqual(t["salida"], "1 2 3 a31 23233 1 x1.5bba 44 7177-1 93518 9126 106")

    def test_punteros_que_estan_bien(self):
        """Vigilar p[i] no molesta: punteros a la mitad de un array, índices negativos que caen dentro, matrices, textos y memoria que se devuelve."""
        t = trazar("cpp", H + """int suma(const int a[], int n) { int s = 0; for (int i = 0; i < n; i++) s += a[i]; return s; }
void mezcla(int* a, int l, int r, int* t) {
  if (r - l < 2) return;
  int m = (l + r) / 2, i = l, j = m, k = l;
  mezcla(a, l, m, t); mezcla(a, m, r, t);
  while (i < m || j < r) t[k++] = j >= r || (i < m && a[i] <= a[j]) ? a[i++] : a[j++];
  for (int x = l; x < r; x++) a[x] = t[x];
}
int f(int g[][4], int i) { return g[i][3]; }
int main(int argc, char** argv) {
  int v[6] = {5, 2, 9, 1, 7, 3}, t[6];
  mezcla(v, 0, 6, t); for (int x : v) cout << x; cout << " " << suma(v, 6) << suma(v + 2, 3) << suma(v, 0) << " ";
  int g[3][4] = {}; g[2][3] = 8; cout << f(g, 2) << " ";
  int* p = new int[5]; int* q = p + 5; for (int i = 0; i < 5; i++) p[i] = i; cout << q[-1] << p[4] << (p + 1)[2] << " ";
  delete[] p; p = new int[2]{7, 8}; cout << p[1] << " ";
  vector<int> w{1, 2, 3}; int* z = w.data(); cout << z[2] << " "; const char* c = "hola"; cout << c[1] << " "; string* s = new string[2]; s[1] = "ab"; cout << s[1] << s[1][0];
}
""")
        self.assertIsNone(t["error"])
        self.assertNotIn("a_ciegas", t)
        self.assertEqual(t["salida"], "123579 27150 8 443 8 3 o aba")

    def test_sin_inicializar(self):
        t = trazar("cpp", H + "int main(){ int x; double d; int a[3]; x=1; d=2; a[1]=5; cout<<x+d+a[1]; }")
        antes = {}
        for p in t["pasos"]:
            for n, v in p.get("cambia", {}).items():
                antes.setdefault(n, v)
        self.assertEqual(antes, {"x": "¿?", "d": "¿?", "a": ["¿?"] * 3})

    def test_no_compila(self):
        for codigo, linea, mensaje in ((H + "int main(){\n int x=1\n}", 4, "falta un «;»"), (H + "int main(){\n x=1;\n}", 4, "no se ha declarado «x»")):
            with self.assertRaises(NoCompila) as c:
                trazar("cpp", codigo)
            self.assertEqual((c.exception.linea, c.exception.mensaje), (linea, mensaje))

    def test_despues_de_un_programa_a_medias(self):
        """libclang podía quejarse de uno de los siguientes, aunque estuviera bien: «templates can only be declared in namespace or class scope», sin decir dónde."""
        inst = Motor().inst                         # como lo monta el motor: en un Mac, con lo que Apple no trae
        with self.assertRaises(ErrorDeCompilacion):
            inst.analizar("int main() {\n    ci\n    vector<long long> gasta(n), tiene(n);\n")
        for otro in ("", "\n", H + "int main() { vector<int> v(3); cout << v[0]; }\n", H + "int main() { }\n"):
            inst.analizar(otro)

    def test_despues_de_un_error_grave(self):
        """Un programa desastroso (o uno de Python pegado por error) no estropea el análisis del siguiente."""
        bien = H + "int main() {\nint n = 3;\ncout << n;\n}\n"
        for malo in (bien.replace("int n = 3;", "\n".join(f"x{i} = {i};" for i in range(60))), "#include <noexiste.h>\n" + bien, bien + "/* sin cerrar", "#error no\n" + bien,
                     "\n".join(f"n{i} = int(input())\nprint(n{i})" for i in range(40))):
            with self.subTest(malo[:40]):
                self.assertRaises(NoCompila, trazar, "cpp", malo)
                self.assertEqual(trazar("cpp", bien)["salida"], "3")

    def test_mensajes(self):
        """Los errores de siempre, en su línea y en castellano; también los que saltan dentro de la librería."""
        P = "struct P { int x; };\n"
        for codigo, linea, dice in (
                ("int main() {\nint x = max(1, 2LL);\n}", 4, "mismo tipo"), ("int main() {\nvector v;\n}", 4, "vector<int>"), ("int main() {\nint f(int x) { return x; }\n}", 4, "dentro de otra"),
                ("int main() {\nstring s = \"abc\";\nif (s[0] == \"a\") s[0] = 'b';\n}", 5, "comillas simples"), ("int main() {\nint a = 1;\nif (a + 1 = 2) a = 3;\n}", 5, "=="),
                (P + "int main() {\nset<P> s;\ns.insert({1});\n}", 6, "operator<"), (P + "int main() {\nvector<P> v(3);\nsort(v.begin(), v.end());\n}", 6, "operator<"),
                (P + "int main() {\nvector<P> v(3);\nP p;\nauto it = find(v.begin(), v.end(), p);\n}", 7, "operator=="), ("int main() {\nlist<int> l;\nsort(l.begin(), l.end());\n}", 5, "l.sort()"),
                ("int main() {\nunordered_map<pair<int, int>, int> m;\nm[{1, 2}] = 3;\n}", 4, "hash"), ("int main() {\nvector<unique_ptr<int>> v;\nauto w = v;\n}", 5, "std::move")):
            with self.subTest(codigo[:60]):
                with self.assertRaises(NoCompila) as e:
                    trazar("cpp", H + codigo)
                self.assertEqual(e.exception.linea, linea)
                self.assertIn(dice, e.exception.mensaje)

    def test_a_medias(self):
        """En vivo se perdona el ; de detrás de un struct o de una lambda y un bucle aún sin cuerpo; al pulsar Ejecutar, no. El de «int x = 5», nunca."""
        codigo = H + "struct Ñu { vector<int> p;\n struct B { int x; }\n}\nint main(){ Ñu n; n.p={3,1}; n.p[0]=2;\n for (int i = 0; i < 2; i++)\n}"
        with self.assertRaises(NoCompila) as c:
            trazar("cpp", codigo)
        self.assertIn(";", c.exception.mensaje)
        self.assertIn("n.p", trazar("cpp", codigo, a_medias=True)["variables"])
        self.assertEqual(trazar("cpp", H + "int main() {\nint n = 3;\nauto f = [&](int x) {\nreturn x + n;\n}\ncout << f(2);\n}", a_medias=True)["salida"], "5")
        with self.assertRaises(NoCompila):
            trazar("cpp", H + "int main() {\nint x = 5\ncout << x;\n}", a_medias=True)

    def test_sin_main(self):
        """Mientras se escribe la clase, aún no hay main: no hay nada que dibujar, pero no es un error."""
        t = trazar("cpp", H + "struct DSU { vector<int> p; };")
        self.assertIsNone(t["error"])

    def test_lo_que_devuelve_una_lambda(self):
        """Sin -> tipo, el que tenga lo que devuelve. Lo que no se puede copiar sin más, no se toca."""
        t = trazar("cpp", H + """int main() {
vector<int> a = {3, 1, 2};
auto menor = [&](int i, int j) { return a[i] < a[j]; };
auto nombre = [&](int i) { string s = "n"; s += to_string(i); return s; };
auto copia = [&]() { vector<int> b = a; return b; };
const int K = 5;
auto fija = [&]() { return K; };
auto solo = [&](int i) { auto p = make_unique<int>(i); return p; };
auto sitio = [&](int i) -> int& { return a[i]; };
function<int(int)> fib = [&](int n) { if (n < 2) return n; return fib(n - 1) + fib(n - 2); };
sitio(0) = 7;
cout << menor(0, 1) << nombre(3) << copia().size() << fija() << *solo(4) << fib(2);
}""")
        self.assertEqual((t["error"], t["salida"]), (None, "0n33541"))
        sale = [p["llamada"]["texto"] for p in t["pasos"] if (p.get("llamada") or {}).get("tipo") == "sale"]
        self.assertEqual(sale, ["sitio(i=0)", "menor(i=0, j=1) → false", 'nombre(i=3) → "n3"', "copia() → [7,1,2]", "fija() → 5", "solo(i=4)", "fib(n=1) → 1", "fib(n=0) → 0", "fib(n=2) → 1"])

    def test_structs_en_las_llamadas(self):
        """Uno pequeño se escribe con sus valores, al recibirlo y al devolverlo; de uno grande, solo los números que lleve sueltos."""
        t = trazar("cpp", H + """struct P { long long x, y; };
struct Con { P p; int k; };
struct Grande { vector<int> v; int n; };
P resta(P a, P b) { return {a.x - b.x, a.y - b.y}; }
int k(const Con& c, int m) { return c.k + m; }
Grande crea(int n) { Grande g; g.v.assign(n, 1); g.n = n; return g; }
int mide(const Grande& g) { return g.v.size(); }
int main() {
auto suma = [](P a, P b) { return P{a.x + b.x, a.y + b.y}; };
cout << resta({5, 1}, {2, 3}).y << k({{1, 2}, 4}, 1) << mide(crea(3)) << suma({1, 2}, {3, 4}).x;
}""")
        self.assertEqual((t["error"], t["salida"]), (None, "-2534"))
        sale = [p["llamada"]["texto"] for p in t["pasos"] if (p.get("llamada") or {}).get("tipo") == "sale"]
        self.assertEqual(sale, ["resta(a={5,1}, b={2,3}) → {3,-2}", "k(c={1,2,4}, m=1) → 5", "crea(n=3)", "mide(g={…,3}) → 3", "suma(a={1,2}, b={3,4}) → {4,6}"])

    def test_declarar_sin_valor_no_es_un_paso(self):
        t = trazar("cpp", H + "int main() {\nint n;\ncin >> n;\nlong long total;\ntotal = 0;\nint a = 1, b;\nvector<int> v;\nfor (int i = 0; i < n; i++) {\nint x;\ncin >> x;\ntotal += x + a;\n}\n}", "1\n4\n")
        self.assertEqual([p["tras"] - 2 for p in t["pasos"][:-1]], [3, 5, 6, 7, 8, 10, 11])
        self.assertEqual([p["cambia"] for p in t["pasos"][:4]], [{"n": 1, "total": "¿?"}, {"total": 0}, {"a": 1, "b": "¿?"}, {"v": []}])

    def test_iteradores(self):
        """Se dice a qué elemento apunta cada uno. Si ese elemento deja de existir, el iterador también se quita de la vista."""
        t = trazar("cpp", H + 'int main(){\nvector<int> v={1,3,5,7};\nauto it=lower_bound(v.begin(),v.end(),4);\nit=v.end();\nset<int> s={1,2,9};\nauto c=s.lower_bound(5);\ns.insert(4);\ns.erase(c);\n'
                              'map<string,int> m={{"b",2},{"a",1}};\nauto k=m.find("b");\nint* p=&v[1];\nint x=k->second+*p;\n}')
        self.assertIsNone(t["error"])
        dice = {(p["tras"], n): v["@"] for p in t["pasos"] for n, v in p.get("cambia", {}).items() if isinstance(v, dict) and "@" in v}
        self.assertEqual(dice, {(5, "it"): ["v", 2], (6, "it"): ["v", None], (8, "c"): ["s", 2], (9, "c"): ["s", 3], (12, "k"): ["m", "b"], (13, "p"): ["v", 1]})
        self.assertEqual([p.get("vuelven") for p in t["pasos"] if p.get("tras") == 9], [["c"]], "al meter el 4, c no se ha movido")
        self.assertEqual([p.get("quita") for p in t["pasos"] if p.get("tras") == 10], [["c"]])
        self.assertEqual(t["variables"]["it"]["tipo"], "iter")
        t = trazar("cpp", H + 'int main(){\nlist<pair<int,string>> l;\nmap<int,list<pair<int,string>>::iterator> d;\nl.push_front({7,"b"});\nd[1]=l.begin();\nd[2]=l.end();\n}')
        self.assertEqual([p["cambia"]["d"] for p in t["pasos"] if "d" in p.get("cambia", {})][-1], {"1": '→ 7,"b"', "2": "→ end()"})

    def test_la_raiz_es_el_primero_de_la_reserva(self):
        """N reserva[9], *raiz = reserva: raiz es el primero de los nodos, y no otro nombre para la lista de todos. Con int* p = v, sí."""
        t = trazar("cpp", H + "struct N { int x; N* sig; } reserva[9], *raiz = reserva;\nint usados = 1;\nvoid mete(N* u, int x) {\nwhile (u->sig) u = u->sig;\nu->sig = &reserva[usados++];\nu->sig->x = x;\n}\nint main() {\nmete(raiz, 5);\nmete(raiz, 6);\n}")
        v, nodos = self.ultimos(t), {}
        for p in t["pasos"]:
            nodos.update(p.get("nodos", {}))
        primero = nodos[str(v["raiz"]["@"])]["c"]
        self.assertEqual((t["error"], primero["x"], nodos[str(primero["sig"]["@"])]["c"]["x"]), (None, 0, 5))

    def test_lo_que_se_hereda_de_la_libreria(self):
        """struct Rectas : multiset<Recta>: es un multiset con más cosas, y se ve lo que hay dentro. Lo que no es una estructura, como runtime_error, no estorba."""
        t = trazar("cpp", H + "struct Recta { long long k, m; bool operator<(const Recta& o) const { return k < o.k; } };\nstruct Rectas : multiset<Recta> {\nint veces = 0;\nvoid mete(long long k, long long m) { insert({k, m}); veces++; }\n};\n"
                              "template <class T> struct Menor : priority_queue<T, vector<T>, greater<T>> {};\nstruct Mal : runtime_error { using runtime_error::runtime_error; };\nstruct V : private vector<int> { void mete(int x) { push_back(x); } };\nint main() {\n"
                              "Rectas r;\nr.mete(3, 1);\nr.mete(1, 2);\nMenor<int> q;\nq.push(5);\nq.push(4);\nV v;\nv.mete(8);\nvector<V> w(1);\nw[0].mete(9);\ntry { throw Mal(\"no\"); } catch (Mal& e) { cout << e.what(); }\n}")
        v = self.ultimos(t)
        self.assertEqual((t["error"], t["salida"], v["r"], v["r.veces"], v["q"], v["v"], v["w"]), (None, "no", [{"k": 1, "m": 2}, {"k": 3, "m": 1}], 2, [4, 5], [8], [{"dentro": [9]}]))
        self.assertEqual([t["variables"][n]["tipo"] for n in ("r", "q", "v")], ["set", "heap", "list"])

    def test_un_struct_como_clave(self):
        """map<Casilla, int>: cada clave, como una pareja, [1,2], y no con el nombre de sus campos. Lo que lleve dentro no se toca."""
        t = trazar("cpp", H + "struct C { int f, c; bool operator<(const C& o) const { return tie(f, c) < tie(o.f, o.c); } };\nstruct D { string s; C c; bool operator<(const D& o) const { return s < o.s; } };\nint main() {\nmap<C, int> d;\nd[{1, 2}] = 3;\nmap<D, int> e;\ne[{\"a\\\"b\", {4, 5}}] = 6;\n}")
        v = self.ultimos(t)
        self.assertEqual((t["error"], v["d"], v["e"]), (None, {"[1,2]": 3}, {'["a\\"b",{"f":4,"c":5}]': 6}))

    def ultimos(self, t):
        """Lo último que se ha visto de cada variable."""
        v = {}
        for p in t["pasos"]:
            v.update(p.get("cambia", {}))
        return v

    def test_arrays_pedidos_con_new(self):
        """Un puntero no sabe a cuántos apunta, pero quien pidió la memoria, sí."""
        t = trazar("cpp", H + "void ordena(int* x, int n) {\nsort(x, x + n);\n}\nint main(){\nint n = 4;\nint* a = new int[n]{4, 1, 3, 2};\nint* p = a + 1;\nordena(a, n);\n"
                              "int** m = new int*[2];\nfor (int i = 0; i < 2; i++) m[i] = new int[3]();\nm[1][2] = 5;\nvector<int>* g = new vector<int>[3];\ng[1].push_back(2);\nint x = 7;\nint* q = &x;\ndelete[] a;\n}")
        self.assertIsNone(t["error"])
        v = self.ultimos(t)
        self.assertEqual((v["m"], v["g"], v["q"], v["a"]), ([[0, 0, 0], [0, 0, 5]], [[], [2], []], "→ 7", "memoria liberada"))
        self.assertEqual(t["variables"]["a"]["alias"], ["x"], "en la función es la misma lista con otro nombre")
        self.assertEqual([p["cambia"]["a"] for p in t["pasos"] if "a" in p.get("cambia", {})][:2], [[4, 1, 3, 2], [1, 2, 3, 4]])
        self.assertIn({"@": ["a", 1]}, [p["cambia"]["p"] for p in t["pasos"] if "p" in p.get("cambia", {})])
        self.assertEqual([t["variables"][n]["tipo"] for n in "amgq"], ["list", "list", "list", "iter"])

    def test_numeros_enormes(self):
        """Un long long de los grandes llega como texto, porque JavaScript no los tiene, pero se lee como un número."""
        t = trazar("cpp", H + "struct R { long long a, b; long long en(long long x) const { return a * x + b; } };\nstruct N { R r{0, LLONG_MIN}; N* s = nullptr; };\n"
                              "long long f(long long x, string s) {\nreturn x;\n}\nint main() {\nN* n = new N;\nlong long k = n->r.en(3) + 0;\nf(LLONG_MAX, \"ñañañañañañañaña\");\n}")
        self.assertIsNone(t["error"])
        dice = [p["llamada"]["texto"] for p in t["pasos"] if "llamada" in p]
        self.assertEqual(dice[1::2], ["R.en(x=3) → -9223372036854775808", 'f(x=9223372036854775807, s="ñañañaña…) → 9223372036854775807'])
        self.assertEqual([n["c"]["r"] for p in t["pasos"] for n in p.get("nodos", {}).values()], [{"a": 0, "b": "-9223372036854775808"}])

    def test_objetos(self):
        """Se ven los campos del objeto en cuyo método se está, y los de uno al que se llega por un puntero. Con el nombre que tendrá, desde el constructor."""
        t = trazar("cpp", H + "struct Pila {\nint n = 0;\nint* v;\nPila(int k) {\nv = new int[k];\n}\nvoid mete(int x) {\nv[n] = x;\nn++;\n}\n};\n"
                              "void llena(Pila* s) {\ns->mete(3);\n}\nint main(){\nPila a(2);\na.mete(1);\nPila* b = new Pila(2);\nllena(b);\nint fin = b->n;\n}")
        self.assertIsNone(t["error"])
        vistas = {k for p in t["pasos"] for k in p.get("cambia", {})}
        self.assertEqual(vistas, {"k", "x", "fin", "a.n", "a.v", "b.n", "b.v", "s.n"})      # nada de «this»
        self.assertEqual({k: v for k, v in self.ultimos(t).items() if k[-2:] in (".n", ".v")}, {"a.n": 1, "a.v": [1, "¿?"], "b.n": 1, "b.v": [3, "¿?"], "s.n": 1})
        dentro = [p["cambia"] for p in t["pasos"] if p.get("tras") == 11 and "a.n" in p.get("cambia", {})]
        self.assertEqual(dentro, [{"a.n": 1}], "n++ se ve en su línea")
        t = trazar("cpp", H + "struct F { vector<int> t; F(int n) : t(n) {} void pon(int i) { t[i] = 1; } };\nstruct G { F a, b; int s = 4; G(int n) : a(n), b(n + 1) { s = n; } };\n"
                              "int main() { F x(2), y(3); y.pon(0); G g(1); g.b.pon(1); x.pon(1); }")
        self.assertIsNone(t["error"])
        self.assertEqual({k: v for k, v in self.ultimos(t).items() if "." in k}, {"x.t": [0, 1], "y.t": [1, 0, 0], "g.a.t": [0], "g.b.t": [0, 1], "g.s": 1}, "varios construidos de una vez, cada uno con su nombre")
        self.assertEqual({k for p in t["pasos"] for k in p.get("quita", ()) if "this" in k or k[-2:] == ".t"}, set())
        t = trazar("cpp", H + "struct F { vector<int> t; F(int n) : t(n) {} void pon(int i) { t[i] = 1; } };\nstruct G { F* a; F b; G(int n) : a(new F(n)), b(n) { a->pon(0); b.pon(0); } };\nint main() { G h(1), k(2); k.a->pon(1); }")
        self.assertIsNone(t["error"])
        self.assertEqual({k: v for k, v in self.ultimos(t).items() if "." in k}, {"h.a.t": [1], "h.b.t": [1], "k.a.t": [1, 1], "k.b.t": [1, 0]}, "también si a uno se llega por un puntero")
        t = trazar("cpp", H + "class Solution {\nvector<int> memo;\npublic:\nint f(int n) {\nmemo.assign(n, 1);\nreturn memo[0];\n}\n};\nint main(){\ncout << Solution().f(2);\n}")
        self.assertEqual(self.ultimos(t)["this.memo"], [1, 1])

    def test_otros_tipos(self):
        t = trazar("cpp", H + 'int main(){\nauto peor=[](int x,int y){ return x>y; };\npriority_queue<int,vector<int>,decltype(peor)> q(peor);\nq.push(3);\nq.push(1);\noptional<int> o;\no=4;\nvariant<int,string> v=1;\nv="hola";\n'
                              'multimap<int,int> m{{1,2},{1,3},{2,4}};\nm.erase(2);\n}')
        v = self.ultimos(t)
        self.assertEqual((v["q"], v["o"], v["v"], v["m"]), ([1, 3], 4, "hola", {"1": [2, 3]}))
        self.assertEqual(t["variables"]["q"]["tipo"], "heap")

    def test_memoria_liberada(self):
        t = trazar("cpp", H + "struct N{int v; N* n;};\nint main(){\n N* a=new N{1,nullptr};\n N* b=a;\n delete a;\n int k=0;\n k++;\n cout<<k; }")
        self.assertEqual([p["cambia"]["b"] for p in t["pasos"] if "b" in p.get("cambia", {})][-1], "memoria liberada")
        self.assertTrue(any(None in p.get("nodos", {}).values() for p in t["pasos"]))

    def test_si_destroza_la_memoria(self):
        """También la de aquí, que está mezclada con la suya: lo que ya se ha visto no se pierde, y se dice en qué línea."""
        t = trazar("cpp", H + "int main(){\nint n=3;\nvector<int> v{1,2,3};\nint* p=new int[4];\np[0]=n;\nv.push_back(n);\nfill(make_reverse_iterator(p), make_reverse_iterator(p-(1<<22)), 0x41414141);\ncout<<p[0]<<v.size();\n}")
        self.assertIn(t["error"]["linea"], (9, 10))
        self.assertEqual(self.ultimos(t)["n"], 3)

    def test_textos_de_c(self):
        """char s[N] leído con s + 1, una rejilla de char con las filas y las columnas desde 1, y letras sueltas que no son ningún texto."""
        t = trazar("cpp", H + "char s[100], g[20][20], op[50];\nint main(){\nchar t[100];\nscanf(\"%s\", s + 1);\ncin >> t + 1;\nfor (int i = 1; i <= 2; i++) scanf(\"%s\", g[i] + 1);\nif (g[1][1] == '#') g[1][2] = '.';\n"
                              "op[1] = 'x';\nop[3] = 'z';\nchar u[10];\nstrcpy(u, \"abc\");\nu[1] = 0;\n}", "hola\nque\n#..\n.#.\n")
        v = self.ultimos(t)
        self.assertEqual((v["s"], v["t"], v["op"], v["u"]), ("\0hola", "\0que", "\0x\0z", "a"))
        self.assertEqual((v["g"][:3], t["variables"]["g"]["vista"]), (["\0" * 4, "\0#..", "\0.#."], "rejilla"))

    def test_bytes_que_no_son_letras(self):
        """char vis[N] y vector<char> con ceros y unos son números. Los que tienen letras, aunque alguna casilla esté a cero, siguen siendo texto."""
        t = trazar("cpp", H + "char vis[50], g[10][10], tablero[10][10];\nint main(){\nvector<char> m(4);\nm[2] = true;\nvis[1] = vis[3] = 1;\ng[1][2] = 1;\ntablero[1][1] = '#';\nint n = 4;\nstring s = \"ab\";\ns[0] = 'c';\n}")
        v = self.ultimos(t)
        self.assertEqual((v["m"], v["vis"][:4], v["g"][1][:3], v["tablero"][1][1], v["s"]), ([0, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1], "#", "cb"))
        self.assertEqual([t["variables"][n]["tipo"] for n in ("m", "vis", "g")], ["list"] * 3)

    def test_constantes(self):
        """const int N = 8 no se dibuja, pero se sabe cuánto vale. const int m = (a + b) / 2 cambia en cada vuelta: se ve, como cualquier otra."""
        t = trazar("cpp", H + "#define TAM (1 << LOG) + 5   // con un comentario\n#define fore(i, n) for (int i = 0; i < n; i++)\nconst int LOG = 4, N = 2e5 + 5;\nconstexpr long long MOD = 1'000'000'007;\nconst double PI = acos(-1.0);\nenum { K = 26, L };\nconst char MURO = '#';\n"
                              "struct T { static constexpr int A = 3; };\nint lee() { return 7; }\nconst int LEIDO = lee();\nint main(){\nconst vector<int> v{1, 3, 5, 8};\nconst int n = v.size(), x = 5;\nint lo = 0, hi = n;\nwhile (lo < hi) {\nconst int m = (lo + hi) / 2;\nconst auto y = v[m];\n"
                              "if (y < x) lo = m + 1; else hi = m;\n}\nfore(i, 2) lo += i;\n}")
        self.assertIsNone(t["error"])
        self.assertEqual(t["constantes"], {"LOG": 4, "N": 200005, "MOD": 1000000007, "K": 26, "L": 27, "MURO": "#", "A": 3, "x": 5, "TAM": 21})
        vistas = {n for p in t["pasos"] for n in p.get("cambia", {})}
        self.assertEqual(vistas, {"LEIDO", "v", "n", "lo", "hi", "m", "y", "i"})
        self.assertEqual([p["cambia"]["m"] for p in t["pasos"] if "m" in p.get("cambia", {})], [2, 1])

    def test_dos_constantes_con_el_mismo_nombre(self):
        """Cada función con su K: no se sabe de cuál se habla, así que de esa no se dice nada."""
        t = trazar("cpp", H + "int f() { const int K = 2; return K; }\nint g() { const int K = 3, J = 4; return K + J; }\nint main(){ return f() + g() - 9; }")
        self.assertEqual((t["error"], t["constantes"]), (None, {"J": 4}))

    def test_filas_que_son_mapas(self):
        """map<int, int> g[N]: si es un grafo, cada fila llega como parejas; en un trie sigue siendo {letra: nodo}."""
        t = trazar("cpp", H + "map<int,int> g[100005];\nint d[100005];\nvoid dfs(int u){\nfor (auto [v, c] : g[u]) if (!d[v]) {\nd[v] = d[u] + c;\ndfs(v);\n}\n}\nint main(){\ng[1][2] = 5;\ng[2][3] = 1;\ng[1][3] = 9;\ndfs(1);\n"
                              "vector<map<char,int>> trie(1);\nint p = 0;\nfor (char c : string(\"ab\")) {\nif (!trie[p].count(c)) {\ntrie[p][c] = trie.size();\ntrie.push_back({});\n}\np = trie[p][c];\n}\n}")
        v = self.ultimos(t)
        self.assertEqual((v["g"][1:3], t["variables"]["g"]["mapas"], t["variables"]["g"]["vista"]), ([[[2, 5], [3, 9]], [[3, 1]]], True, "grafo"))
        self.assertEqual((v["trie"], t["variables"]["trie"]["vista"]), ([{"a": 1}, {"b": 2}, {}], "trie"))

    def test_mientras_la_libreria_compara(self):
        """La cola tiene un hueco mientras push llama a cmp, y no lo ha hecho el programa: se ve como estaba. Lo que cambia una función suya, en cambio, se ve siempre."""
        t = trazar("cpp", H + "int main(){\nauto cmp = [](const string& a, const string& b) {\nreturn a.size() < b.size();\n};\npriority_queue<string, vector<string>, decltype(cmp)> q(cmp);\nfor (string s : {\"a\", \"bbb\", \"cc\"}) q.push(s);\n}")
        self.assertEqual([p["cambia"]["q"] for p in t["pasos"] if "q" in p.get("cambia", {})], [[], ["a"], ["bbb", "a"], ["bbb", "cc", "a"]])
        self.assertIn('cmp(a="a", b="bbb") → true', [p["llamada"]["texto"] for p in t["pasos"] if "llamada" in p])
        t = trazar("cpp", H + "template<class T>\nvoid ordena(vector<T>& a) {\nfor (int i = 1; i < (int)a.size(); i++)\nfor (int j = i; j > 0 && a[j - 1] > a[j]; j--)\nswap(a[j - 1], a[j]);\n}\nint main(){\nvector<int> v{3, 1, 2};\nordena<int>(v);\nvoid (*f)(vector<int>&) = ordena;\nv = {2, 1};\nf(v);\n}")
        self.assertEqual([p["cambia"]["v"] for p in t["pasos"] if "v" in p.get("cambia", {})], [[3, 1, 2], [1, 3, 2], [1, 2, 3], [2, 1], [1, 2]])

    def test_tablas_declaradas_grandes(self):
        """bool visto[20][20] para un tablero de 3 × 4: se ve lo que se usa, y todas las filas miden lo mismo. Si se usa entera, entera."""
        t = trazar("cpp", H + "bool visto[20][20];\nlong long dp[3][1000];\nint todo[17][17], a[40];\nint main(){\nvisto[2][3] = true;\ndp[2][3] = 7;\ndp[0][5] = 1;\n"
                              "for (int i = 0; i < 17; i++) for (int j = 0; j < 17; j++) todo[i][j] = i * 17 + j;\nfor (int i = 0; i < 40; i++) a[i] = i * i;\n}")
        v = self.ultimos(t)
        self.assertEqual([[len(f) for f in v[n]] for n in ("visto", "dp", "todo")], [[4] * 3, [6] * 3, [17] * 17])
        self.assertEqual((v["visto"][2][3], v["dp"][2][3], v["todo"][16][16], v["a"][39]), (True, 7, 288, 39 * 39))
        self.assertEqual({t["variables"][n]["vista"] for n in ("visto", "dp", "todo")}, {"rejilla"})

    def test_bitsets(self):
        """Se dibuja como un vector<bool>, con el bit 0 el primero, y solo lo que se usa. En un campo, una pareja o un mapa, el texto que se imprime."""
        t = trazar("cpp", H + "bitset<3001> g[3001];\nint main(){\nbitset<100001> s; s[0] = 1;\nfor (int x : {3, 1, 4}) s |= s << x;\nfor (int i = 1; i < 4; i++) g[i][i + 1] = 1;\nif (g[2][3]) g[1] |= g[2];\n"
                              "map<bitset<4>, int> *p = nullptr; (void)p;\nunordered_map<bitset<4>, int> m; m[bitset<4>(\"0101\")] = 7;\npair<int, bitset<3>> q = {1, 3};\nstruct E { bitset<3> b; int d; }; vector<E> v; v.push_back({5, 2});\ncout << s.count();\n}")
        self.assertIsNone(t["error"])
        v = self.ultimos(t)
        self.assertEqual([i for i, x in enumerate(v["s"]) if x], [0, 1, 3, 4, 5, 7, 8])
        self.assertEqual((t["variables"]["s"]["n"], len(v["s"]) < 12, t["variables"]["g"]["n"], len(v["g"]) < 6), (100001, True, 3001, True))
        self.assertEqual(([i for i, x in enumerate(v["g"][1]) if x], t["variables"]["g"]["vista"]), ([2, 3], "rejilla"))
        self.assertEqual((v["m"], v["q"], v["v"]), ({"0101": 7}, [1, "011"], [{"b": "101", "d": 2}]))

    def test_arrays_enormes(self):
        """int a[200005]: solo viaja lo que se usa, y el dibujo no cambia de tamaño."""
        t = trazar("cpp", H + "int a[200005]; long long dp[3005][3005];\nint main(){ int n; cin>>n; for(int i=1;i<=n;i++){ cin>>a[i]; dp[i][1]=a[i]; } }", "4\n5 6 7 8")
        self.assertEqual({len(p["cambia"]["a"]) for p in t["pasos"] if "a" in p.get("cambia", {})}, {5})
        self.assertEqual({(len(p["cambia"]["dp"]), len(p["cambia"]["dp"][0])) for p in t["pasos"] if "dp" in p.get("cambia", {})}, {(5, 5)})      # n = 4: posiciones 0…4
        self.assertEqual(t["variables"]["a"]["n"], 200005)


BFS_PY = """
from collections import deque
n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for i in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
dist = [-1] * (n + 1)
q = deque([1])
dist[1] = 0
while q:
    u = q.popleft()
    for v in adj[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            q.append(v)
"""
BFS_CPP = H + """
int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    vector<int> dist(n + 1, -1);
    queue<int> q;
    q.push(1);
    dist[1] = 0;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u])
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
    }
}
"""


def estados(traza, nombre):
    res = []
    for p in traza["pasos"]:
        v = p.get("cambia", {}).get(nombre)
        if v is not None and (not res or res[-1] != v):
            res.append(v)
    return res


@unittest.skipIf(falta(), falta() or "")
class CppContraPython(unittest.TestCase):
    def test_mismos_estados(self):
        """El mismo BFS en los dos lenguajes tiene que pasar por los mismos estados, en grafos al azar."""
        azar = random.Random(7)
        for _ in range(12):
            n = azar.randint(2, 8)
            aristas = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
            azar.shuffle(aristas)
            aristas = aristas[:azar.randint(1, len(aristas))]
            entrada = f"{n} {len(aristas)}\n" + "".join(f"{a} {b}\n" for a, b in aristas)
            c, p = trazar("cpp", BFS_CPP, entrada), trazar("python", BFS_PY, entrada)
            for nombre in ("adj", "dist"):
                self.assertEqual(estados(c, nombre), estados(p, nombre), (nombre, entrada))


if __name__ == "__main__":
    unittest.main()
