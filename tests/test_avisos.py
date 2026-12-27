"""Los despistes que no dan error: que se vean, y que no se avise de lo que está bien. Cada caso es (programa, entrada, línea, algo de lo que dice);
con la línea 0, no hay nada de lo que avisar. En las soluciones del corpus tampoco sale ninguno: lo comprueba contribuir.py."""
import sys
import unittest

from cpp import falta
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"

CPP = {
    "<conio.h>": ("#include <conio.h>\nint main(){\n cout<<1;\n}", 3, "solo está en Windows"),
    "una cabecera de todas partes, y otra comentada": ("#include <malloc.h>\n//#include <conio.h>\nint main(){\n cout<<1;\n}", 0, ""),
    # Los que ve el analizador
    "= en un if": ("int main(){\n int x=3;\n if(x=5) cout<<x;\n}", 5, "¿era ==?"),
    "n^2": ("int main(){\n int n;\n cin>>n;\n int s=n^2+1;\n cout<<s;\n}", 6, "en C++, ^ no es la potencia, sino el xor: n * n"),
    "un xor de verdad": ("int main(){\n int n=5;\n n=n^2;\n if(n&1) n=n^3;\n cout<<n;\n}", 0, ""),
    "while (!cin.eof())": ("int main(){\n int x,s=0;\n while(!cin.eof()){\n  cin>>x;\n  s+=x;\n }\n cout<<s;\n}", 5, "hay una vuelta de más, sin dato. Es while (cin>>x)"),
    "while (!feof(stdin))": ('int main(){\n int s=0;\n while(!feof(stdin)){\n  int x;\n  scanf("%d",&x);\n  s+=x;\n }\n cout<<s;\n}', 5, 'Es while (scanf("%d",&x) != EOF)'),
    "eof que está bien": ("int main(){\n int x,s=0;\n while(!cin.eof()){\n  cin>>x;\n  if(cin.fail()) break;\n  s+=x;\n }\n while(!cin.eof()){\n  cin>>x>>ws;\n  s+=x;\n }\n while(cin>>x) if(!cin.eof()) s++;\n cout<<s;\n}", 0, ""),
    "= en un if con más cosas": ("bool f(int x){ return x>2; }\nint main(){\n int a=1,b=2;\n if(a=0||f(b)) cout<<a;\n}", 6, "¿era ==?"),
    "= en un if de una macro": ("#define rep(i,a,b) for(int i=a;i<b;i++)\nint main(){\n int x=1;\n rep(i,0,3) if(x=i) cout<<x;\n}", 6, "¿era ==?"),
    "= adrede": ("int f(){ static int n=3; return n--; }\nint main(){\n int x;\n while(x=f()) cout<<x;\n if(x=f()) cout<<x;\n if((x=f())) cout<<x;\n}", 0, ""),
    "== suelto": ("int main(){\n int x=3;\n x==5;\n cout<<x;\n}", 5, "¿era un solo =?"),
    "sin return": ("int f(int x){\n if(x>3) return 1;\n}\nint main(){ cout<<f(5); }", 5, "sin un return"),
    "scanf con otro tipo": ('int main(){\n long long x;\n scanf("%d",&x);\n printf("%lld",x);\n}', 5, "con %lld"),
    "scanf de un double": ('int main(){\n double x;\n scanf("%f",&x);\n printf("%f",x);\n}', 5, "con %lf"),
    "scanf sin &": ('int main(){\n int x=0;\n scanf("%d",x);\n printf("%d",x);\n}', 5, "falta un &"),
    "printf con otro tipo": ('int main(){\n long long x=1;\n printf("%d",x);\n}', 5, "con %lld"),
    "formatos que dan igual": ('int main(){\n unsigned u=1; long long l=2; size_t t=3;\n printf("%d %llu %zu %u",u,l,t,1);\n}', 0, ""),
    "un long con %lld": ('int main(){\n long l=2;\n printf("%lld",l);\n}', 5 if sys.platform == "win32" else 0, "con %ld"),      # en Windows ocupa la mitad
    "; tras el for": ("int main(){\n int s=0;\n for(int i=0;i<3;i++);\n  s++;\n cout<<s;\n}", 5, "de detrás del for"),
    "; tras el if": ("int main(){\n int x=3;\n if(x>5);\n  cout<<x;\n}", 5, "de detrás del if"),
    "sangría que engaña": ("int main(){\n int x=3,y=0;\n if(x>5)\n  y=1;\n  y=2;\n cout<<y;\n}", 7, "faltan las llaves"),
    "1 << 40": ("int main(){\n long long x=1<<40;\n cout<<x;\n}", 4, "1LL << …"),
    "no cabe en un int": ("int main(){\n int x=5000000000;\n cout<<x;\n}", 4, "5000000000 no cabe en un int"),
    "decimales en un int": ("int main(){\n int x=1.5;\n cout<<x;\n}", 4, "1.5 se queda en 1"),
    "a < x < b": ("int main(){\n int x=9;\n if(3<x<5) cout<<1;\n}", 5, "a < x && x < b"),
    "x & 1 == 0": ("int main(){\n int x=3;\n if(x&1==0) cout<<1;\n}", 5, "«==» se hace antes que «&»"),
    "!a == b": ("int main(){\n int a=3,b=2;\n if(!a==b) cout<<1;\n}", 5, "¿!(a == b), o a != b?"),
    "x != 1 || x != 2": ("int main(){\n int x=3;\n if(x!=1||x!=2) cout<<1;\n}", 5, "¿&& en lugar de ||?"),
    "x == 1 || 2": ("int main(){\n int x=5;\n if(x==1||2) cout<<1;\n}", 5, "«|| 2» es siempre verdad"),
    "a[i, j]": ("int main(){\n vector<int> a(5);\n a[1,2]=3;\n cout<<a[2];\n}", 5, "[i][j]"),
    "cin >> a, b": ("int main(){\n int a,b=0;\n cin>>a,b;\n cout<<a<<b;\n}", 5, "cin >> a >> b"),
    "sin inicializar": ("int main(){\n int s;\n for(int i=0;i<3;i++) s+=i;\n cout<<s;\n}", 5, "s se usa antes de darle un valor"),
    "sin inicializar, a veces": ("int main(){\n int s,n; cin>>n;\n if(n>3) s=1;\n cout<<s;\n}", 5, "si por aquí no se pasa, s"),
    "campo = campo": ("struct P{ int x; P(int x){ x=x; } };\nint main(){\n P p(3);\n cout<<p.x;\n}", 3, "¿falta un this->?"),
    "size() >= 0": ("int main(){\n vector<int> v{1,2};\n int k=0;\n for(size_t i=v.size()-1;i>=0;i--){ k++; if(k>5) break; }\n cout<<k;\n}", 6, "nunca es negativo"),
    "2 ^ 10": ("int main(){\n int x=2^10;\n cout<<x;\n}", 4, "sino el xor"),
    "solo una vuelta": ("bool f(vector<int> v){\n for(int i=0;i<(int)v.size();i++){\n  if(v[i]==3) return true;\n  else return false;\n }\n return false;\n}\nint main(){ cout<<f({1,3}); }", 4, "más de una vuelta"),
    "falta un break": ("int main(){\n int x=1;\n switch(x){\n  case 1: cout<<1;\n  case 2: cout<<2; break;\n }\n}", 7, "le falta un break"),
    "detrás de un return": ("int f(int x){\n return x;\n cout<<3;\n}\nint main(){ cout<<f(1); }", 5, "no se llega nunca"),
    "if (2 > 3)": ("int main(){\n int x=1;\n if(x>0&&2>3) x=2;\n cout<<x;\n}", 5, "no se entra nunca"),
    "un trozo quitado adrede": ("const bool DEPURA=false;\nint main(){\n int x=1;\n if(false) cout<<x;\n if(DEPURA) cout<<x;\n while(0) cout<<x;\n if(1) x=2; else x=3;\n cout<<x;\n}", 0, ""),
    "función sin paréntesis": ("void f(){ cout<<1; }\nint main(){\n f;\n}", 5, "le faltan los paréntesis"),
    # Los que hay que buscar
    "media entre enteros": ("int main(){\n int a=7,b=2;\n double x=(a+b)/b;\n cout<<x;\n}", 5, "tira los decimales antes de guardarlo"),
    "ceil(a / b)": ("int main(){\n int a=7,b=2;\n int x=ceil(a/b);\n cout<<x;\n}", 5, "antes del ceil"),
    "1/2 * b": ("int main(){\n double b=3;\n double x=1/2*b;\n cout<<x;\n}", 5, "es 0"),
    "divisiones que están bien": ("int main(){\n int a=7,b=2; double l=0,r=9;\n double x=1.0*a/b, y=(double)a/b, m=(l+r)/2; int z=a/b, c=ceil(1.0*a/b);\n cout<<x<<y<<z<<m<<c<<a/b;\n}", 0, ""),
    "cout << 'a' + i": ("int main(){\n for(int i=0;i<3;i++)\n  cout<<'a'+i;\n}", 5, "char('a'+i)"),
    "cout << toupper(c)": ("int main(){\n string s=\"abc\";\n cout<<toupper(s[0]);\n}", 5, "toupper devuelve un número"),
    "letras que están bien": ("int main(){\n string s=\"abc\"; int n=3;\n s[0]=toupper(s[0]);\n cout<<char(s[0]+1)<<n+1<<s+\"x\"<<s[1]-'0'<<char(toupper(s[1]))<<(1<<n);\n}", 0, ""),
    "while (n = 0)": ("int main(){\n int n=3;\n while(n=0) n--;\n cout<<n;\n}", 5, "¿era ==?"),
    "cout << n % 2 ? …": ("int main(){\n int n=3;\n cout<<n%2?\"impar\":\"par\";\n}", 5, "cout << (a ? b : c)"),
    "cout << a && b": ("int main(){\n bool a=true,b=false;\n cout<<a&&b;\n}", 5, "cout << (a && b)"),
    "cout << (a && b)": ("int main(){\n int n=3;\n cout<<(n>2&&n<5)<<endl;\n if(n>2&&cout<<n) cout<<max(1,(n||n>5)+1);\n}", 0, ""),
    "cout << (…) ? …": ("int main(){\n int n=3;\n cout<<(n>2)?\"sí\":\"no\";\n}", 5, "cout << (a ? b : c)"),
    "cout << (… ? …)": ("int main(){\n int n=3;\n cout<<(n%2?\"impar\":\"par\")<<max(n,n>2?1:0);\n}", 0, ""),
    "s[i] == 1": ("int main(){\n string s; cin>>s; int u=0;\n for(int i=0;i<(int)s.size();i++) if(s[i]==1) u++;\n cout<<u;\n}", 5, "la cifra 1 es '1'"),
    "c != 0 con for (char c : s)": ("int main(){\n string s; cin>>s; int u=0;\n for(char c:s) if(c!=5) u++;\n cout<<u;\n}", 5, "la cifra 5 es '5'"),
    "g[i][j] == 1 en una rejilla de letras": ("int main(){\n vector<string> g{\"10\",\"01\"};\n if(1==g[0][0]) cout<<1;\n}", 5, "la cifra 1 es '1'"),
    "letras que son números": ("int main(){\n vector<char> v(3); char w[2]={1,0}; string s=\"12\";\n v[1]=1; s[1]=0;\n if(v[1]==1&&w[0]==1&&s[1]==0&&s[0]-'0'==1&&s.size()==2) cout<<1;\n}", 0, ""),
    "a = b; b = a;": ("int main(){\n int a=1,b=2;\n a=b;\n b=a;\n cout<<a<<b;\n}", 6, "swap(a, b)"),
    "v[i] = v[j]; v[j] = v[i];": ("int main(){\n vector<int> v{1,2}; int i=0,j=1;\n if(v[i]<v[j]){ v[i]=v[j]; v[j]=v[i]; }\n cout<<v[0];\n}", 5, "swap(v[i], v[j])"),
    "cambiarlas bien": ("int main(){\n int a=1,b=2;\n int t=a; a=b; b=t;\n int c=a; a=c; a=b; b=c;\n cout<<a<<b;\n}", 0, ""),
    "d * d < n": ("int main(){\n int n; cin>>n; bool p=true;\n for(int d=2;d*d<n;d++)\n  if(n%d==0) p=false;\n cout<<p;\n}", 5, "d * d <= n"),
    "d < sqrt(n)": ("bool primo(int n){\n for(int d=2;d<sqrt(n);d++){\n  if(n%d==0) return false;\n }\n return true;\n}\nint main(){ cout<<primo(25); }", 4, "no llega a probar su raíz"),
    "d * d < n, y la raíz aparte": ("int main(){\n int n,c=2; cin>>n;\n for(int d=2;d*d<n;d++) if(n%d==0) c+=2;\n int r=sqrt(n); if(r*r==n) c++;\n for(int d=2;d*d<=n;d++) if(n%d==0) c++;\n cout<<c;\n}", 0, ""),
    "s += 5": ("int main(){\n string s;\n s+=5;\n cout<<s.size();\n}", 5, "to_string"),
    "s += n % 10": ("int main(){\n string s; int n=37;\n while(n){ s+=n%10; n/=10; }\n cout<<s.size();\n}", 5, "to_string"),
    "s += que están bien": ("int main(){\n string s; int n=37; char c='x';\n while(n){ s+=n%10+'0'; n/=10; }\n s+=c; s+=\"a\"; s+=to_string(n); s+=char(65); s+=s[0];\n cout<<s;\n}", 0, ""),
    "comparador con <=": ("bool cmp(int a,int b){\n return a<=b;\n}\nint main(){\n vector<int> v{3,1};\n sort(v.begin(),v.end(),cmp);\n cout<<v[0];\n}", 4, "un comparador lleva <"),
    "comparador lambda con >=": ("int main(){\n vector<int> v{3,1};\n sort(v.begin(),v.end(),[](int a,int b){ return a>=b; });\n cout<<v[0];\n}", 5, "un comparador lleva >"),
    "comparadores que están bien": ("bool cmp(pair<int,int> a,pair<int,int> b){\n if(a.first!=b.first) return a.first<b.first;\n return a.second>b.second;\n}\nbool menor(int a,int b){ return a<=b; }\nint main(){\n vector<pair<int,int>> v(2);\n sort(v.begin(),v.end(),cmp);\n cout<<v[0].first<<menor(1,2);\n}", 0, ""),
    "max(a, b);": ("int main(){\n int x=3,y=4;\n for(int i=0;i<3;i++) max(x,y);\n cout<<x;\n}", 5, "no se guarda en ningún sitio"),
    "unique sin erase": ("int main(){\n vector<int> v{1,1,2};\n unique(v.begin(),v.end());\n cout<<v.size();\n}", 5, "v.erase(unique(…), v.end())"),
    "v.empty();": ("int main(){\n vector<int> v{1,1,2};\n v.empty();\n cout<<v.size();\n}", 5, "clear()"),
    "los suyos y los (int) v.size()": ("struct D{ int p[5]; int find(int x){ return p[x]==x?x:p[x]=find(p[x]); } int top(){ return 1; } };\nint main(){\n D d; vector<vector<int>> c(3); int ans[3];\n for(int i=0;i<5;i++) d.p[i]=i;\n for(int i=0;i<(int)c.size();i++) ans[i]=c[i].size();\n d.find(3); d.top(); if(d.find(2)) cout<<ans[0];\n}", 0, ""),
    "/n": ('int main(){\n cout<<3<<"/n";\n}', 4, "\\n"),
    "=+": ("int main(){\n int x=1;\n x =+ 3;\n cout<<x;\n}", 5, "¿era +=?"),
    "memset con 1": ("int d[10];\nint main(){\n memset(d,1,sizeof d);\n cout<<d[0];\n}", 5, "16843009"),
    "memset con 1e9": ("const int INF=1e9; int d[10];\nint main(){\n memset(d,INF,sizeof d);\n cout<<d[0];\n}", 5, "queda 0, y no INF"),
    "memsets que están bien": ("int d[10]; bool v[5]; char c[5]; long long e[4][4]; const int INF=0x3f3f3f3f;\nint main(){\n memset(d,0,sizeof d); memset(d,-1,sizeof d); memset(d,0x3f,sizeof d); memset(d,127,sizeof d);\n memset(v,1,sizeof v); memset(v,true,sizeof v); memset(e,INF,sizeof e); memset(c,1,5);\n cout<<d[0]<<v[0]<<c[0]<<e[0][0];\n}", 0, ""),
    "= {-1}": ("int main(){\n int d[10]={-1};\n cout<<d[5];\n}", 4, "solo la primera casilla vale -1"),
    "= {1}": ("int main(){\n int d[10]={1}, e[1]={-1}, f[3]={-1,-1,-1};\n cout<<d[5]<<e[0]<<f[0];\n}", 0, ""),
    "de una lista al final de otra": ("int main(){\n vector<int> a{3,1},b{5,4};\n sort(a.begin(),a.end());\n sort(b.rbegin(), a.rend());\n cout<<a[0]<<b[0];\n}", 6, "¿b.rend()?"),
    "de una fila al final de otra": ("int main(){\n vector<vector<int>> g(2, {3,1});\n int i=0;\n sort(g[i].begin(), g[i+1].end());\n cout<<g[0][0];\n}", 6, "¿g[i].end()?"),
    "los dos cabos, de la misma": ("struct T{ vector<vector<int>> h; };\nint main(){\n vector<int> a{3,1},b{1,5}; T t; T* p=&t; t.h={{2,1}}; int i=0;\n sort(a.begin() + 1, a.end()); reverse(begin(b), end(b)); sort(p->h[i].begin(), p->h[ i ].end());\n cout<<equal(a.begin(), a.end(), b.begin(), b.end());\n vector<int> c(b.rbegin(), b.rend()); set<int> s{a.begin(), a.end()};\n merge(a.begin(), a.end(), b.begin(), b.end(), back_inserter(c));\n cout<<c[0]<<s.size()<<(a.begin()<a.end());\n}", 0, ""),
    "push_back tras a(n)": ("int main(){\n int n; cin>>n; vector<int> a(n);\n for(int i=0;i<n;i++){ int x; cin>>x; a.push_back(x); }\n for(int i=0;i<n;i++) cout<<a[i];\n}", 5, "ya empieza con n ceros"),
    "push_back que está bien": ("int main(){\n int n; cin>>n; vector<int> a(n), b; vector<int> c(n);\n for(int i=0;i<n;i++) cin>>a[i];\n for(int i=0;i<n;i++) b.push_back(a[i]);\n c[0]=1; c.push_back(3);\n for(int x:b) cout<<x;\n}", 0, ""),
    "la n de main tapa a la de fuera": ("int n;\nvoid f(){ for(int i=0;i<n;i++) cout<<i; }\nint main(){\n int n; cin>>n;\n f();\n}", 6, "que es la que usa f()"),
    "dos n que están bien": ("int n; int m=3;\nvoid f(){ for(int i=0;i<n;i++) cout<<i; }\nvoid h(int n){ cout<<n<<m; }\nint main(){\n cin>>n; int m=2;\n f(); h(m);\n}", 0, ""),
    "dos for con la misma i": ("int main(){\n int i,j,s=0;\n for(i=0;i<3;i++)\n  for(i=0;i<2;i++) s++;\n for(j=0;j<3;j++){ s++; }\n for(j=0;j<3;j++) s++;\n cout<<s;\n}", 6, "usa la misma i"),
    "for hacia el otro lado": ("int main(){\n int s=0;\n for(int i=0;i<5;i--) if(++s>9) break;\n cout<<s;\n}", 5, "¿i++?"),
    "for sin i++": ("int n=3;\nint main(){\n int s=0;\n for(int i=0;i<n;){ s+=i; if(s>100) s=0; }\n cout<<s;\n}", 6, "le falta el i++"),
    "for que van bien": ("int main(){\n vector<int> v{1,2,3}; int s=0;\n for(size_t i=v.size()-1;i<v.size();i--) s+=v[i];\n for(int i=5;i>0;i--) s++;\n for(int i=0;i<3;){ s++; i++; }\n for(int i=0,j=5;i<j;i++,j--) s++;\n for(auto it=v.begin();it!=v.end();) it++;\n cout<<s;\n}", 0, ""),
    "l + r / 2": ("int main(){\n int l=0,r=100;\n while(l<r){\n  int m=l+r/2;\n  if(m*m>=50) r=m; else l=m+1;\n }\n cout<<l;\n}", 6, "(l + r) / 2"),
    "l + (r - l) / 2": ("int main(){\n int l=0,r=100;\n while(l<r){\n  int m=l+(r-l)/2;\n  if(m*m>=50) r=m; else l=m+1;\n }\n int k=l+r/2;\n cout<<l<<k;\n}", 0, ""),
    "cout y printf sin sincronizar": ('int main(){\n ios::sync_with_stdio(false);\n int x=3;\n cout<<x;\n printf("%d",x);\n}', 7, "desordenadas"),
    "cin y printf": ('int main(){\n ios::sync_with_stdio(false); cin.tie(0);\n int x; cin>>x;\n printf("%d",x);\n}', 0, ""),
    "accumulate con 0": ("int main(){\n vector<long long> v{1,2};\n long long s=accumulate(v.begin(),v.end(),0);\n cout<<s;\n}", 5, "con 0LL"),
    "accumulate que está bien": ("int main(){\n vector<long long> v{1,2}; vector<int> w{1,2};\n long long s=accumulate(v.begin(),v.end(),0LL)+accumulate(w.begin(),w.end(),0);\n cout<<s;\n}", 0, ""),
    "if (s.find(x))": ('int main(){\n string s="hola";\n if(s.find("x")) cout<<1;\n}', 5, "string::npos"),
    "find que está bien": ('int main(){\n string s="hola"; set<int> q;\n if(s.find("x")!=string::npos) cout<<1;\n if(q.find(3)!=q.end()) cout<<2;\n}', 0, ""),
    "push_back en un for (x : v)": ("int main(){\n vector<int> v{1,2,3};\n for(int x:v) if(x==2) v.push_back(5);\n cout<<v.size();\n}", 5, "mientras se recorre"),
    "erase en un for (x : s) de un set": ("int main(){\n set<int> s{1,2,3};\n for(int x:s){\n  if(x==2) s.erase(x);\n }\n cout<<s.size();\n}", 6, "mientras se recorre"),
    "erase(it), y it++": ("int main(){\n vector<int> v{1,2,2,3};\n for(auto it=v.begin();it!=v.end();it++) if(*it==2) v.erase(it);\n cout<<v.size();\n}", 5, "it = v.erase(it)"),
    "cambiar lo que se recorre, bien": ("int main(){\n vector<int> v{1,2,3}; set<int> s{1,2};\n for(int x:v) if(x==2){ v.push_back(5); break; }\n for(int x:s) if(x<5) s.insert(x+1);\n for(int x:v) s.insert(x);\n for(auto it=s.begin();it!=s.end();) if(*it==2) it=s.erase(it); else ++it;\n for(auto it=s.begin();it!=s.end();++it) if(*it==3){ s.erase(it); break; }\n for(size_t i=0;i<v.size();i++) if(v[i]==7) v.erase(v.begin()+i);\n cout<<s.size();\n}", 0, ""),
    "string s; s[i] = c": ("int main(){\n string s; int n=3;\n for(int i=0;i<n;i++) s[i]='a';\n cout<<s;\n}", 4, "s se crea vacío"),
    "vector sin tamaño": ("int main(){\n int n; cin>>n;\n vector<int> a;\n for(int i=0;i<n;i++) cin>>a[i];\n}", 5, "con a(n)"),
    "los que sí lo tienen": ("struct S{ vector<int> t; string u; S(int n):t(n){ u.resize(n); t[0]=1; u[0]='a'; } };\nvoid lee(vector<int>& v){ v.resize(3); }\nvector<int> g[5]; vector<vector<int>> h;\nint main(){\n vector<int> a,b,c; string s,r; int n=3;\n a.resize(n); a[0]=1; lee(b); b[0]=2; c=a; c[0]=3; cin>>s; s[0]='x'; r+=\"ab\"; r[1]='c';\n g[2].push_back(1); h.assign(n,{}); h[1].push_back(2); S z(3);\n cout<<a[0]<<b[0]<<c[0]<<s<<r<<z.t[0];\n}", 0, ""),
    "ordena una copia": ("void ordena(vector<int> v){\n for(size_t i=0;i<v.size();i++) for(size_t j=0;j+1<v.size();j++) if(v[j]>v[j+1]) swap(v[j],v[j+1]);\n}\nint main(){\n vector<int> v{3,1,2};\n ordena(v);\n cout<<v[0];\n}", 3, "trabaja con una copia de v"),
    "copias que están bien": ("int t=0; vector<int> g;\nvoid ordena(vector<int>& v){ sort(v.begin(),v.end()); }\nvoid mira(vector<int> v){ sort(v.begin(),v.end()); t=v[0]; }\nvoid ve(vector<int> v){ v[0]=3; g=v; }\nvoid di(vector<int> v){ v[0]=1; cout<<v[0]; }\nvoid pasa(vector<int> v){ v[0]=1; di(v); }\nint main(){\n vector<int> v{3,1,2};\n ordena(v); mira(v); ve(v); di(v); pasa(v);\n cout<<v[0]<<t;\n}", 0, ""),
}

# Estos dependen de lo que pase al ejecutarlos: (programa, entrada, línea, algo de lo que dice)
CPP_EJECUTANDO = {
    "getline tras cin": ("int main(){\n int n; string s;\n cin>>n;\n getline(cin,s);\n cout<<n<<s;\n}", "3\nhola\n", 6, "cin.ignore()"),
    "getline en un bucle": ("int main(){\n int n; string s;\n cin>>n;\n for(int i=0;i<n;i++){\n  getline(cin,s);\n  cout<<s.size();\n }\n}", "2\nhola\nab\n", 7, "cin.ignore()"),
    "getline para tirar el resto": ("int main(){\n int n; string s;\n cin>>n;\n getline(cin,s);\n getline(cin,s);\n cout<<n<<s;\n}", "3\nhola\n", 0, ""),
    "getline tras cin.ignore": ("int main(){\n int n; string s;\n cin>>n; cin.ignore();\n getline(cin,s);\n cout<<n<<s;\n}", "3\nhola\n", 0, ""),
    "getline de lo que sigue en la línea": ("int main(){\n int n; string s;\n cin>>n;\n getline(cin,s);\n cout<<n<<s;\n}", "3 hola que tal\n", 0, ""),
    "size() - 1 de un vector vacío": ("int main(){\n vector<int> v; int n=0; cin>>n;\n for(int i=0;i<n;i++) v.push_back(i);\n for(int i=0;i<v.size()-1;i++) if(v[i]>v[i+1]) cout<<1;\n}", "0\n", 6, "(int)v.size() - 1"),
    "size() - 1 de uno que tiene algo": ("int main(){\n vector<int> v; int n=0; cin>>n;\n for(int i=0;i<n;i++) v.push_back(i);\n for(int i=0;i<v.size()-1;i++) if(v[i]>v[i+1]) cout<<1;\n}", "3\n", 0, ""),
    "int dp[4], y dp[0] sin poner": ("int main(){\n int n=3,dp[4];\n for(int i=1;i<=n;i++)\n  dp[i]=dp[i-1]+i;\n cout<<dp[n];\n}", "", 6, "dp[0] se usa sin haberle dado un valor. Un array no empieza a cero"),
    "int veces[10]; veces[x]++": ("int main(){\n int n; cin>>n;\n int veces[10];\n for(int i=0;i<n;i++){\n  int x; cin>>x;\n  veces[x]++;\n }\n cout<<veces[5];\n}", "3\n1 5 2\n", 8, "veces[1] se usa sin haberle dado un valor"),
    "veces[x]++, todo en una línea": ("int main(){\n int n; cin>>n;\n int veces[10];\n for(int i=0;i<n;i++){ int x; cin>>x; veces[x]++; }\n cout<<veces[5];\n}", "3\n1 5 2\n", 6, "veces[1] se usa sin haberle dado un valor"),
    "un campo sin valor": ("struct P{ int x,y; };\nint suma(const P& p){\n return p.x+p.y;\n}\nint main(){\n P p; p.x=3;\n cout<<suma(p);\n}", "", 5, "p.y se usa sin haberle dado un valor"),
    "new int[n]": ("int main(){\n int n=3,s=0;\n int* a=new int[n];\n for(int i=0;i<n;i++)\n  s+=a[i]/1000;\n cout<<s;\n}", "", 7, "new int[n]()"),
    "solo a veces tiene valor": ("int main(){\n int n; cin>>n;\n int primo;\n for(int d=2;d*d<=n;d++) if(n%d==0) primo=0;\n if(primo) cout<<1;\n else cout<<0;\n}", "7\n", 7, "primo se usa sin haberle dado un valor"),
    "todo tiene su valor antes de usarlo": ("struct P{ int x,y; };\nvoid lee(int& x){ cin>>x; }\nint main(){\n int n; lee(n);\n int a[9],b[9],dp[5][5]; P p[3];\n for(int i=0;i<n;i++){ cin>>a[i]; b[i]=a[i]; }\n"
        " for(int i=0;i<3;i++){ p[i].x=i; p[i].y=p[i].x+1; }\n for(int i=0;i<5;i++) for(int j=0;j<=i;j++)\n  if(j==0||j==i) dp[i][j]=1;\n  else dp[i][j]=dp[i-1][j-1]+dp[i-1][j];\n"
        " int s=0,k=0; while(k<n&&(k==0||a[k-1]>0)) s+=a[k++];\n int t; t=a[0]; a[0]=a[1]; a[1]=t;\n cout<<s<<dp[4][2]<<p[2].y<<b[0];\n}", "3\n1 5 2\n", 0, ""),
    "lower_bound sin ordenar": ("int main(){\n vector<int> v{3,1,2};\n cout<<lower_bound(v.begin(),v.end(),1)-v.begin();\n}", "", 5, "sort(v.begin(), v.end())"),
    "binary_search de un array, en una función": ("bool esta(int a[],int n,int x){\n return binary_search(a,a+n,x);\n}\nint main(){\n int a[5]={3,1,2};\n cout<<esta(a,3,1);\n}", "", 4, "sort(a, a + n)"),
    "los que están ordenados": ("int main(){\n vector<int> v{3,1,2},d{3,2,1},l; int a[5]={1,2,3};\n sort(v.begin(),v.end());\n cout<<lower_bound(v.begin(),v.end(),1)-v.begin();\n"
        " cout<<lower_bound(d.begin(),d.end(),2,greater<int>())-d.begin();\n cout<<lower_bound(a,a+3,2)-a;\n for(int x:{3,1,2,5,4}){\n  auto it=lower_bound(l.begin(),l.end(),x);\n  if(it==l.end()) l.push_back(x); else *it=x;\n }\n cout<<l.size();\n}", "", 0, ""),
    "una letra que no se ve": ("int main(){\n string s=\"ab\";\n cout<<s[2]<<endl;\n}", "", 5, "la letra número 0, que no se ve"),
    "colores en la terminal": ("int main(){\n cout<<\"\\033[31mrojo\\033[0m\\t.\\n\";\n}", "", 0, ""),
    "v.erase(v.begin() + i), y i++": ("int main(){\n vector<int> v{1,2,2,3};\n for(int i=0;i<(int)v.size();i++)\n  if(v[i]==2) v.erase(v.begin()+i);\n cout<<v.size();\n}", "", 6, "el i++ se la salta"),
    "erase por casilla, bien": ("int main(){\n vector<int> v{1,2,2,3};\n for(int i=0;i<(int)v.size();i++) if(v[i]==2){ v.erase(v.begin()+i); i--; }\n for(int i=0;i<(int)v.size();i++) if(v[i]==1){ v.erase(v.begin()+i); break; }\n"
        " for(int i=(int)v.size()-1;i>=0;i--) if(v[i]==3) v.erase(v.begin()+i);\n vector<int> w{4,5,6};\n for(int i=0;i<(int)w.size();i++) if(w[i]==5) w.erase(w.begin()+i);\n cout<<v.size()<<w.size();\n}", "", 0, ""),
    "scanf de una letra": ('int main(){\n int n; char c;\n scanf("%d",&n);\n scanf("%c",&c);\n printf("%d %c",n,c);\n}', "3\nx\n", 6, 'scanf(" %c"'),
    "scanf de una letra, bien": ('int main(){\n int n; char c;\n scanf("%d",&n);\n scanf(" %c",&c);\n printf("%d %c",n,c);\n}', "3\nx\n", 0, ""),
}

PYTHON = {
    "== suelto": ("x = 1\nx == 5\nprint(x)\n", "", 2, "¿era un solo =?"),
    "sort sin paréntesis": ("a = [3, 1]\na.sort\nprint(a)\n", "", 2, "a.sort()"),
    "print sin paréntesis": ("print(1)\nprint\nprint(2)\n", "", 2, "print()"),
    "a = a.sort()": ("a = [3, 1]\na = a.sort()\nprint(a)\n", "", 2, "se queda en None"),
    "sorted(a) suelto": ("a = [2, 1]\nsorted(a)\nprint(a)\n", "", 2, "a.sort()"),
    "s.replace() suelto": ("s = 'aba'\ns.replace('a', 'b')\nprint(s)\n", "", 2, "s = s.replace(…)"),
    "++i": ("i = 0\n++i\nprint(i)\n", "", 2, "i += 1"),
    "=+": ("x = 5\nx =+ 1\nprint(x)\n", "", 2, "¿era +=?"),
    "[[0] * m] * n": ("g = [[0] * 2] * 2\ng[0][0] = 1\nprint(g)\n", "", 1, "[[0] * 2 for _ in range(…)]"),
    "[[]] * n": ("g = [[]] * 3\ng[0].append(1)\nprint(g)\n", "", 1, "[[] for _ in range(…)]"),
    "filas repetidas que nadie cambia": ("g = [[0] * 2] * 2\na = [0] * 3\na[0] = 1\nprint(g, a)\n", "", 0, ""),
    "a = b = []": ("a = b = []\na.append(1)\nb.append(2)\nprint(a, b)\n", "", 1, "a y b son la misma lista"),
    "b = a; b.sort()": ("a = [3, 1]\nb = a\nb.sort()\nprint(a == b)\n", "", 2, "b = a[:]"),
    "copia = g[:]": ("g = [[0, 1], [1, 0]]\nh = g[:]\nh[0][0] = 5\nprint(g, h)\n", "", 2, "[f[:] for f in g]"),
    "copias que están bien": ("g = [[0, 1], [1, 0]]\nh = [f[:] for f in g]\nh[0][0] = 5\na = [2, 1]\nb = a[:]\nb.sort()\nc = a\nprint(g, h, a, c)\n", "", 0, ""),
    "def f(ya=[])": ("def f(x, ya=[]):\n    ya.append(x)\n    return ya\nprint(f(1))\nprint(f(2))\n", "", 1, "ya=None"),
    "un diccionario para recordar": ("def f(x, ya=[]):\n    return ya + [x]\ndef g(x, m={}):\n    m[x] = 1\n    return m\nprint(f(1), f(2), g(1), g(2))\n", "", 0, ""),
    "res.append(camino)": ("def f(i, c):\n    if i == 2:\n        res.append(c)\n        return\n    f(i + 1, c)\n    c.append(i)\n    f(i + 1, c)\n    c.pop()\nres = []\nf(0, [])\nprint(res)\n", "", 3, "res.append(c[:])"),
    "res.append(camino[:])": ("def f(i, c):\n    if i == 2:\n        res.append(c[:])\n        return\n    f(i + 1, c)\n    c.append(i)\n    f(i + 1, c)\n    c.pop()\nres = []\nf(0, [])\nprint(res)\n", "", 0, ""),
    "quitar mientras se recorre": ("a = [1, 2, 2, 3]\nfor x in a:\n    if x == 2:\n        a.remove(x)\nprint(a)\n", "", 4, "for … in a[:]"),
    "a.pop(i) con range(len(a))": ("a = [1, 2, 3, 4]\nn = len(a)\nfor i in range(n):\n    if a[i] % 2 == 0:\n        a.pop(i)\nprint(a)\n", "", 5, "range ya contaba con todas"),
    "a.pop(i), bien": ("a = [1, 2, 3, 4]\nfor i in range(len(a)):\n    if a[i] == 2:\n        a.pop(i)\n        break\nfor i in range(len(a) - 1, -1, -1):\n    if a[i] % 2:\n        a.pop(i)\nfor i in range(len(a)):\n    a.pop()\nprint(a)\n", "", 0, ""),
    "x is 3": ("x = 3\nif x is 3:\n    print(x)\n", "", 2, "=="),
    "x == 1 or 2": ("x = 5\nif x == 1 or 2:\n    print(x)\n", "", 2, "x == 1 or x == 2"),
    "or que está bien": ("x = 5\ny = x or 3\nif x == 1 or x == 2 or y:\n    print(x)\n", "", 0, ""),
    "if s.find(x)": ("s = 'hola'\nif s.find('x'):\n    print(1)\n", "", 2, "mejor con in"),
    "función sin llamar": ("def f():\n    return 3\nif f == 3:\n    print(1)\nprint(f())\n", "", 3, "f()"),
    "x ^ 2": ("x = 3\nprint(x ^ 2)\n", "", 2, "x ** 2"),
    "x ^ 1": ("x = 3\nprint(x ^ 1, x ^ x)\n", "", 0, ""),
    "ceil(a // b)": ("import math\na = 7\nprint(math.ceil(a // 2))\n", "", 3, "(a + 2 - 1) // 2"),
    "int(n / 7) con n grande": ("n = 10 ** 18\nprint(int(n / 7))\n", "", 2, "n // 7"),
    "int(n / 7) con n pequeña": ("n = 10 ** 5\nprint(int(n / 7))\n", "", 0, ""),
    "l + r // 2": ("l = 0\nr = 100\nwhile l < r:\n    m = l + r // 2\n    if m * m >= 50:\n        r = m\n    else:\n        l = m + 1\n    if l > 90:\n        break\nprint(l)\n", "", 4, "(l + r) // 2"),
    "/n": ("print('a/n')\n", "", 1, "\\n"),
    "range(n, 0)": ("n = 3\nfor i in range(n, 0):\n    print(i)\n", "", 2, "range(n, 0, -1)"),
    "return dentro del for": ("def f(a, x):\n    for y in a:\n        if y == x:\n            return True\n        return False\nprint(f([1, 2], 2))\n", "", 5, "sangría"),
    "el primero de todos": ("def f(a, x):\n    for y in a:\n        if y == x:\n            return True\n    return False\ndef g(a):\n    for x in a:\n        return x\nprint(f([1, 2], 2), g([1]))\n", "", 0, ""),
    "detrás de un return": ("def f():\n    return 1\n    print(2)\nprint(f())\n", "", 3, "detrás de un return"),
    "else del for": ("a = [1, 2]\nfor x in a:\n    if x == 2:\n        print('si')\nelse:\n    print('no')\n", "", 6, "no del if"),
    "else del for, con break": ("a = [1, 2]\nfor x in a:\n    if x == 2:\n        break\nelse:\n    print('no')\n", "", 0, ""),
    "i += 2 en un for": ("for i in range(5):\n    if i == 2:\n        i += 2\nprint(i)\n", "", 3, "no se salta ninguna vuelta"),
    "i += 1 para contar desde 1": ("for i in range(3):\n    i += 1\n    print(i)\n", "", 0, ""),
    "sin global": ("n = 0\ndef lee():\n    n = int(input())\nlee()\nprint(n)\n", "3\n", 3, "global n"),
    "sin nonlocal": ("def main():\n    mejor = 0\n    def dfs(u):\n        if u > 2:\n            mejor = u\n            return\n        dfs(u + 1)\n    dfs(0)\n    print(mejor)\nmain()\n", "", 5, "nonlocal mejor"),
    "con global": ("n = 0\ndef lee():\n    global n\n    n = int(input())\ndef f():\n    n = 3\n    return n\nlee()\nprint(n, f())\n", "3\n", 0, ""),
    "nadie llama a main": ("def main():\n    n = int(input())\n    print(n)\n", "3\n", 1, "nadie llama a main()"),
    "main con su if": ("N = 5\ndef dfs(u):\n    pass\ndef main():\n    dfs(1)\nif __name__ == '__main__':\n    main()\n", "", 0, ""),
    "n == 1 con un texto": ("n = input()\nif n == 1:\n    print('uno')\n", "1\n", 2, "¿int(input())?"),
    "n * 2 con un texto": ("n = input()\nprint(n * 2)\n", "5\n", 2, "* lo repite"),
    "a + b con textos": ("a, b = input().split()\nprint(a + b)\n", "3 4\n", 2, "+ los pega"),
    "max de textos": ("a = input().split()\nprint(max(a), sum(map(len, [])))\n", "9 10\n", 2, "list(map(int, …))"),
    "a[0] > a[1] con textos": ("a = input().split()\nif a[0] > a[1]:\n    print('mayor')\n", "10 9\n", 2, "list(map(int, …))"),
    "textos que son textos": ("a, b = input().split()\ns = input()\nprint(min(a, b), a + b, sum(int(c) for c in s), s * 2)\n", "casa sol\n123\n", 0, ""),
    "cifras sueltas": ("a = input().split('+')\na.sort()\nprint('+'.join(a))\n", "3+1+2\n", 0, ""),
    "la cuenta que falla más abajo": ("n, m = input().split()\nk = 3\nif k < n:\n    print(m)\n", "3 4\n", 1, "map(int, input().split())"),
    "un map, dos veces": ("a = map(int, input().split())\nprint(max(a))\nprint(sum(a))\n", "3 4\n", 1, "solo se puede recorrer una vez"),
    "un map, dentro de un bucle": ("a = map(int, input().split())\nfor i in range(2):\n    for x in a:\n        print(i, x)\n", "3 4\n", 1, "solo se puede recorrer una vez"),
    "un map que está bien": ("a = map(int, input().split())\nprint(max(a))\nit = map(int, input().split())\nprint(next(it), next(it))\nfor _ in range(2):\n    b = map(int, '1 2'.split())\n    print(sum(b))\n", "3 4\n5 6\n", 0, ""),
    "for c in s: c == 1": ("s = input()\nu = 0\nfor c in s:\n    if c == 1:\n        u += 1\nprint(u)\n", "101\n", 4, "'1', con comillas, o int(c)"),
    "g[i][j] == 1 en una rejilla de letras": ("g = ['01', '10']\nif g[0][1] == 1:\n    print(1)\n", "", 2, "int(g[0][1])"),
    "infinitos que no son textos": ("from bisect import bisect_left\nd = [float('inf')] * 3\nif d[0] == 0:\n    print(1)\nx = float('inf')\nif x == 1:\n    print(2)\na = [1, 10 ** 20, float('inf')]\nprint(bisect_left(a, 5))\n", "", 0, ""),
    "comparaciones que están bien": ("s = '101'\nfor c in s:\n    if c == '1' or int(c) == 0:\n        print(c)\nfor x in [1, 0]:\n    if x == 1:\n        print(x)\nx = 'a'\nx = 1\nif x == 1:\n    print(s[0] == '1')\n", "", 0, ""),
    "for l in sys.stdin: l == 'fin'": ("import sys\nfor l in sys.stdin:\n    if l == 'fin':\n        break\n    print(len(l))\n", "ab\nfin\n", 3, "l.strip()"),
    "for l in sys.stdin, bien": ("import sys\nfor l in sys.stdin:\n    l = l.strip()\n    if l == 'fin':\n        break\n    print(l)\n", "ab\nfin\n", 0, ""),
    "print(f(x)) sin return": ("def suma(a):\n    s = 0\n    for x in a:\n        s += x\n    r = s\nprint(suma([1, 2]))\n", "", 6, "le falta un return r"),
    "f(x) sin return, que está bien": ("def pon(a):\n    a.append(1)\ndef baja(n):\n    if n == 0:\n        return\n    return baja(n - 1)\ndef hay(n):\n    return n > 2\na = []\npon(a)\nbaja(3)\nprint(a, hay(3))\n", "", 0, ""),
    "a is []": ("a = []\nif a is []:\n    print(1)\n", "", 2, "not a"),
    "print(a, sep=' ')": ("a = [1, 2]\nprint(a, sep=' ')\n", "", 2, "print(*a, …)"),
    "sep que está bien": ("a = [1, 2]\nn = 3\nprint(*a, sep=' ')\nprint(n, sep='')\nprint(a, n, sep=': ')\n", "", 0, ""),
    "n ** 1/2": ("n = 16\nprint(n ** 1/2)\n", "", 2, "n ** (1 / 2)"),
    "n ** (1/2)": ("n = 16\nprint(n ** (1/2), n ** 2 / 2, n ** .5)\n", "", 0, ""),
    "dict.fromkeys(a, [])": ("d = dict.fromkeys([1, 2], [])\nd[1].append(3)\nprint(d)\n", "", 1, "la misma lista"),
    "g.append(fila)": ("fila = [0] * 2\ng = []\nfor i in range(2):\n    g.append(fila)\ng[0][0] = 1\nprint(g)\n", "", 4, "g.append(fila[:])"),
    "filas de cada una": ("g = []\nfor i in range(2):\n    fila = [0] * 2\n    g.append(fila)\ng[0][0] = 1\nh = []\nv = [1, 2]\nfor i in range(2):\n    h.append(v)\nd = dict.fromkeys([1, 2], 0)\nd[1] += 1\nprint(g, h, d)\n", "", 0, ""),
    "a = a + [3] en una función": ("def pon(a):\n    a = a + [3]\na = [1]\npon(a)\nprint(a)\n", "", 2, "la de fuera no cambia"),
    "cambiar el parámetro, bien": ("def pon(a):\n    a[:] = a + [3]\ndef di(n):\n    n = n + 1\n    print(n)\ndef orden(a):\n    a = sorted(a)\n    print(a)\na = [1]\npon(a)\ndi(3)\norden([2, 1])\nprint(a)\n", "", 0, ""),
    "a = b y luego b = a": ("a, b = 1, 2\na = b\nb = a\nprint(a, b)\n", "", 3, "a, b = b, a"),
    "n == 1 | n == 2": ("n = 3\nif n == 1 | n == 2:\n    print(n)\n", "", 2, "n == 1 or n == 2"),
    "& y | que están bien": ("n = 3\nif 0 < (n & 6) < 4 or (n == 1) | (n == 2):\n    print(n)\nif n & 1 == 1 and n | 2 != 3:\n    print(1)\n", "", 0, ""),
    "return dentro del for, sumando": ("def f(a):\n    s = 0\n    for x in a:\n        s += x\n        return s\nprint(f([1, 2]))\n", "", 5, "sangría"),
    "range(2, int(sqrt(n)))": ("import math\nn = 25\np = True\nfor d in range(2, int(math.sqrt(n))):\n    if n % d == 0:\n        p = False\nprint(p)\n", "", 4, "+ 1"),
    "while d * d < n": ("n = 25\np = True\nd = 2\nwhile d * d < n:\n    if n % d == 0:\n        p = False\n    d += 1\nprint(p)\n", "", 4, "d * d <= n"),
    "la raíz, aparte": ("n = 25\nc = 2\nd = 2\nwhile d * d < n:\n    if n % d == 0:\n        c += 2\n    d += 1\nif d * d == n:\n    c += 1\nprint(c)\n", "", 0, ""),
    "print(map(…))": ("a = [1, 2]\nprint(map(str, a))\n", "", 2, "print(*…)"),
    "print de un objeto": ("class N:\n    def __init__(self, v):\n        self.v = v\nprint(N(3))\n", "", 4, "__repr__(self) en la clase N"),
    "print de una función": ("def f(a):\n    return 1\ns = 'x' + str(f)\nprint(s)\n", "", 4, "a f le faltan los paréntesis"),
    "heappop sin heapify": ("import heapq\nh = [3, 1, 2]\nprint(heapq.heappop(h))\n", "", 3, "heapify(h)"),
    "heapq que está bien": ("import heapq\nh = [5, 1, 2]\nheapq.heapify(h)\nheapq.heappush(h, 0)\nq = []\nfor x in (3, 1, 2):\n    heapq.heappush(q, x)\nwhile q:\n    print(heapq.heappop(q), h)\n", "", 0, ""),
    "bisect sin ordenar": ("from bisect import bisect_left\ndef pos(a, x):\n    return bisect_left(a, x)\nv = [3, 1, 2]\nprint(pos(v, 2))\n", "", 3, "a.sort()"),
    "bisect que está bien": ("import bisect\na = sorted([3, 1, 2])\nprint(bisect.bisect_left(a, 1))\nb = []\nfor x in [3, 1, 2]:\n    bisect.insort(b, x)\nprint(b)\n", "", 0, ""),
    "chr(5)": ("s = 'a' + chr(5)\nprint(s)\n", "", 2, "la letra número 5, que no se ve"),
    "s = input": ("s = input\nprint(len(str(s)) > 0)\n", "hola\n", 1, "le faltan los paréntesis"),
    "leer = input": ("leer = input\nprint(leer())\n", "hola\n", 0, ""),
    "readline deja el salto": ("import sys\ninput = sys.stdin.readline\ns = input()\nprint(s == s[::-1])\n", "ana\n", 3, "input().strip()"),
    "readline que está bien": ("import sys\ninput = sys.stdin.readline\nn = int(input())\ns = input().strip()\nl = input()\nprint(s == s[::-1], l.split(), n)\n", "3\nana\n1 2\n", 0, ""),
}


class Avisos(unittest.TestCase):
    def mira(self, avisos, linea, dice):
        self.assertEqual([a["linea"] for a in avisos], [linea] if linea else [], avisos)
        if linea:
            self.assertIn(dice, avisos[0]["mensaje"])

    def test_python(self):
        for n, (codigo, entrada, linea, dice) in PYTHON.items():
            with self.subTest(n):
                self.mira(trazar("python", codigo, entrada).get("avisos", []), linea, dice)

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_cpp(self):
        from avisos import elige
        from avisos.cpp import de_cpp
        from cpp.motor import Motor
        m = Motor()
        for n, (codigo, linea, dice) in CPP.items():
            with self.subTest(n):
                codigo, _ = m._analiza(H + codigo, False)
                self.mira(elige(de_cpp(m.inst.tu, m.inst.ruta, codigo), {"pasos": []}), linea, dice)

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_cpp_ejecutando(self):
        for n, (codigo, entrada, linea, dice) in CPP_EJECUTANDO.items():
            with self.subTest(n):
                self.mira(trazar("cpp", H + codigo, entrada).get("avisos", []), linea, dice)

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_en_una_clase_de_leetcode(self):
        t = trazar("cpp", "class Solution {\npublic:\n    int f(int x) {\n        if (x = 3) return 2;\n        return 1;\n    }\n};\n", "5")
        self.mira(t.get("avisos", []), 4, "¿era ==?")

    def test_a_medias(self):
        """Mientras se escribe no se dice nada de lo que falta por escribir."""
        self.mira(trazar("python", "def main():\n    n = int(input())\n    print(n)\n", "3", a_medias=True).get("avisos", []), 0, "")

    def test_varios(self):
        """Uno por línea, en orden, y pocos."""
        t = trazar("python", "x = 1\n" + "x == 5\n" * 9)
        self.assertEqual([a["linea"] for a in t["avisos"]], [2, 3, 4, 5, 6])


if __name__ == "__main__":
    unittest.main()
