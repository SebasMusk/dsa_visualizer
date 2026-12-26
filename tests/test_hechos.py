"""Qué hechos se sacan del código. Cada caso es un patrón que se escribe de mil maneras; la mayoría
salió de leer soluciones de gente distinta. El signo menos delante significa «este hecho, no»."""
import unittest

from cpp import falta
from traza import trazar
from vistas import usos_cpp, usos_python
from vistas.hechos import giros, mascaras

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
CPP, PYTHON = [], []


def cpp(titulo, codigo, **espera):
    CPP.append((titulo, codigo, espera))


def python(titulo, codigo, **espera):
    PYTHON.append((titulo, codigo, espera))


# Qué trozo de la lista se está mirando, los dos cabos incluidos
BB = "int main(){ vector<int> a(9); int x=3,p=-1; int lo=%s, hi=%s; while(%s){ int m=%s; %s } cout<<lo; }"
cpp("búsqueda binaria", BB % ("0", "9", "lo<hi", "(lo+hi)/2", "if(a[m]<x) lo=m+1; else hi=m;"), a=[{"trozos": ["lo…hi-1"]}])
cpp("búsqueda binaria con los dos dentro", BB % ("0", "8", "lo<=hi", "lo+(hi-lo)/2", "if(a[m]==x) p=m; if(a[m]<x) lo=m+1; else hi=m-1;"), a=[{"trozos": ["lo…hi"]}])
cpp("búsqueda binaria hasta n - 1", BB % ("0", "a.size()-1", "lo<hi", "(lo+hi)>>1", "if(a[m]<x) lo=m+1; else hi=m;"), a=[{"trozos": ["lo…hi"]}])
cpp("búsqueda binaria con los dos fuera", BB % ("-1", "9", "hi-lo>1", "lo+((hi-lo)>>1)", "if(a[m]<x) lo=m; else hi=m;"), a=[{"trozos": ["lo+1…hi-1"]}])
cpp("buscar en la respuesta no es buscar en la lista", BB % ("0", "9", "lo<hi", "(lo+hi)/2", "int s=0; for(int y:a) s+=y/m; if(s<x) lo=m+1; else hi=m;"), a=[{"trozos": None}])
cpp("ordenar por mezcla", "void mezcla(vector<int>& v,int l,int m,int r){ vector<int> t(v.begin()+l,v.begin()+r+1); int n=r-l+1; for(int k=l;k<=r;k++) v[k]=t[k-l]; t[n-1]++; } void ordena(vector<int>& a,int i,int j){ if(i>=j) return; int m=(i+j)/2; ordena(a,i,m); ordena(a,m+1,j); mezcla(a,i,m,j); } int main(){ vector<int> a{3,1,2}; ordena(a,0,2); }", v=[{"trozos": ["l…r", "i…j"]}], t=[{"trozos": None}])
cpp("ordenar por mezcla, sin el último", "int a[9]; void ordena(int l,int r){ if(r-l<2) return; ordena(l,(l+r)/2); ordena((l+r)/2,r); sort(a+l,a+r); a[l]=a[l]; } int main(){ ordena(0,9); }", a=[{"trozos": ["l…r-1"]}])
cpp("torres de Hanoi", "int v[9]; void f(int n,int a,int b,int c){ if(!n) return; f(n-1,a,c,b); v[a]--; v[b]++; f(n-1,c,b,a); } int main(){ f(3,0,1,2); }", v=[{"trozos": None}])
python("búsqueda binaria recursiva", "def b(v, l, r, x):\n    if l > r:\n        return -1\n    m = (l + r) // 2\n    if v[m] == x:\n        return m\n    return b(v, m + 1, r, x) if v[m] < x else b(v, l, m - 1, x)\nprint(b([1, 4, 6], 0, 2, 4))\n", v=[{"trozos": ["l…r"]}])
# Sin una lista de marcas, valen los que ya se han ido dejando en orden
cpp("orden topológico", "vector<int> g[9]; int gr[9]; int main(){ queue<int> q; q.push(1); vector<int> orden; while(q.size()){ int u=q.front(); q.pop(); orden.push_back(u); for(int v:g[u]) if(--gr[v]==0) q.push(v); } for(int x:orden) cout<<x; }", g=[{"visto": {"lista": "orden", "vacio": "fuera"}}])
cpp("orden topológico con la lista de cola", "vector<int> g[9]; int gr[9]; int main(){ vector<int> q{1}; for(int i=0;i<(int)q.size();i++){ int u=q[i]; for(int v:g[u]) if(--gr[v]==0) q.push_back(v); } }", g=[{"visto": None}])
python("DFS que solo apunta el orden", "g = [[1, 2], [], []]\nres = []\ndef dfs(u, p):\n    res.append(u)\n    for v in g[u]:\n        if v != p:\n            dfs(v, u)\ndfs(0, -1)\n",
       g=[{"visto": None, "llaman": [{"lineas": [3, 7], "en": ["u"], "sola": True}]}], res=[{"llaman": None}])
python("Prim: lo que está dentro, y no lo que tiene coste", "n = 3\npeso = [[9] * n for _ in range(n)]\nfor a, b, w in (0, 1, 4), (1, 2, 5):\n    peso[a][b] = peso[b][a] = w\ncoste, dentro = [9] * n, [False] * n\nfor _ in range(n):\n    u = min((i for i in range(n) if not dentro[i]), key=lambda i: coste[i])\n    dentro[u] = True\n"
       "    for v in range(n):\n        if not dentro[v] and peso[u][v] < coste[v]:\n            coste[v] = peso[u][v]\n", peso=[{"visto": {"lista": "dentro", "vacio": 0}}])
python("sin llegar es None", "g = [[1], [0]]\nd = [None] * 2\ndef dfs(u, k):\n    d[u] = k\n    for v in g[u]:\n        if d[v] is None:\n            dfs(v, k + 1)\ndfs(0, 0)\n", g=[{"visto": {"lista": "d", "vacio": 0}}])
# Dos búsquedas en la misma función: cada una con su lista, desde que acaba la anterior. Si va una desde cada lado, lo visitado es lo de las dos
DOS = "int main(){ vector<vector<int>> g(9); g[1].push_back(2); g[2].push_back(1); vector<int> a(9,-1), b(9,-1); queue<int> q;\nq.push(1); a[1]=0;\n%s\nq.push(8); b[8]=0;\n%s\n}"
UNA = "while(!q.empty()){ int u=q.front(); q.pop(); for(int v:g[u]) if(%s[v]%s){ %s[v]=%s[u]+1; q.push(v); } }"
for vacio, falta_ in ((-1, "==-1"), (None, "<0")):
    cpp("dos BFS seguidos, con " + falta_, DOS % (UNA % ("a", falta_, "a", "a"), UNA % ("b", falta_, "b", "b")), g=[{"vistos": [{"lista": "a", "vacio": vacio, "lineas": [13, 20]}, {"lista": "b", "vacio": vacio, "lineas": [21, 32]}]}])
python("BFS desde los dos lados", "g = [[1], [0]]\nd, e, q, r = {0: 0}, {1: 0}, [0], [1]\nwhile q and r:\n    u = q.pop()\n    for v in g[u]:\n        if v in e:\n            print(1)\n        if v not in d:\n            d[v] = 1\n            q.append(v)\n    u = r.pop()\n    for v in g[u]:\n"
       "        if v in d:\n            print(1)\n        if v not in e:\n            e[v] = 1\n            r.append(v)\n",
       g=[{"vistos": [{"lista": "d", "vacio": "fuera", "lineas": [5, 10], "tambien": ["e"]}, {"lista": "e", "vacio": "fuera", "lineas": [11, 17], "tambien": ["d"]}]}])
# La fila que se queda a medias: por dónde va cada vértice lo dice un índice o un iterador, suelto o en la propia pila
MEDIAS = "vector<vector<int>> g(9); for(int i=2;i<5;i++) g[1].push_back(i), g[i].push_back(1); vector<bool> marca(9);"
for titulo, antes, sigue in (
        ("un índice por vértice", "vector<int> sig(9); stack<int> s; s.push(1);", "int u=s.top(); if(sig[u]==(int)g[u].size()){ s.pop(); continue; } int w=g[u][sig[u]++]; if(!marca[w]){ marca[w]=true; s.push(w); }"),
        ("un par {u, i}", "vector<pair<int,int>> s{{1,0}};", "auto& [u,i]=s.back(); if(i==(int)g[u].size()){ s.pop_back(); continue; } int w=g[u][i++]; if(!marca[w]){ marca[w]=true; s.push_back({w,0}); }"),
        ("un iterador por vértice", "vector<vector<int>::iterator> it(9); for(int i=0;i<9;i++) it[i]=g[i].begin(); stack<int> s; s.push(1);",
         "int u=s.top(); if(it[u]==g[u].end()){ s.pop(); continue; } int w=*it[u]++; if(!marca[w]){ marca[w]=true; s.push(w); }"),
        ("un par {u, iterador}", "stack<pair<int,vector<int>::iterator>> s; s.push({1,g[1].begin()});", "auto& [u,it]=s.top(); if(it==g[u].end()){ s.pop(); continue; } int w=*it++; if(!marca[w]){ marca[w]=true; s.push({w,g[w].begin()}); }")):
    cpp("DFS sin recursión, con " + titulo, f"int main(){{ {MEDIAS} {antes} while(!s.empty()){{ {sigue} }} }}", g=[{"visto": {"lista": "marca", "vacio": 0}}, "vecinos"])
for titulo, antes, sigue in (
        ("(u, iter)", "pila = [(1, iter(g[1]))]", "u, it = pila[-1]\n    for w in it:\n        if w not in marca:\n            marca.add(w)\n            pila.append((w, iter(g[w])))\n            break\n    else:\n        pila.pop()"),
        ("next(it, None)", "pila = [(1, iter(g[1]))]", "u, it = pila[-1]\n    w = next(it, None)\n    if w is None:\n        pila.pop()\n    elif w not in marca:\n        marca.add(w)\n        pila.append((w, iter(g[w])))"),
        ("[iter(x) for x in g]", "its = [iter(x) for x in g]\npila = [1]", "u = pila[-1]\n    for w in its[u]:\n        if w not in marca:\n            marca.add(w)\n            pila.append(w)\n            break\n    else:\n        pila.pop()"),
        ("list(map(iter, g))", "its = list(map(iter, g))\npila = [1]", "u = pila[-1]\n    w = next(its[u], None)\n    if w is None:\n        pila.pop()\n    elif w not in marca:\n        marca.add(w)\n        pila.append(w)")):
    python("DFS sin recursión, con " + titulo, f"g = [[] for _ in range(4)]\nfor a, b in (1, 2), (1, 3):\n    g[a].append(b)\n    g[b].append(a)\nmarca = {{1}}\n{antes}\nwhile pila:\n    {sigue}\n", g=[{"visto": {"lista": "marca", "vacio": "fuera"}}, "vecinos"])
# De qué sitio es cada llamada de una función que se llama a sí misma
cpp("DFS con lista de vistos", "vector<int> g[9]; bool vis[9]; void dfs(int u){ vis[u]=true; for(int v:g[u]) if(!vis[v]) dfs(v); } int main(){ dfs(1); }", g=[{"en": [["u"]], "sola": False}], vis=[{"en": [["u"]]}])
cpp("mirar no es apuntar", "vector<int> g[9]; bool fuera[9]; int t[9]; int mide(int u,int p){ t[u]=1; for(int v:g[u]) if(v!=p&&!fuera[v]) t[u]+=mide(v,u); return t[u]; } int main(){ mide(1,0); fuera[1]=true; }", g=[{"en": [["u"]], "sola": True, "fuera": ["fuera"]}])
for marca in ("vis.set(u);", "vis[u]=vis[u]|1;", "marca(u);"):
    cpp("apuntarlo con " + marca, "vector<int> g[9]; bitset<9> vis; void marca(int x){ vis[x]=1; } void dfs(int u,int p){ " + marca + " for(int v:g[u]) if(v!=p&&!vis[v]) dfs(v,u); } int main(){ dfs(1,0); }", g=[{"en": [["u"]], "sola": False, "fuera": [None]}])
cpp("dos DFS en un árbol", "vector<int> g[9]; int t[9]; void baja(int u,int p){ t[u]=1; for(int v:g[u]) if(v!=p){ baja(v,u); t[u]+=t[v]; } } void mueve(int x,int p){ for(int v:g[x]) if(v!=p) mueve(v,x); } int main(){ baja(1,0); mueve(1,0); }", g=[{"en": [["u"], ["x"]], "sola": True}])
cpp("DFS con una lambda", "int main(){ vector<vector<int>> g(9); auto dfs=[&](auto&& yo,int u,int p)->void{ for(int v:g[u]) if(v!=p) yo(yo,v,u); }; dfs(dfs,1,0); }", g=[{"en": [["u"]], "sola": True}])
cpp("mochila de arriba abajo", "int h[9],dp[9][9]; int f(int i,int w){ if(i==9) return 0; int&r=dp[i][w]; if(r!=-1) return r; r=f(i+1,w); if(h[i]<=w) r=max(r,f(i+1,w-h[i])); return r; } int main(){ f(0,8); }", dp=[{"en": [["i", "w"]]}])
cpp("a los lados de donde se está", "int g[9][9]; int h[]={1,2},w[]={2,1}; int va(int y,int x){ int s=0; if(!g[y-1][x]) s+=va(y-1,x); if(!g[y+1][x]) s+=va(y+1,x); return s; } int sal(int x,int y){ for(int i=0;i<2;i++) if(!g[x+h[i]][y+w[i]]) sal(x+h[i],y+w[i]); return 1; } int main(){ va(1,1); sal(1,1); }",
    g=[{"en": [["y", "x"], ["x", "y"]]}])
cpp("el hijo pesado no está fuera", "vector<int> g[9]; int son[9]; void dfs(int u,int p){ for(int v:g[u]) if(v!=p&&v!=son[u]&&!son[v]) dfs(v,u); } int main(){ son[1]=2; son[2]=3; dfs(1,0); }", g=[{"en": [["u"]], "sola": True, "fuera": [None]}])
cpp("inundar mirando a dónde se va", "char g[9][9]; int dx[]={0,1},dy[]={1,0}; void va(int x,int y){ g[x][y]='#'; for(int d=0;d<2;d++){ int a=x+dx[d],b=y+dy[d]; if(g[a][b]=='.') va(a,b); } } int main(){ va(1,1); }", g=[{"en": [["x", "y"]]}])
cpp("árbol de segmentos", "int a[9],t[36]; void haz(int v,int l,int r){ if(l==r){ t[v]=a[l]; return; } int m=(l+r)/2; haz(2*v,l,m); haz(2*v+1,m+1,r); t[v]=t[2*v]+t[2*v+1]; } int main(){ haz(1,0,8); }", t=[{"en": [["v"]]}])
python("sudoku, casilla a casilla", "def pon(k):\n    if k == 81:\n        return True\n    if t[k // 9][k % 9]:\n        return pon(k + 1)\n    for x in range(1, 10):\n        t[k // 9][k % 9] = x\n        if pon(k + 1):\n            return True\n    t[k // 9][k % 9] = 0\n    return False\n",
       t=[{"en": [["k//9", "k%9"]]}])
cpp("sudoku, con la fila y la columna aparte", "int t[9][9]; bool pon(int k){ if(k==81) return true; int f=k/9, c=k%9; if(t[f][c]) return pon(k+1); for(int x=1;x<10;x++){ t[f][c]=x; if(pon(k+1)) return true; } t[f][c]=0; return false; } int main(){ pon(0); }",
    t=[{"en": [["k/9", "k%9"]]}])
python("si se mira dentro, el sitio es a dónde se va", "def va(f, c):\n    for a, b in ((f + 1, c), (f, c + 1)):\n        if g[a][b] == '.':\n            g[a][b] = '#'\n            va(a, b)\n", g=[{"en": [["f", "c"]]}])
# Qué distingue a unas llamadas de otras: por dónde va el bucle que las hace
cpp("permutaciones", "int n; bool u[9]; void f(){\nfor(int i=0;i<n;i++) if(!u[i]){\nu[i]=true;\nf();\nu[i]=false;\n}\n} int main(){ f(); }", **{"": [{"ramas": [["i"]]}]})
cpp("dos bucles, y uno con pares", "int t[9][9]; void f(int k){\nfor(int a=0;a<9;a++) for(auto [b,c]:vector<pair<int,int>>{{1,2}}) if(!t[a][b]) f(k+1);\n} int main(){ f(0); }", **{"": [{"ramas": [["a", "b", "c"]]}]})
python("letras de un teclado", "def f(i):\n    for c in T[s[i]]:\n        f(i + 1)\nfor x in range(3):\n    f(x)\n", **{"": [{"ramas": [["c"]]}]})
# Una tabla en una lista, con la fila y la columna escritas de varias maneras
cpp("malla", "int id(int i,int j,int m){ return i*m+j; } int main(){ int n=3,m=4; vector<int> g(n*m); for(int i=0;i<n;i++) for(int j=0;j<m;j++) g[id(i,j,m)]=i; }", g=["malla"])
cpp("malla con el ancho delante y desde 1", "int main(){ int n=3,m=4; vector<int> g(n*m+1); for(int i=1;i<=n;i++) for(int j=1;j<=m;j++) g[m*(i-1)+j]=i; }", g=["malla"])
cpp("malla de quien la recorre por casillas", "int main(){ int n=3,m=4; vector<bool> v(n*m); for(int s=0;s<n*m;s++){ int i=s/m,j=s%m; if(i+1<n && !v[(i+1)*m+j]) v[s]=true; } }", v=["malla"])
cpp("no es una malla: un salto", "int main(){ vector<int> v(20); int k=3; for(int i=0;i<5;i++) v[i*k+1]=i; for(int i=2;i<5;i++) for(int j=0;j<3;j++) v[i*i+i*j]=1; }", v=["-malla"])
cpp("no es una malla: un árbol", "int t[99]; void f(int v){ if(v>40) return; f(2*v); f(2*v+1); t[v]=t[2*v]+t[2*v+1]; } int main(){ f(1); }", t=["-malla", "hijos1"])
python("malla en una clase", "class M:\n    def __init__(self, f, c):\n        self.c = c\n        self.d = [0] * (f * c)\n    def pos(self, i, j):\n        return i * self.c + j\n    def pon(self, i, j, x):\n        self.d[self.pos(i, j)] = x\nM(3, 4).pon(1, 2, 7)\n", **{"M.d": ["malla"]})
# Las direcciones, se llamen como se llamen: se suman a una coordenada, y con eso se va a otra casilla
cpp("direcciones", "const int p[4]={0,1,0,-1}, q[4]={1,0,-1,0}; int a[9][9]; int main(){ int x=1,y=1; for(int d=0;d<4;d++){ int u=x+p[d], v=y+q[d]; a[u][v]=1; } }", p=["desplaza"], q=["desplaza"], a=["-desplaza"])
cpp("direcciones en parejas", "vector<pair<int,int>> s{{1,2},{2,1}}; int a[9][9]; int main(){ int x=3,y=3; for(auto [p,q]:s) a[x+p][y+q]=1; }", s=["desplaza"])
cpp("lo que se suma no son direcciones", "int main(){ int a[]={1,-1,2}, p[4]={0}, s=0, m=0; for(int i=0;i<3;i++){ p[i+1]=p[i]+a[i]; s+=a[i]; m=max(a[i],m+a[i]); } }", a=["-desplaza"])
python("movimientos", "M = [(0, 1), (1, 0)]\ng = [[0] * 3 for _ in range(3)]\nr = c = 1\nfor a, b in M:\n    x, y = r + a, c + b\n    g[x][y] = 1\n", M=["desplaza"], g=["-desplaza"])
python("aristas, y no movimientos", "ar = [(0, 1), (1, 2)]\ng = [[] for _ in range(3)]\nfor a, b in ar:\n    g[a].append(b)\n", ar=["-desplaza"])

cpp('laaksonen', 'int link[9],size_[9]; int find(int x){ while(x!=link[x]) x=link[x]; return x; } void unite(int a,int b){ a=find(a); b=find(b); if(size_[a]<size_[b]) swap(a,b); size_[a]+=size_[b]; link[b]=a; } int main(){ unite(1,2); }', link=['busca_raiz'])
cpp('kuhn', 'vector<int> g[9]; int mt[9]; bool vis[9]; bool dfs(int u){ for(int v:g[u]){ if(vis[v]) continue; vis[v]=true; if(!mt[v]||dfs(mt[v])){ mt[v]=u; return true; } } return false; } int main(){ g[1].push_back(2); dfs(1); }', g=['bipartito','-vecinos','-filas_ajenas'])
cpp('euler', 'vector<int> g[9]; vector<int> r; void dfs(int u){ while(!g[u].empty()){ int v=g[u].back(); g[u].pop_back(); dfs(v);} r.push_back(u);} int main(){ g[1].push_back(2); dfs(1); }', g=['vecinos'])
cpp('euler con una pila, sin guardar el vecino', 'vector<int> g[9]; int main(){ g[1].push_back(2); vector<int> s{1}, r; while(!s.empty()){ int u=s.back(); if(g[u].empty()){ r.push_back(u); s.pop_back(); } else { s.push_back(g[u].back()); g[u].pop_back(); } } }', g=['vecinos', {"recorre": ["u"]}])
python('euler con una pila', 'g = [[] for _ in range(9)]\ng[1].append(2)\ns, r = [1], []\nwhile s:\n    while g[s[-1]]:\n        s.append(g[s[-1]].pop())\n    r.append(s.pop())\n', g=['vecinos'])
cpp('dijkstra', 'int main(){ vector<vector<pair<int,int>>> g(9); g[1].push_back({2,3}); vector<int> d(9,99); priority_queue<pair<int,int>> pq; pq.push({0,1}); while(!pq.empty()){ auto [w,u]=pq.top(); pq.pop(); for(auto [v,c]:g[u]) if(d[u]+c<d[v]){ d[v]=d[u]+c; pq.push({-d[v],v}); } } }', g=['vecinos'])
cpp('dirigido solo vis', 'int main(){ vector<int> g[9]; g[1].push_back(2); bool vis[9]={}; queue<int> q; q.push(1); while(q.size()){ int u=q.front(); q.pop(); for(int v:g[u]) if(!vis[v]){ vis[v]=1; q.push(v);} } }', g=['vecinos','-filas_ajenas'])
cpp('bellman', 'int main(){ vector<tuple<int,int,int>> e; e.push_back({1,2,3}); vector<int> d(9,99); for(int i=0;i<3;i++) for(auto [a,b,w]:e) d[b]=min(d[b],d[a]+w); }', e=['aristas'])
cpp('kruskal struct', 'struct E{int u,v,w;}; int p[9]; int find(int x){ return p[x]==x?x:p[x]=find(p[x]); } int main(){ vector<E> e; e.push_back({1,2,3}); for(auto&x:e) if(find(x.u)!=find(x.v)) p[find(x.u)]=find(x.v); }', e=['aristas'], p=['busca_raiz','comprime'])
cpp('trie structs', 'struct N{int next[26]; bool fin;}; vector<N> t; void add(string s){ int u=0; for(char c:s){ if(!t[u].next[c-97]){ t[u].next[c-97]=t.size(); t.emplace_back(); } u=t[u].next[c-97]; } } int main(){ t.emplace_back(); add("ab"); }', t=['crea_nodo','salta2'])
cpp('trie matriz contador', 'int to[99][26],n=1; void add(string s){ int u=0; for(char c:s){ int&x=to[u][c-97]; if(!to[u][c-97]) to[u][c-97]=n++; u=to[u][c-97]; } } int main(){ add("ab"); }', to=['crea_nodo','salta2'])
cpp('flujo con numeros de arista y mas listas', 'struct E{int to,cap;}; vector<E> e; vector<int> g[9]; int uso[99],niv[9]; int dfs(int u){ for(int i:g[u]){ if(e[i].cap>0&&niv[e[i].to]==niv[u]+1) dfs(e[i].to); uso[i]++; } return 0; } int main(){ e.push_back({1,2}); g[1].push_back(0); dfs(1); }', g=['vecinos'])
cpp('unir intervalos', 'int main(){ vector<pair<int,int>> v={{1,3},{2,5}}, res; sort(v.begin(),v.end()); for(auto [l,r]:v){ if(!res.empty()&&l<=res.back().second) res.back().second=max(res.back().second,r); else res.push_back({l,r}); } }', v=['intervalos'], res=['intervalos'])
cpp('unir intervalos con vectores', 'int main(){ vector<vector<int>> v={{1,3},{2,5}}, res; for(auto& x:v){ if(res.empty()||res.back()[1]<x[0]) res.push_back(x); else res.back()[1]=max(res.back()[1],x[1]); } }', v=['intervalos'], res=['intervalos'])
cpp('salto binario', 'int up[99][5]; void dfs(int v,int p){ up[v][0]=p; for(int j=1;j<5;j++) up[v][j]=up[up[v][j-1]][j-1]; } int k(int v,int d){ for(int j=0;j<5;j++) if(d>>j&1) v=up[v][j]; return v; } int main(){ dfs(1,0); k(1,1); }', up=['salto_binario','-crea_nodo'])
cpp('seg iter', 'int t[99],n; void upd(int p,int v){ for(t[p+=n]=v;p>1;p>>=1) t[p>>1]=t[p]+t[p^1]; } int main(){ n=8; upd(1,2); }', t=['hijos1'])
cpp('seg libro', 'int tree[99],n=8; void add(int k,int x){ k+=n; tree[k]+=x; for(k/=2;k>=1;k/=2) tree[k]=tree[2*k]+tree[2*k+1]; } int main(){ add(1,2); }', tree=['hijos1'])
cpp('seg rango abajo', 'int t[99],N=8; void add(int a,int b,int x){ a+=N; b+=N; while(a<=b){ if(a&1) t[a++]+=x; if(~b&1) t[b--]+=x; a>>=1; b>>=1; } } int main(){ add(1,2,3); }', t=['hijos1'])
cpp('seg recursivo', 'int t[99],a[9]; void build(int v,int l,int r){ if(l==r){ t[v]=a[l]; return; } int m=(l+r)/2; build(2*v,l,m); build(2*v+1,m+1,r); t[v]=t[2*v]+t[2*v+1]; } int main(){ build(1,0,7); for(int v=0;v<8;v++) a[v]++; }', t=['hijos1'], a=['-hijos1'])
cpp('criba', 'bool c[99]; int main(){ for(int i=2;i<99;i++) if(!c[i]) for(int j=2*i;j<99;j+=i) c[j]=true; }', c=['-hijos1'])
cpp('eventos', 'int main(){ vector<pair<int,int>> ev(20); for(int i=0;i<10;i++){ ev[2*i]={i,1}; ev[2*i+1]={i,2}; } sort(ev.begin(),ev.end()); for(int i=0;i<20;i++) cout<<ev[i].first; }', ev=['-hijos1'])
cpp('heap a mano', 'int h[99],n; void baja(int i){ while(2*i<=n){ int c=2*i; if(c+1<=n&&h[c+1]<h[c]) c++; if(h[i]<=h[c]) break; swap(h[i],h[c]); i=c; } } int main(){ baja(1); }', h=['hijos1'])
cpp('catalan', 'long long f[99]; int main(){ int n=5; f[0]=1; for(int i=1;i<20;i++) f[i]=f[i-1]*i; cout<<f[2*n]/f[n]/f[n]; }', f=['-hijos1'])
cpp('fenwick lb', 'int lb(int x){return x&-x;} int b[99]; void add(int i,int v){ for(;i<99;i+=lb(i)) b[i]+=v; } int sum(int i){ int s=0; for(;i>0;i-=lb(i)) s+=b[i]; return s; } int main(){ add(1,2); sum(3); }', b=['lowbit1'])
cpp('fenwick que baja con i &= i - 1', 'int b[99]; void add(int i,int v){ for(;i<99;i+=i&-i) b[i]+=v; } int sum(int i){ int s=0; for(;i;i&=i-1) s+=b[i]; return s; } int main(){ add(1,2); sum(3); }', b=['lowbit1', '-lowbit0'])
cpp('fenwick desde 0', 'int b[99]; void add(int i,int v){ for(;i<99;i|=i+1) b[i]+=v; } int sum(int i){ int s=0; for(;i>0;i&=i-1) s+=b[i-1]; return s; } int main(){ add(1,2); sum(3); }', b=['lowbit0', '-lowbit1'])
cpp('sumar dos listas de cifras no es una cola', 'struct B{ vector<int> d; B suma(const B& o){ B r; for(size_t i=0;i<d.size();i++) r.d.push_back(d[i]+o.d[i]); return r; } }; int main(){ B a,b; a.suma(b); }', **{"B.d": ["-cola_a_mano"]})
cpp('compresion', 'int main(){ int n=5; int a[9],b[9]; for(int i=0;i<n;i++) a[i]=lower_bound(b,b+n,a[i])-b; }', a=['-busca_raiz'])
cpp('consultas', 'int main(){ vector<vector<pair<int,int>>> q(9); vector<int> ans(9),a(9); q[3].push_back({1,2}); for(int r=0;r<9;r++) for(auto [l,id]:q[r]) ans[id]=a[r]+l; }', q=['filas_ajenas','-vecinos'])
cpp('adj con structs', 'struct A{int to,c;}; vector<A> g[9]; int d[9]; void dfs(int u,int p){ for(auto&e:g[u]) if(e.to!=p){ d[e.to]=d[u]+e.c; dfs(e.to,u);} } int main(){ g[1].push_back({2,3}); g[2].push_back({1,3}); dfs(1,0); }', g=['vecinos'])
cpp('adj por indice', 'vector<int> g[9]; bool vis[9]; void dfs(int u){ vis[u]=1; for(int i=0;i<(int)g[u].size();i++){ int v=g[u][i]; if(!vis[v]) dfs(v);} } int main(){ g[1].push_back(2); dfs(1); }', g=['vecinos'])
HEAP = "void baja(int i){ int l=izq(i), r=der(i), m=i; if(l<tam&&h[l]<h[m]) m=l; if(r<tam&&h[r]<h[m]) m=r; if(m!=i){ swap(h[i],h[m]); baja(m); } } void mete(int x){ h[tam++]=x; int i=tam-1; while(i&&h[padre(i)]>h[i]){ swap(h[i],h[padre(i)]); i=padre(i); } } int main(){ mete(3); baja(0); }"
cpp('hijos con funciones', "int h[99], tam; int izq(int i){ return 2*i+1; } int der(int i){ return (2 * i + 2); } int padre(int i){ return (i-1)/2; } " + HEAP, h=['hijos0', '-hijos1', {'vivo': {'desde': None, 'hasta': 'tam', 'incluido': False}}])
cpp('hijos con macros', "int h[99], tam;\n#define izq(i) ((i) * 2 + 1)   // hijo izquierdo\n#define der(i) 2*i+2\n#define padre(i) ((i-1)/2)\n" + HEAP, h=['hijos0'])
cpp('hijos con macros sin parámetros', "#define ls p<<1\n#define rs p<<1|1\nint t[99],a[9]; void hace(int p,int l,int r){ if(l==r){ t[p]=a[l]; return; } int m=(l+r)>>1; hace(ls,l,m); hace(rs,m+1,r); t[p]=t[ls]+t[rs]; } int main(){ hace(1,1,8); }", t=['hijos1'])
cpp('montículo con h[n--]', "int h[99],n; void mete(int x){ h[++n]=x; for(int i=n;i>1&&h[i]<h[i/2];i/=2) swap(h[i],h[i/2]); } int saca(){ int r=h[1]; h[1]=h[n--]; for(int i=1;2*i<=n;){ int c=2*i; if(c+1<=n&&h[c+1]<h[c]) c++; if(h[i]<=h[c]) break; swap(h[i],h[c]); i=c; } return r; } int main(){ mete(1); saca(); }", h=['hijos1', 'intercambia', {'vivo': {'desde': None, 'hasta': 'n', 'incluido': True}}])
cpp('montículo que compara u*2 y luego lo guarda', "int h[99],cnt; void baja(int u){ int t=u; if(u*2<=cnt&&h[u*2]<h[t]) t=u*2; if(u*2+1<=cnt&&h[u*2+1]<h[t]) t=u*2+1; if(u!=t){ swap(h[u],h[t]); baja(t); } } int main(){ for(int i=cnt/2;i;i--) baja(i); while(cnt){ cout<<h[1]; h[1]=h[cnt--]; baja(1); } }", h=['hijos1', {'vivo': {'desde': None, 'hasta': 'cnt', 'incluido': True}}])
cpp('la n de amontona solo vale ahí', "void amontona(int a[],int n,int i){\nint m=i,l=2*i+1,r=2*i+2;\nif(l<n&&a[l]>a[m]) m=l;\nif(r<n&&a[r]>a[m]) m=r;\nif(m!=i){ swap(a[i],a[m]); amontona(a,n,m); }\n}\nint main(){ int a[5]={},n=5; for(int i=n-1;i>0;i--){ swap(a[0],a[i]); amontona(a,i,0); } }", a=['hijos0', {'vivo': {'desde': None, 'hasta': 'n', 'incluido': False, 'lineas': [3, 16]}}])
cpp('las dos opciones de un 2-SAT no son hijos', "int grupo[99]; vector<int> g[99]; int main(){ int n=4; auto letra=[&](int x,int cual){ return x+cual; }; for(int x=0;x<n;x++) g[2*x+1].push_back(2*letra(x,1)); for(int x=0;x<n;x++){ if(grupo[2*x]==grupo[2*x+1]) return 0; cout<<letra(x,grupo[2*x+1]<grupo[2*x]); } }", grupo=['-hijos1', '-hijos0'])
cpp('lo que decide la fila no es la fila', "int main(){ vector<int> g[2]; int x[9]={3,1,2}; for(int i=0;i<9;i++) g[x[i]%2].push_back(x[i]); while(g[0].size()&&g[1].size()){ int a=g[0].back(); g[0].pop_back(); int b=g[1].back(); g[1].pop_back(); g[a>=b?0:1].push_back(abs(a-b)); } }", g=['-vecinos', 'fila_mengua'])
cpp('dos listas sueltas', "int main(){ vector<pair<int,int>> r[2]; for(int a=0,b=5;a<b;a++,b--) r[0].push_back({a,b}); for(int a=1,b=5;a<b;a++,b--) r[1].push_back({a,b}); for(int i=0;i<2;i++) for(auto [a,b]:r[i]) cout<<a<<b; }", r=['-vecinos', 'filas_ajenas'])
cpp('pila por un puntero', "struct P{int tope; int* v;}; void mete(P* s,int x){ s->v[++s->tope]=x; } int saca(P* s){ return s->v[s->tope--]; } int main(){ P p; mete(&p,1); saca(&p); }", **{'P.v': ['pila_a_mano', {'vivo': {'desde': None, 'hasta': 's.tope', 'incluido': True}}]})
cpp('pila en dos líneas', "int p[99],n=-1; void mete(int x){ n++; p[n]=x; } int saca(){ int x=p[n]; n--; return x; } int main(){ mete(1); saca(); }", p=['pila_a_mano', {'vivo': {'desde': None, 'hasta': 'n', 'incluido': True}}])
cpp('rellenar un array no es apilar', "int main(){ int a[9],b[9],k=0; for(int i=0;i<9;i++) a[i]=i; for(int i=0;i<9;i++) if(a[i]%2){ b[k]=a[i]; k++; } for(int i=8;i>=0;i--) a[i]=b[i%k]; }", a=['-pila_a_mano', '-cola_a_mano'], b=['-pila_a_mano', '-cola_a_mano'])
cpp('cola circular', "struct Cola{ int v[4],ini=0,fin=-1,tam=0; void mete(int x){ fin=(fin+1)%4; v[fin]=x; tam++; } int saca(){ int x=v[ini]; ini=(ini+1)%4; tam--; return x; } }; int main(){ Cola q; q.mete(1); q.saca(); }",
    **{'Cola.v': ['cola_a_mano', {'vivo': {'desde': 'ini', 'hasta': 'fin', 'incluido': True, 'vuelta': True, 'cuantos': 'tam'}}]})
cpp('hijos en una lista', "int main(){ int h[9]={3,1,2},n=3,i=0; while(true){ int m=i; for(int c:{2*i+1,2*i+2}) if(c<n&&h[c]<h[m]) m=c; if(m==i) break; swap(h[i],h[m]); i=m; } }", h=['hijos0', 'intercambia'])
python('pila en una clase', "class Pila:\n    def __init__(self):\n        self.v = [None] * 9\n        self.tope = -1\n    def mete(self, x):\n        self.tope += 1\n        self.v[self.tope] = x\n    def saca(self):\n        x = self.v[self.tope]\n        self.tope -= 1\n        return x\n",
       **{'Pila.v': ['pila_a_mano', {'vivo': {'desde': None, 'hasta': 'tope', 'incluido': True}}]})
python('cola circular', "class Cola:\n    def __init__(self, k):\n        self.k, self.v = k, [0] * k\n        self.ini = self.fin = 0\n    def mete(self, x):\n        self.v[self.fin] = x\n        self.fin = (self.fin + 1) % self.k\n    def saca(self):\n        x = self.v[self.ini]\n        self.ini = (self.ini + 1) % self.k\n        return x\n",
       **{'Cola.v': ['cola_a_mano', {'vivo': {'desde': 'ini', 'hasta': 'fin', 'incluido': False, 'vuelta': True}}]})
python('partir no es apilar', "def parte(a, lo, hi):\n    p, i = a[hi], lo - 1\n    for j in range(lo, hi):\n        if a[j] <= p:\n            i += 1\n            a[i], a[j] = a[j], a[i]\n    a[i + 1], a[hi] = a[hi], a[i + 1]\n    return i + 1\n", a=['-pila_a_mano', '-cola_a_mano', 'intercambia'])
python('un árbol por niveles', "a = [1, 2, 3, None, 4]\ndef baja(i):\n    if i < len(a) and a[i] is not None:\n        baja(2 * i + 1)\n        baja(2 * i + 2)\nbaja(0)\n", a=['hijos0', 'por_niveles'])
python('hijos en una tupla', "import random\ndef baja(h, i):\n    m = i\n    for c in (2 * i + 1, 2 * i + 2):\n        if c < len(h) and h[c] < h[m]:\n            m = c\n    if m != i:\n        h[i], h[m] = h[m], h[i]\n        baja(h, m)\n", h=['hijos0', '-por_niveles', 'intercambia'])
python('hijos con funciones', "def izq(i): return 2 * i + 1\ndef der(i):\n    return 2 * i + 2\npadre = lambda i: (i - 1) // 2\ndef baja(h, i, n):\n    m, l, r = i, izq(i), der(i)\n    if l < n and h[l] < h[m]: m = l\n    if r < n and h[r] < h[m]: m = r\n    if m != i:\n        h[i], h[m] = h[m], h[i]\n        baja(h, m, n)\nh = [3, 1, 2]\nbaja(h, 0, 3)\n", h=['hijos0', 'intercambia'])
python('una rejilla en una lista', "m = 4\ndef id(f, c): return f * m + c\ng = [0] * 12\nfor i in range(3):\n    for j in range(m):\n        g[id(i, j)] = i\n", g=['-hijos0'])
python('unir intervalos', 'v = sorted([(1, 3), (2, 5)])\nres = []\nfor l, r in v:\n    if res and l <= res[-1][1]:\n        res[-1][1] = max(res[-1][1], r)\n    else:\n        res.append([l, r])\n', v=['intervalos'], res=['intervalos'])
python('jefes', 'n = int(input())\njefe = [int(input()) for _ in range(n)]\nu = 0\nwhile u != -1:\n    u = jefe[u]\n', jefe=['salta', 'leida'])
python('la anterior de cada una no se lee de la entrada', 'a = [1, 2]\nant = [-1] * 2\nfor i in range(2):\n    for j in range(i):\n        if a[j] < a[i]:\n            ant[i] = j\ni = 1\nwhile i != -1:\n    i = ant[i]\n', ant=['salta', '-leida'])
python('dijkstra', 'import heapq\ng={1:[(2,3)]}\nd={1:0}\npq=[(0,1)]\nwhile pq:\n    w,u=heapq.heappop(pq)\n    for v,c in g[u]:\n        if w+c<d.get(v,99):\n            d[v]=w+c\n            heapq.heappush(pq,(d[v],v))\n', g=['vecinos'], pq=['heapq'])
python('kruskal', 'e=[(3,1,2)]\np=list(range(9))\ndef find(x):\n    while p[x]!=x:\n        p[x]=p[p[x]]\n        x=p[x]\n    return x\nfor w,a,b in sorted(e):\n    if find(a)!=find(b):\n        p[find(a)]=find(b)\n', p=['busca_raiz','comprime'], e=['aristas'])
python('trie', 't=[{}]\nfor s in ("ab","ac"):\n    u=0\n    for c in s:\n        if c not in t[u]:\n            t[u][c]=len(t)\n            t.append({})\n        u=t[u][c]\n', t=['crea_nodo','salta2'])
python('bfs', 'from collections import deque\ng=[[] for _ in range(9)]\ng[1].append(2)\nq=deque([1])\nvis={1}\nwhile q:\n    u=q.popleft()\n    for v in g[u]:\n        if v not in vis:\n            vis.add(v)\n            q.append(v)\n', g=['vecinos'])
python('grafo a medias', 'g=[[] for _ in range(9)]\nfor _ in range(3):\n    a,b=1,2\n    g[a].append(b)\n    g[b].append(a)\n', g=['vecinos'])

UF = "int p[9]; int find(int x){ return p[x]==x?x:p[x]=find(p[x]); } void une(int a,int b){ p[find(a)]=find(b); } "
cpp("bellman con el peso delante", "int main(){ vector<array<int,3>> e; vector<int> d(9,99); for(auto [w,a,b]:e) d[b]=min(d[b],d[a]+w); }", e=["aristas", {"aristas": {"campos": [[1], [2]], "nombres": ["a", "b"], "dirigida": True}}])
cpp("kruskal con pares", UF + "int main(){ vector<pair<int,pair<int,int>>> e; for(auto x:e) if(find(x.second.first)!=find(x.second.second)) une(x.second.first,x.second.second); }", e=[{"aristas": {"campos": [[1, 0], [1, 1]], "nombres": ["x.second.first", "x.second.second"], "dirigida": False}}])
cpp("kruskal por índice", UF + "struct E{int u,v,w;}; E e[99]; int main(){ int m=3; for(int i=0;i<m;i++) if(find(e[i].u)!=find(e[i].v)) une(e[i].u,e[i].v); }", e=[{"aristas": {"campos": [["u"], ["v"]], "nombres": ["e[i].u", "e[i].v"], "dirigida": False}}])
cpp("kruskal con get", UF + "int main(){ vector<tuple<int,int,int>> e; for(auto& t:e){ int a=get<1>(t),b=get<2>(t); if(find(a)!=find(b)) une(a,b); } }", e=[{"aristas": {"campos": [[1], [2]], "nombres": ["a", "b"], "dirigida": False}}])
cpp("los intervalos no son aristas", "int main(){ vector<pair<int,int>> v; int fin=0,n=0; for(auto [l,r]:v) if(l>=fin){ n++; fin=r; } }", v=["-aristas"])
cpp("casillas en una cola", "int main(){ vector<vector<char>> por(3,vector<char>(3,' ')); queue<pair<int,int>> q; q.push({0,0}); while(!q.empty()){ auto [i,j]=q.front(); q.pop(); if(por[i][j]=='x') continue; por[i][j]='x'; if(i<2) q.push({i+1,j}); } }", por=["-matriz"])
cpp("la i de otro bucle", "int main(){ int n=8; int a[9],bit[9]={}; for(int i=1;i<=n;i++) cin>>a[i]; for(int i=3;i<=n;i+=i&-i) bit[i]++; }", bit=["lowbit1"], a=["-lowbit1"])
cpp("intervalos ordenados por su final", "int main(){ vector<pair<int,int>> v; int fin=0,n=0; for(auto [r,l]:v) if(l>=fin){ n++; fin=r; } }", v=["intervalos", {"tramo": {"campos": [[1], [0]], "nombres": ["l", "r"], "raya": "fin"}}])
cpp("juntar intervalos", "struct T{int a,b;}; int main(){ vector<T> v; int fin=0; for(int i=0;i<3;i++){ if(v[i].a<=fin) fin=max(fin,v[i].b); else fin=v[i].b; } }", v=["intervalos", {"tramo": {"campos": [["a"], ["b"]], "nombres": ["v[i].a", "v[i].b"], "raya": "fin"}}])
cpp("el mayor no es un intervalo", "int main(){ vector<pair<int,int>> v; int m=0; for(auto [a,b]:v) if(b>m) m=b; }", v=["-intervalos"])
cpp("la mochila tampoco", "int main(){ vector<pair<int,int>> v; vector<int> dp(9); for(auto [w,c]:v) for(int j=8;j>=w;j--) dp[j]=max(dp[j],dp[j-w]+c); }", v=["-aristas"])
cpp("matriz de adyacencia", "int g[9][9]; bool vis[9]; int n; void dfs(int u){ vis[u]=1; for(int v=0;v<n;v++) if(g[u][v]&&!vis[v]) dfs(v); } int main(){ dfs(1); }", g=["matriz"])
cpp("floyd no es una matriz de adyacencia", "int d[9][9]; int main(){ int n=3,a=1,b=2,w=3; d[a][b]=w; d[b][a]=w; for(int k=0;k<n;k++) for(int i=0;i<n;i++) for(int j=0;j<n;j++) d[i][j]=min(d[i][j],d[i][k]+d[k][j]); }", d=["-matriz"])
cpp("un mapa tampoco", "char g[9][9]; void dfs(int x,int y){ g[x][y]=1; dfs(x+1,y); dfs(x,y+1); } int main(){ dfs(0,0); }", g=["-matriz"])
cpp("arista con campos", "struct E{int hacia,w;}; vector<E> g[9]; int d[9]; int main(){ g[1].push_back({2,3}); int u=1; for(auto& e:g[u]) d[e.hacia]=d[u]+e.w; }", g=["vecinos", {"campo": "hacia"}])
cpp("tabla hash", "int h(int x){ return x%7; } int main(){ vector<list<int>> t(7); vector<int> u[7],w[9]; int x=5,i=x%7; t[h(x)].push_back(x); u[x%7].push_back(x); w[i].push_back(3); }", t=["cubetas"], u=["cubetas"], w=["cubetas"])
cpp("letras", "int main(){ string s=\"ab\"; int cnt[26]={},to[9][26]={},f[9]={}; int u=0; for(char c:s){ cnt[c-'a']++; int k=c-'a'; u=to[u][k]; f[u]++; } }", cnt=[{"letra": "a"}], to=[{"letra": "a"}], f=[{"letra": None}])
cpp("letras en las filas", "int main(){ string s=\"ab\"; vector<vector<int>> pos(26),ady(26); int pre[26][9]={},cnt[27]={}; for(int i=0;i<2;i++){ pos[s[i]-'a'].push_back(i); ady[s[0]-'a'].push_back(s[1]-'a'); pre[s[i]-'a'][i+1]++; cnt[s[i]-'a'+1]++; } for(int v:ady[0]) cout<<pos[v].size(); }",
    pos=["filas_ajenas", {"letra_fila": "a", "letra": None}], ady=["-filas_ajenas", {"letra_fila": "a"}], pre=[{"letra_fila": "a", "letra": None}], cnt=[{"letra": "`", "letra_fila": None}])
python("letras en las filas", "s='ab'\npos=[[] for _ in range(26)]\nfor i,c in enumerate(s): pos[ord(c)-97].append(i)", pos=["filas_ajenas", {"letra_fila": "a"}])
python("aristas por posición", "e=[]\nd=[0]*9\nfor x in e:\n    d[x[1]]=min(d[x[1]],d[x[0]]+x[2])\n", e=[{"aristas": {"campos": [[0], [1]], "nombres": ["x[0]", "x[1]"], "dirigida": True}}])
python("polígono", "p=[(0,0),(1,0),(1,1)]\nn=3\ns=0\nfor i in range(n):\n    s+=p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1]\nq=[1,2]\nfor i in range(2):\n    s+=q[i]-q[(i+1)%2]\n", p=["geometria"], q=["seguidos", "da_la_vuelta"])

D = "vector<int> ady[9];\n"
cpp("visto con otro nombre", D + "bool pasado[9]; void dfs(int u){ pasado[u]=true; for(int v:ady[u]) if(!pasado[v]) dfs(v); } int main(){ ady[1].push_back(2); dfs(1); }", ady=[{"visto": {"lista": "pasado", "vacio": 0}, "grupo": None}])
cpp("visto: distancia", D + "int lejos[9]; int main(){ memset(lejos,-1,sizeof lejos); queue<int> c; c.push(0); lejos[0]=0; while(!c.empty()){ int a=c.front(); c.pop(); for(int b:ady[a]) if(lejos[b]==-1){ lejos[b]=lejos[a]+1; c.push(b); } } }", ady=[{"visto": {"lista": "lejos", "vacio": -1}, "grupo": None}])
cpp("visto: Dijkstra", "vector<pair<int,int>> ady[9]; int main(){ vector<long long> c(9,1e18); int u=1; for(auto [v,w]:ady[u]) if(c[u]+w<c[v]) c[v]=c[u]+w; c[ady[1][0].first]=0; }", ady=[{"visto": {"lista": "c", "vacio": None}}])
cpp("el grado no es una marca", D + "int g[9]; int main(){ queue<int> q; int u=1; q.push(u); u=q.front(); for(int v:ady[u]) if(--g[v]==0) q.push(v); for(int v=0;v<9;v++) if(g[v]==0) q.push(v); }", ady=[{"visto": None, "grupo": None}])
cpp("números de arista", "struct E{int v,c;}; vector<E> es; vector<int> ady[9]; int h[9]; int dfs(int u){ for(int i:ady[u]){ auto [v,c]=es[i]; if(c==0||h[v]!=h[u]+1) continue; dfs(v); } return 0; } int main(){ ady[1].push_back(es.size()); es.push_back({2,3}); dfs(1); }",
    ady=["vecinos", {"aristas_en": "es", "campo": 0}])
cpp("números de arista, sin nombre", "struct E{int ve,c;}; vector<E> es; vector<vector<int>> ady; vector<int> h; int main(){ int u=1; for(int i:ady[u]) if(h[es[i].ve]==-1) h[es[i].ve]=h[u]+1; }", ady=["vecinos", {"aristas_en": "es", "campo": "ve"}])
cpp("lo que aún cabe en cada arista", "struct E{int a,queda;}; vector<E> es; vector<int> ady[9]; bool vis[9]; bool va(int u){ vis[u]=true; for(int i:ady[u]){ int v=es[i].a; if(es[i].queda&&!vis[v]&&va(v)){ es[i].queda--; es[i^1].queda++; return true; } } return false; } int main(){ ady[1].push_back(es.size()); es.push_back({2,3}); va(1); }",
    ady=["vecinos", {"aristas_en": "es", "campo": "a", "capacidad": "queda", "flujo": None}])
cpp("el camino guarda por qué arista se llegó", "struct E{int a,sitio;}; vector<E> es; vector<int> ady[9]; int por[9]; int main(){ ady[1].push_back(es.size()); es.push_back({2,3}); queue<int> q; q.push(1); while(!q.empty()){ int u=q.front(); q.pop(); for(int i:ady[u]){ auto [v,sitio]=es[i]; if(sitio&&!por[v]){ por[v]=i; q.push(v); } } } for(int v=2;v!=1;v=es[por[v]^1].a){ es[por[v]].sitio--; es[por[v]^1].sitio++; } }",
    ady=["vecinos", {"aristas_en": "es", "campo": 0, "capacidad": "sitio"}])
cpp("una ventana de ancho fijo", "int main(){ vector<int> v(9); map<int,int> c; int k=3,s=0;\nfor(int i=0;i<9;i++){\ns+=v[i]; c[v[i]]++;\nif(i>=k){\ns-=v[i-k];\nint sale=v[i-k];\nc[sale]--; } } }", v=[{"ventana": {"desde": "i-k+1", "hasta": "i"}}])
cpp("una ventana con dos punteros", "int main(){ vector<int> v(9); int s=0,l=0,x=5;\nfor(int r=0;r<9;r++){\ns+=v[r];\nwhile(s>x)\ns-=v[l++];\n} }", v=[{"ventana": {"desde": "l", "hasta": "r"}}])
cpp("una ventana que se mide", "int main(){ vector<int> v(9); map<int,int> u; int l=0,m=0;\nfor(int r=0;r<9;r++){\nif(u.count(v[r])) l=max(l,u[v[r]]+1);\nu[v[r]]=r;\nm=max(m,r-l+1); } }", v=[{"ventana": {"desde": "l", "hasta": "r"}}])
cpp("ni una mochila ni un prefijo son ventanas", "int main(){ vector<int> dp(99),h(99); int w=3,m=4; long long t=0;\nfor(int i=w;i<99;i++)\ndp[i]=max(dp[i],dp[i-w]+1);\nfor(int i=0;i+m<99;i++)\nif(h[i+m]-h[i]==5) t++;\nfor(int s=0;s<9;s++){\nt+=dp[s-w];\ndp[s]++; } }",
    dp=[{"ventana": None}], h=[{"ventana": None}])
cpp("una búsqueda binaria no es una ventana", "int main(){ vector<int> v(9); int l=0,r=8;\nwhile(r-l+1>1){\nint m=(l+r)/2;\nif(v[m]<v[r]) r=m;\nelse l=m+1; } }", v=[{"ventana": None}])
cpp("rectas en pares, con una función", "long long en(pair<int,int> r,int x){ return r.first*x+r.second; } int main(){ vector<pair<int,int>> h={{1,2}}; vector<int> q={3}; int i=0; cout<<en(h[i],q[0]); }", h=["rectas", {"rectas": {"campos": [0, 1], "x": "x"}}])
cpp("rectas en pares, sin función", "int main(){ vector<pair<int,int>> h={{1,2}}; int x=3; for(int i=0;i<1;i++) x=max(x,h[i].first*x+h[i].second); auto [m,b]=h[0]; cout<<m*x+b; }", h=["rectas", {"rectas": {"campos": [0, 1], "x": "x"}}])
cpp("un punto no es una recta", "int main(){ vector<pair<int,int>> h={{1,2}}; int k=5; for(int i=0;i<1;i++) cout<<h[i].first*k+h[i].first<<h[i].first*h[i].second; }", h=["-rectas"])
cpp("cuánto cabe y cuánto pasa", "struct E{int a,max_,pasa;}; vector<E> es; vector<int> ady[9]; int va(int u,int x){ for(int i:ady[u]) if(es[i].max_-es[i].pasa>0){ int d=va(es[i].a,x); es[i].pasa+=d; es[i^1].pasa-=d; return d; } return 0; } int main(){ ady[1].push_back(es.size()); es.push_back({2,3,0}); va(1,9); }",
    ady=[{"capacidad": "max_", "flujo": "pasa"}])
cpp("sumar tamaños al unir no dice hacia dónde va la arista", "int main(){ vector<array<int,3>> es(3); vector<int> padre(9),tam(9,1); auto raiz=[&](int u){ while(padre[u]!=u) u=padre[u]; return u; }; for(auto [w,a,b]:es){ a=raiz(a); b=raiz(b); if(a==b) continue; padre[a]=b; tam[b]+=tam[a]; } }", es=["aristas", {"aristas": {"campos": [[1], [2]], "nombres": ["a", "b"], "dirigida": False}}])
cpp("contar caminos sí", "int main(){ vector<pair<int,int>> es(3); vector<int> van(9); for(auto [a,b]:es) van[b]+=van[a]; }", es=["aristas", {"aristas": {"campos": [[0], [1]], "nombres": ["a", "b"], "dirigida": True}}])
cpp("el mismo nombre, vecino en un bucle y vértice en otro", "vector<pair<int,int>> ady[9]; vector<int> g[9]; int d[9]; int main(){ int a,b,c; cin>>a>>b>>c; ady[a].push_back({b,c}); priority_queue<pair<int,int>> q; q.push({0,1}); while(!q.empty()){ auto [k,x]=q.top(); q.pop(); for(auto [i,w]:ady[x]) if(d[x]+w<d[i]){ d[i]=d[x]+w; q.push({-d[i],i}); } } for(int i=1;i<9;i++) for(auto [j,w]:ady[i]) if(d[j]==d[i]+w) g[i].push_back(j); }", ady=["vecinos"])
cpp("de qué tiendas ha llegado algo", "vector<pair<int,int>> llegan[9]; queue<pair<int,int>> q; void llega(int u,int t,int d){ for(auto [x,y]:llegan[u]) if(x==t) return; llegan[u].push_back({t,d}); q.push({u,t}); } int main(){ llega(1,1,0); while(!q.empty()){ auto [u,t]=q.front(); q.pop(); int d=0; for(auto [x,y]:llegan[u]) if(x==t) d=y; llega(u+1,t,d+1); } }", llegan=["filas_ajenas", "-vecinos"])
cpp("consultas con su número", "vector<pair<int,int>> en[9]; long long pre[9],r[9]; int main(){ for(int i=1;i<9;i++) for(auto [b,k]:en[i]) r[k]=pre[b]-pre[i-1]; }", en=["-vecinos", "filas_ajenas"])
cpp("dos campos en la misma llamada no son una arista", "struct N{long long s,p,q;}; N st[99]; void pon(int p,int l,int r,long long a,long long b){ st[p].s+=a*(r-l+1)+b; st[p].p+=a; st[p].q+=b; } void baja(int p,int l,int r){ int m=(l+r)/2; pon(2*p,l,m,st[p].p,st[p].q); pon(2*p+1,m+1,r,st[p].p+st[p].q,st[p].q); st[p].p=st[p].q=0; } int main(){ pon(1,0,3,1,1); baja(1,0,3); }", st=["-aristas"])
cpp("consultas por número", "vector<int> qs[9]; vector<pair<int,int>> q; int r[9]; int main(){ for(int i=0;i<9;i++) for(int k:qs[i]) r[k]=q[k].first+i; }", qs=["-vecinos", {"aristas_en": None}])
cpp("cadenas pesadas", "int cab[9],pad[9]; int main(){ int a=5; while(cab[a]!=cab[0]) a=pad[cab[a]]; }", cab=["-salta"], pad=["-salta"])
cpp("pila en un array", "int st[99],n=0; int main(){ st[n++]=3; while(n>0) cout<<st[--n]; }", st=["pila_a_mano", {"vivo": {"desde": None, "hasta": "n", "incluido": False}}])
cpp("pila que empieza en 1", "int st[99],t=0; int main(){ st[++t]=3; while(t) t--; }", st=["pila_a_mano", {"vivo": {"desde": "1", "hasta": "t", "incluido": True}}])
cpp("cola en un array", "int c[99],h=0,t=0; int main(){ c[t++]=1; while(h<t){ int u=c[h++]; if(u<5) c[t++]=u+1; } }", c=["cola_a_mano", {"vivo": {"desde": "h", "hasta": "t", "incluido": False}}])
cpp("una lista que se recorre mientras crece", D + "int main(){ vector<int> ord{1},d(9,-1); d[1]=0; for(int i=0;i<(int)ord.size();i++){ int u=ord[i]; for(int v:ady[u]) if(d[v]<0){ d[v]=d[u]+1; ord.push_back(v); } } }", ord=["cola_a_mano", {"vivo": {"desde": "i+1", "hasta": None}}], ady=[{"esperan": {"ord": [[]]}, "visto": {"lista": "d"}}])
cpp("un DFS con la pila en un array", D + "int st[99],top; bool vis[99]; int main(){ st[++top]=1; vis[1]=true; while(top){ int u=st[top--]; for(int v:ady[u]) if(!vis[v]){ vis[v]=true; st[++top]=v; } } }", st=["pila_a_mano", {"vivo": {"desde": "1", "hasta": "top", "incluido": True}}], ady=[{"esperan": {"st": [[]]}}])
cpp("cada recorrido lo apunta en su lista", D + "bool vis[9]; int d[9]; void dfs(int u){ vis[u]=true; for(int v:ady[u]) if(!vis[v]) dfs(v); } void bfs(int s){ queue<int> q; q.push(s); d[s]=1; while(!q.empty()){ int u=q.front(); q.pop(); for(int v:ady[u]) if(d[v]==0){ d[v]=d[u]+1; q.push(v); } } } int main(){ dfs(1); bfs(1); }", ady=[{"vistos_en": ["d", "vis"]}])
cpp("cola monótona", "int c[99],a[99],l=1,r=0; int main(){ for(int i=0;i<9;i++){ while(l<=r&&a[c[r]]>a[i]) r--; c[++r]=i; if(c[l]<=i-3) l++; } }", c=["cola_a_mano", {"vivo": {"desde": "l", "hasta": "r", "incluido": True}}])
cpp("rellenar no es apilar", "int a[99],k=0; int main(){ for(int i=0;i<9;i++) if(i%2) a[k++]=i; for(int i=0;i<k;i++) cout<<a[i]; }", a=["-pila_a_mano", "-cola_a_mano"])
cpp("aristas de un tipo propio", "struct Via{int a,b,w;}; vector<Via> v; int d[9]; int main(){ for(const Via& e : v) if(d[e.a]+e.w<d[e.b]) d[e.b]=d[e.a]+e.w; }", v=["aristas", {"aristas": {"campos": [["a"], ["b"]], "nombres": ["e.a", "e.b"], "dirigida": True}}])
cpp("grupos: componentes", D + "int de[9]; void dfs(int u,int k){ de[u]=k; for(int v:ady[u]) if(!de[v]) dfs(v,k); } int main(){ int k=0; for(int u=0;u<9;u++) if(!de[u]) dfs(u,++k); }", ady=[{"visto": {"lista": "de", "vacio": 0}, "grupo": "de"}])
cpp("grupos: dos colores", D + "int c[9]; void dfs(int u){ for(int v:ady[u]) if(!c[v]){ c[v]=3-c[u]; dfs(v); } } int main(){ c[0]=1; dfs(0); }", ady=[{"grupo": "c"}])
cpp("la profundidad no es un grupo", D + "int h[9]; void dfs(int u,int p,int d){ h[u]=d; for(int v:ady[u]) if(v!=p) dfs(v,u,d+1); } int main(){ dfs(0,0,0); }", ady=[{"grupo": None}])
cpp("el padre y el reloj no son grupos", D + "int pa[9],ent[9],sal[9],t=0; void dfs(int u,int p){ pa[u]=p; ent[u]=++t; for(int v:ady[u]) if(v!=p) dfs(v,u); sal[u]=t; } int main(){ dfs(0,0); }", ady=[{"grupo": None}])
cpp("grupos: cadenas", D + "int pa[9],cab[9]; void corta(int u,int c){ cab[u]=c; for(int v:ady[u]) if(v!=pa[u]) corta(v,v>3?c:v); } void c2(int u,int c){ cab[u]=c; for(int v:ady[u]) if(v!=pa[u]) c2(v,c); } int main(){ corta(0,0); c2(0,0); }", ady=[{"grupo": "cab"}])
cpp("dos recorridos", D + "vector<int> rev[9]; bool vis[9]; int cc[9]; void d1(int u){ vis[u]=1; for(int v:ady[u]) if(!vis[v]) d1(v); } void d2(int u,int k){ cc[u]=k; for(int v:rev[u]) if(!cc[v]) d2(v,k); } int main(){ d1(0); d2(0,1); }",
    ady=[{"visto": {"lista": "vis", "vacio": 0}}], rev=[{"visto": {"lista": "cc", "vacio": 0}, "grupo": "cc"}])
python("visto en un set", "ady = {1: [2], 2: [1]}\ndentro = {1}\ncola = [1]\nwhile cola:\n    u = cola.pop()\n    for v in ady[u]:\n        if v not in dentro:\n            dentro.add(v)\n            cola.append(v)\n", ady=[{"visto": {"lista": "dentro", "vacio": "fuera"}}])
python("visto en una lista", "ady = [[1], [0]]\nya = [False] * 2\ndef dfs(u):\n    ya[u] = True\n    for v in ady[u]:\n        if not ya[v]:\n            dfs(v)\ndfs(0)\n", ady=[{"visto": {"lista": "ya", "vacio": 0}}])

# Lo que parece una cosa y es otra: todo salió de leer programas de gente distinta
cpp("la i de otro bucle no dice hasta dónde llega un árbol", "int st[99],a[99],n; void haz(int i,int l,int r){ if(l==r){ st[i]=a[l]; return; } int m=(l+r)/2; haz(2*i+1,l,m); haz(2*i+2,m+1,r); st[i]=min(st[2*i+1],st[2*i+2]); } int main(){ cin>>n; for(int i=0;i<n;i++) cin>>a[i]; haz(0,0,n-1); cout<<st[0]; }", st=["hijos0", {"vivo": None}])
cpp("recorrer hacia atrás no es sacar de una pila", "int t[99]; int main(){ int i=8; for(int x:{3,1,2}) t[i++]=x; for(int i=7;i>0;--i) t[i]=t[2*i]+t[2*i+1]; }", t=["hijos1", "-pila_a_mano", {"vivo": None}])
cpp("tabla de saltos en dos pasos", "int up[9][5]; int sube(int v,int k){ for(int i=0;i<5;i++) if(k>>i&1) v=up[v][i]; return v; } int main(){ for(int k=1;k<5;k++) for(int v=1;v<9;v++){ int m=up[v][k-1]; if(m) up[v][k]=up[m][k-1]; } cout<<sube(5,3); }", up=["salto_binario", "-crea_nodo", {"junta": None}])
cpp("padre y salto llevan los dos hacia arriba", D + "int pa[9],sal[9],h[9]; void dfs(int u){ for(int v:ady[u]){ h[v]=h[u]+1; pa[v]=u; sal[v]=u; if(h[u]-h[sal[u]]==1) sal[v]=sal[sal[u]]; dfs(v); } } int main(){ dfs(1); int u=5,k=3; while(k>0){ if(h[u]-h[sal[u]]<=k){ k-=h[u]-h[sal[u]]; u=sal[u]; } else { k--; u=pa[u]; } } }", pa=[{"junta": None}], sal=[{"junta": None}])
cpp("el menor de cada lado", "int h[9],l[9],r[9]; int main(){ for(int i=1;i<8;i++){ int j=i-1; while(h[j]>=h[i]) j=l[j]; l[i]=j; } for(int i=7;i;i--){ int j=i+1; while(h[j]>=h[i]) j=r[j]; r[i]=j; } }", l=[{"junta": None}], r=[{"junta": None}])
cpp("volver por el padre", D + "int pa[9]; bool vis[9]; vector<int> cic; bool dfs(int u){ vis[u]=true; for(int v:ady[u]){ if(!vis[v]){ pa[v]=u; if(dfs(v)) return true; } else { int x=u; while(x!=v){ cic.push_back(x); x=pa[x]; } return true; } } return false; } int main(){ dfs(1); }", pa=[{"junta": None}])
cpp("un árbol persistente, con los hijos en una variable", "struct N{int l,r,s;}; vector<N> t(1); int pon(int v,int a,int b,int x){ int p=t.size(); t.push_back(t[v]); t[p].s++; if(a==b) return p; int m=(a+b)/2; if(x<=m){ int h=pon(t[v].l,a,m,x); t[p].l=h; } else { int h=pon(t[v].r,m+1,b,x); t[p].r=h; } return p; } int main(){ int z=pon(0,1,8,3); z=pon(z,1,8,6); }", t=[{"aristas": None}])
cpp("un trie que pide los nodos a una función", "vector<array<int,26>> to; int nodo(){ to.push_back({}); return to.size()-1; } void mete(string s){ int u=0; for(char c:s){ int i=c-'a'; if(!to[u][i]){ int v=nodo(); to[u][i]=v; } u=to[u][i]; } } int main(){ nodo(); mete(\"ab\"); }", to=["crea_nodo", "salta2", {"junta": None}])
cpp("un trie con otro nombre para la casilla", "int to[99][26],n=1; void mete(string s){ int u=0; for(char c:s){ int& v=to[u][c-'a']; if(!v) v=n++; u=v; } } int main(){ mete(\"ab\"); }", to=["crea_nodo", "salta2"])
cpp("puntos, se llamen como se llamen las coordenadas", "struct P{ long long u,v; }; long long f(P a,P b,P c){ return (b.u-a.u)*(c.v-a.v)-(b.v-a.v)*(c.u-a.u); } int main(){ vector<P> w(3); cout<<f(w[0],w[1],w[2]); }", w=["geometria"])
python("un polígono con otros nombres", "p = [(1, 1), (4, 2), (3, 5)]\ns = 0\nfor i in range(3):\n    a, b = p[i]\n    c, d = p[(i + 1) % 3]\n    s += a * d - c * b\n", p=["geometria"])
python("lo mismo, con zip", "p = [(1, 1), (4, 2), (3, 5)]\ns = 0\nfor (a, b), (c, d) in zip(p, p[1:] + p[:1]):\n    s += a * d - b * c\n", p=["geometria"])
python("un determinante no son puntos", "m = [[1, 2], [3, 4]]\na, b = m[0]\nc, d = m[1]\nprint(a * d - b * c)\n", m=["-geometria"])
python("ni una cuenta cualquiera con parejas", "p = [(1, 1), (4, 2), (3, 5)]\ns = 0\nfor i in range(2):\n    a, b = p[i]\n    c, d = p[i + 1]\n    s += a * c - b * d\n", p=["-geometria"])
cpp("en un método, un campo suyo es una variable más", "struct Q{ int sig[9][26],en[9],nodos=1,ultimo=1; void mete(int c){ int p=ultimo; while(p>5) p=en[p]; if(!sig[p][c]){ int v=++nodos; sig[p][c]=v; } ultimo=sig[p][c]; } }; int main(){ static Q q; q.mete(3); }", **{"Q.sig": ["crea_nodo", "salta2"]})
python("en una clase de Python, igual", "class Q:\n    def __init__(self):\n        self.sig = [[0] * 26 for _ in range(9)]\n        self.en = [0] * 9\n        self.nodos = self.ultimo = 1\n    def mete(self, c):\n        p = self.ultimo\n        while p > 5:\n            p = self.en[p]\n"
       "        if not self.sig[p][c]:\n            self.nodos += 1\n            self.sig[p][c] = self.nodos\n        self.ultimo = self.sig[p][c]\nQ().mete(3)\n", **{"Q.sig": ["crea_nodo", "salta2"]})
cpp("union-find con otro nombre para la casilla", "int p[9]; int raiz(int x){ int& y=p[x]; if(y==x) return x; return y=raiz(y); } int main(){ p[raiz(1)]=raiz(2); }", p=["busca_raiz", "raiz_igual", "salta"])
cpp("lo mismo, con structs y dos iguales", "struct N{ int sig[26]; }; vector<N> t(1); void mete(string s){ int u=0; for(char c:s){ auto &v=t[u].sig[c-'a']; if(v==0){ u=v=t.size(); t.push_back({}); } else u=v; } } int main(){ mete(\"ab\"); }", t=["crea_nodo", "salta2"])
cpp("autómata de sufijos en arrays", "int sig[99][26],en[99],la[99],tot=1,ul=1; void mete(int c){ int p=ul,np=ul=++tot; la[np]=la[p]+1; for(;p&&!sig[p][c];p=en[p]) sig[p][c]=np; if(!p){ en[np]=1; return; } int q=sig[p][c]; if(la[q]==la[p]+1){ en[np]=q; return; } int nq=++tot; la[nq]=la[p]+1; memcpy(sig[nq],sig[q],sizeof sig[q]); en[nq]=en[q]; en[q]=en[np]=nq; for(;p&&sig[p][c]==q;p=en[p]) sig[p][c]=nq; } int main(){ mete(0); mete(1); }", sig=["crea_nodo", "salta2", {"junta": None}])

# Las mil maneras de escribir una arista con peso y de recorrer los vecinos. `campo`: qué parte es el vértice, si no es la primera
DIJ = "TIPO g[9]; int d[9]; int main(){ g[1].push_back({3,2}); priority_queue<pair<int,int>,vector<pair<int,int>>,greater<>> q; q.push({0,1}); while(!q.empty()){ auto [w,u]=q.top(); q.pop(); if(w>d[u]) continue; BUCLE } }"
for titulo, tipo, bucle, campo, sigue in (
        ("(a quién, peso)", "vector<pair<int,int>>", "for(auto [v,c]:g[u]) if(d[v]>w+c){ d[v]=w+c; q.push({d[v],v}); }", None, ["u", "v"]),
        ("(peso, a quién)", "vector<pair<int,int>>", "for(auto [c,v]:g[u]) if(d[v]>w+c){ d[v]=w+c; q.push({d[v],v}); }", 1, ["u", "v"]),
        ("e.second", "vector<pair<int,int>>", "for(auto e:g[u]) if(d[e.second]>w+e.first){ d[e.second]=w+e.first; q.push({d[e.second],e.second}); }", 1, ["e.second", "u"]),
        ("v = e.second", "vector<pair<int,int>>", "for(auto &e:g[u]){ int v=e.second,c=e.first; if(d[v]>w+c){ d[v]=w+c; q.push({d[v],v}); } }", 1, ["u", "v"]),
        ("g[u][i].second", "vector<pair<int,int>>", "for(int i=0;i<g[u].size();i++) if(d[g[u][i].second]>w+g[u][i].first){ d[g[u][i].second]=w+g[u][i].first; q.push({d[g[u][i].second],g[u][i].second}); }", 1, ["g[u][i].second", "u"]),
        ("e[1]", "vector<array<int,2>>", "for(auto &e:g[u]) if(d[e[1]]>w+e[0]){ d[e[1]]=w+e[0]; q.push({d[e[1]],e[1]}); }", 1, ["e[1]", "u"]),
        ("get<1>(e)", "vector<tuple<int,int>>", "for(auto &e:g[u]) if(d[get<1>(e)]>w+get<0>(e)){ d[get<1>(e)]=w+get<0>(e); q.push({d[get<1>(e)],get<1>(e)}); }", 1, ["get<1>(e)", "u"]),
        ("con un iterador", "vector<pair<int,int>>", "for(auto it=g[u].begin();it!=g[u].end();++it){ int v=it->second; if(d[v]>w+it->first){ d[v]=w+it->first; q.push({d[v],v}); } }", 1, ["u", "v"]),
        ("struct con el peso delante", "struct A{int c,a;}; vector<A>", "for(auto &e:g[u]) if(d[e.a]>w+e.c){ d[e.a]=w+e.c; q.push({d[e.a],e.a}); }", "a", ["e.a", "u"]),
        ("struct con su número", "struct A{int id,a,c;}; vector<A>", "for(auto [k,v,c]:g[u]) if(d[v]>w+c){ d[v]=w+c; q.push({d[v],v}); }", 1, ["u", "v"])):
    cpp(titulo, DIJ.replace("TIPO", tipo).replace("BUCLE", bucle), g=["vecinos", "-filas_ajenas", {"campo": campo, "visto": {"lista": "d"}, "esperan": {"q": [[1]]}, "recorre": sigue}])
DFS = "vector<int> g[9]; bool vis[9]; void dfs(int u){ vis[u]=true; BUCLE } int main(){ g[1].push_back(2); dfs(1); }"
cpp("g[u][i] sin guardarlo", DFS.replace("BUCLE", "for(int i=0;i<g[u].size();i++) if(!vis[g[u][i]]) dfs(g[u][i]);"), g=["vecinos", {"campo": None, "visto": {"lista": "vis"}, "recorre": ["g[u][i]", "u", "-i"]}])
cpp("*it", DFS.replace("BUCLE", "for(auto it=g[u].begin();it!=g[u].end();it++) if(!vis[*it]) dfs(*it);"), g=["vecinos", {"visto": {"lista": "vis"}, "recorre": ["*it", "u"]}])
cpp("at()", DFS.replace("BUCLE", "for(int v:g.at(u)) if(!vis.at(v)) dfs(v);").replace("vector<int> g[9]; bool vis[9]", "vector<vector<int>> g(9); vector<bool> vis(9)"), g=["vecinos", {"visto": {"lista": "vis"}, "recorre": ["u", "v"]}])
cpp("un set de cola de prioridad", "vector<pair<int,int>> g[9]; int d[9]; int main(){ g[1].push_back({2,3}); set<pair<int,int>> q; q.insert({0,1}); while(!q.empty()){ auto [w,u]=*q.begin(); q.erase(q.begin()); for(auto [v,c]:g[u]) if(d[v]>w+c){ q.erase({d[v],v}); d[v]=w+c; q.insert({d[v],v}); } } }", g=["vecinos", {"esperan": {"q": [[1]]}}])
cpp("consultas, y no vecinos: (número, desde dónde)", "int main(){ int n=3; vector<vector<pair<int,int>>> c(n); vector<int> pre(n),res(n); c[0].push_back({1,2}); for(int i=0;i<n;i++) for(auto [k,b]:c[i]) res[k]=pre[i]-pre[b]; }", c=["-vecinos"])
cpp("consultas sin nombre para cada parte", "int main(){ int n=3; vector<vector<array<int,2>>> c(n); vector<int> pre(n),res(n); c[0].push_back({1,2}); for(int i=0;i<n;i++) for(auto &q:c[i]) res[q[0]]=pre[i]-pre[q[1]]; }", c=["-vecinos"])
python("e[0] y e[1]", "from collections import deque\ng = [[] for _ in range(9)]\ng[1].append([2, 5])\nd = [99] * 9\nd[1] = 0\nq = deque([1])\nwhile q:\n    u = q.popleft()\n    for e in g[u]:\n        if d[u] + e[1] < d[e[0]]:\n            d[e[0]] = d[u] + e[1]\n            q.append(e[0])\n", g=["vecinos", {"campo": None, "visto": {"lista": "d"}, "recorre": ["e[0]", "u"]}])
python("(peso, a quién)", "import heapq\ng = [[] for _ in range(9)]\ng[1].append((5, 2))\nd = [99] * 9\nq = [(0, 1)]\nwhile q:\n    w, u = heapq.heappop(q)\n    for c, v in g[u]:\n        if w + c < d[v]:\n            d[v] = w + c\n            heapq.heappush(q, (d[v], v))\n", g=["vecinos", {"campo": 1, "recorre": ["u", "v", "-c"]}])


python("for u in cola, que crece", "g = [[] for _ in range(9)]\ng[1].append(2)\nvistos = {1}\ncola = [1]\nfor u in cola:\n    for v in g[u]:\n        if v not in vistos:\n            vistos.add(v)\n            cola.append(v)\n", cola=["cola_a_mano", {"vivo": {"bucle": 5}}], g=[{"esperan": {"cola": [[]]}, "visto": {"lista": "vistos", "vacio": "fuera"}}])
python("while i < len(cola)", "g = [[] for _ in range(9)]\ng[1].append(2)\nd = [-1] * 9\ncola = [1]\ni = 0\nwhile i < len(cola):\n    u = cola[i]\n    i += 1\n    for v in g[u]:\n        if d[v] == -1:\n            d[v] = d[u] + 1\n            cola.append(v)\n", cola=["cola_a_mano", {"vivo": {"desde": "i", "hasta": None}}], g=[{"esperan": {"cola": [[]]}}])
python("en una clase, con self", "class G:\n    def __init__(self, n):\n        self.ady = [[] for _ in range(n)]\n        self.vis = [False] * n\n    def une(self, a, b):\n        self.ady[a].append(b)\n    def dfs(self, u):\n        self.vis[u] = True\n        for v in self.ady[u]:\n            if not self.vis[v]:\n                self.dfs(v)\n", **{"G.ady": ["vecinos", {"visto": {"lista": "G.vis", "vacio": 0}}]})
cpp("un DSU con una lambda", "int main(){ vector<int> p(9); iota(p.begin(),p.end(),0); function<int(int)> raiz=[&](int x){ return p[x]==x?x:p[x]=raiz(p[x]); }; p[raiz(1)]=raiz(2); }", p=["busca_raiz", "identidad"])
cpp("un DSU con una lambda genérica", "int main(){ vector<int> p(9,-1); auto raiz=[&](auto&& yo,int x)->int{ return p[x]<0?x:p[x]=yo(yo,p[x]); }; p[raiz(raiz,1)]=raiz(raiz,2); }", p=["busca_raiz"])
cpp("un DSU con nombres", "map<string,string> p; string raiz(string x){ if(p[x]==x) return x; return p[x]=raiz(p[x]); } int main(){ p[\"a\"]=\"a\"; raiz(\"a\"); }", p=["busca_raiz"])
cpp("dijkstra sin cola, con una matriz", "int g[9][9],d[9]; bool ya[9]; int main(){ int n=3; memset(d,63,sizeof d); d[0]=0; for(int i=0;i<n;i++){ int t=-1; for(int j=0;j<n;j++) if(!ya[j]&&(t==-1||d[j]<d[t])) t=j; ya[t]=true; for(int j=0;j<n;j++) d[j]=min(d[j],d[t]+g[t][j]); } }", g=["matriz", {"visto": {"lista": "ya"}}])
cpp("make_heap", "int main(){ vector<int> v{3,1,2}; make_heap(v.begin(),v.end()); pop_heap(v.begin(),v.end()); v.pop_back(); }", v=["heapq", "mengua"])

# Lo que cambia al pasar de C++ a Python y no debería cambiar el dibujo
QUITA = "n = 9\nbit = [0] * (n + 1)\na = list(range(n))\nfor k in range(1, 4):\n    pos, salto = 0, 8\n    while salto:\n        if pos + salto <= n and bit[pos + salto] < k:\n            pos += salto\n            k -= bit[pos]\n        salto //= 2\n" \
        "    pos += 1\n    print(a[pos - 1], a[pos])\n    while pos <= n:\n        bit[pos] -= 1\n        pos += pos & -pos\n"
python("el Fenwick es el que se toca mientras el índice se mueve", QUITA, bit=["lowbit1"], a=["-lowbit1"])
cpp("el Fenwick es el que se toca mientras el índice se mueve", "int main(){ vector<int> bit(9), a(9); for(int k=0;k<3;k++){ int pos=k+1; cout<<a[pos]; for(;pos<9;pos+=pos&-pos) bit[pos]--; } }", bit=["lowbit1"], a=["-lowbit1"])
cpp("un Fenwick de dos dimensiones", "int t[9][9]; int main(){ for(int i=2;i<9;i+=i&-i) for(int j=3;j<9;j+=j&-j) t[i][j]++; }", t=["lowbit1"])
python("consultas en cada posición: la i de hasta(i) es otra", "t = [0] * 9\nen = [[] for _ in range(9)]\nres = [0] * 9\ndef hasta(i):\n    s = 0\n    while i > 0:\n        s += t[i]\n        i -= i & -i\n    return s\n"
       "for k, b in (0, 2), (1, 3):\n    en[b].append((k, 1, 2, 5))\nfor i in range(9):\n    for k, signo, c, d in en[i]:\n        res[k] += signo * (hasta(d) - hasta(c - 1))\n", en=["-vecinos", "filas_ajenas"])
python("la recta se reparte dentro de la función", "from collections import deque\ndef en(recta, x):\n    m, b = recta\n    return m * x + b\ncola = deque([(1, 2), (3, 4)])\nwhile len(cola) > 1 and en(cola[1], 5) <= en(cola[0], 5):\n    cola.popleft()\n",
       cola=["rectas", {"rectas": {"campos": [0, 1], "x": "x"}}])
AUTOMATA = "s = 'abaab'\nenlace, largo, sig = [0, 0], [-1, 0], [{}, {}]\ndef cabe(p, i):\n    while i - largo[p] - 1 < 0 or s[i - largo[p] - 1] != s[i]:\n        p = enlace[p]\n    return p\nu = 1\nfor i in range(5):\n    p = cabe(u, i)\n" \
           "    if s[i] not in sig[p]:\n        largo.append(largo[p] + 2)\n        enlace.append(1 if p == 0 else sig[cabe(enlace[p], i)][s[i]])\n        sig.append({})\n        sig[p][s[i]] = len(sig) - 1\n    u = sig[p][s[i]]\n"
python("un árbol de palíndromos: el nodo nuevo es len(sig) - 1, y se sube con una función", AUTOMATA, sig=["salta2", "crea_nodo"])
python("dos listas que son pilas", "entrada, salida = [], []\nfor x in 1, 2, 3:\n    entrada.append(x)\nwhile entrada:\n    salida.append(entrada.pop())\nprint(salida.pop(), salida[-1] if salida else 0)\n", entrada=["solo_el_final"], salida=["solo_el_final"])
python("una lista que es una cola", "q = [1]\nwhile q and len(q) < 9:\n    x = q.pop(0)\n    q.append(x + 1)\n    q.append(x * 2)\n", q=["sale_por_delante", "-solo_el_final"])
python("un camino que luego se escribe entero no es una pila", "camino, v = [], [3, 4]\nfor x in v:\n    camino.append(x)\n    print(*camino)\n    camino.pop()\n", camino=["-solo_el_final"])
python("ni si se mira por en medio", "p = []\nfor x in 3, 4:\n    p.append(x)\n    print(p[0], p[x - 3])\n    p.pop()\n", p=["-solo_el_final"])
cpp("un vector que es una pila", "int main(){ vector<int> v; for(int x=0;x<5;x++){ while(!v.empty()&&v.back()>x) v.pop_back(); v.push_back(x); } cout<<v[v.size()-1]; }", v=["solo_el_final"])
cpp("un vector que se recorre no es una pila", "int main(){ vector<int> v; v.push_back(1); v.pop_back(); for(int x:v) cout<<x; }", v=["-solo_el_final"])
python("las filas de un tablero, una a una", "g = ['..*', '*..']\nalto = [0] * 3\nfor fila in g:\n    for j in range(3):\n        alto[j] = alto[j] + 1 if fila[j] == '.' else 0\n", g=["por_filas"])
python("los grupos, uno a uno", "grupos = [[], []]\nfor x in range(5):\n    grupos[x % 2].append(x)\nfor g in grupos:\n    for x in g:\n        print(x)\n", grupos=["filas_enteras", "-vecinos"])
python("cambiar dos de sitio, o uno por el que se trae en la mano", "h, t = [3, 1], [(0, 1)] * 4\nh[0], h[1] = h[1], h[0]\nr = (2, 3)\nr, t[1] = t[1], r\n", h=["intercambia", "entre_si"], t=["intercambia", "-entre_si"])
cpp("cambiar dos de sitio, o uno por el que se trae en la mano", "int main(){ vector<int> h(3); vector<pair<int,int>> t(3); pair<int,int> r; swap(h[0],h[1]); swap(r,t[1]); }", h=["intercambia", "entre_si"], t=["intercambia", "-entre_si"])
python("una lista en orden, con insort", "from bisect import insort\nv = []\nfor x in 3, 1, 2:\n    insort(v, x)\n    v.pop(0) if len(v) > 2 else v[0]\n", v=["en_orden"])
python("distancias con cuadrados", "p = [(1, 2), (3, 4)]\nm = 99\nfor x, y in p:\n    for a, b in p:\n        m = min(m, (x - a) ** 2 + (y - b) ** 2)\n", p=["geometria"])
python("distancias de Manhattan", "p = [(1, 2), (3, 4)]\nprint(abs(p[0][0] - p[1][0]) + abs(p[0][1] - p[1][1]))\n", p=["geometria"])

# Una red de flujo con las aristas en listas: cuánto cabe es un número de campo
FLUJO = "aristas = []\ng = [[] for _ in range(9)]\nd = [-1] * 9\ndef une(a, b, c):\n    g[a].append(len(aristas))\n    aristas.append([b, c])\n    g[b].append(len(aristas))\n    aristas.append([a, 0])\n" \
        "def dfs(u):\n    d[u] = 1\n    for i in g[u]:\n        v, cabe = aristas[i]\n        if cabe > 0 and d[v] == -1 and dfs(v):\n            aristas[i][1] -= 1\n            aristas[i ^ 1][1] += 1\n            return True\n    return u == 8\nune(1, 2, 3)\ndfs(1)\n"
python("un flujo con números de arista", FLUJO, g=["vecinos", {"aristas_en": "aristas", "campo": 0, "capacidad": 1}], aristas=["de_un_grafo", {"capacidad": 1}])
DINIC = "g = [[] for _ in range(9)]\nd = [0] * 9\ndef une(a, b, c):\n    g[a].append([b, c, len(g[b])])\n    g[b].append([a, 0, len(g[a]) - 1])\ndef dfs(u, f):\n    for i in range(len(g[u])):\n        v, cabe, vuelta = g[u][i]\n" \
        "        if cabe > 0 and d[v] == d[u] + 1:\n            x = dfs(v, min(f, cabe))\n            if x:\n                g[u][i][1] -= x\n                g[v][vuelta][1] += x\n                return x\n    return 0\nune(1, 2, 3)\ndfs(1, 9)\n"
python("un flujo en el que cada arista sabe dónde está su vuelta", DINIC, g=["vecinos", {"capacidad": 1, "vuelta": 2}])
python("un grafo cualquiera no es un flujo", "g = [[] for _ in range(9)]\ng[1].append([2, 5])\ndef dfs(u):\n    for v, w in g[u]:\n        dfs(v)\ndfs(1)\n", g=["vecinos", {"capacidad": None}])
ENLAZADA = "valor, antes, sig = [0], [0], [0]\ndef pon(k, x):\n    i = len(valor)\n    valor.append(x)\n    antes.append(k)\n    sig.append(sig[k])\n    antes[sig[k]] = i\n    sig[k] = i\ndef quita(k):\n    sig[antes[k]] = sig[k]\n    antes[sig[k]] = antes[k]\npon(0, 5)\npon(1, 7)\ni = sig[0]\nwhile i:\n    print(valor[i])\n    i = sig[i]\n"
python("una lista enlazada en listas que crecen", ENLAZADA, sig=[{"junta": {"que": "lista", "primero": 0, "sigue": ["sig", []], "vuelve": [["antes", []]], "valores": [["valor", []]]}}])

cpp("los estados de un autómata, por largos, no son un grafo", "struct N{ int largo, enlace; long long veces; }; vector<N> st; int main(){ vector<vector<int>> por(9); for(int i=0;i<9;i++) por[st[i].largo].push_back(i); for(int l=8;l>0;l--) for(int u:por[l]) st[st[u].enlace].veces+=st[u].veces; }", por=["-vecinos", "filas_ajenas"])


class Hechos(unittest.TestCase):
    def mira(self, usos, espera):
        for clave, hechos in espera.items():
            hay = usos[clave].hechos if clave in usos else {}
            for h in hechos:
                if isinstance(h, dict) and "recorre" in h:                  # con qué nombres se sigue a los vértices
                    van, h = usos[clave].recorre, dict(h)
                    self.assertEqual([n for n in h["recorre"] if (n.removeprefix("-") in van) == (n[0] == "-")], [], (clave, sorted(van)))
                    del h["recorre"]
                if isinstance(h, dict) and "vistos_en" in h:                # y dónde apunta cada función a quién ha llegado
                    self.assertEqual(sorted(x["lista"] for x in usos[clave].datos["vistos"]), h["vistos_en"], clave)
                    continue
                if isinstance(h, dict):                                     # lo que el dibujo necesita saber
                    sabe = {k: usos[clave].datos.get(k) for k in h}
                    if "en" in h:                                           # de qué sitio es cada llamada, y si solo ellas dicen a dónde se ha llegado
                        van = usos[clave].datos["llaman"]
                        sabe["en"] = [x["en"] for x in van]
                        if "fuera" in h:                                    # la lista que miran sin apuntar nada: con quién ya no se cuenta
                            sabe["fuera"] = [(x.get("fuera") or {}).get("lista") for x in van]
                        if "sola" in h:
                            sabe["sola"] = any(x.get("sola") for x in van)
                    if sabe.get("ramas"):
                        sabe["ramas"] = list(sabe["ramas"].values())
                    if sabe.get("trozos"):
                        sabe["trozos"] = [f"{t['desde']}…{t['hasta']}" for t in sabe["trozos"]]
                    self.assertEqual({k: {q: v.get(q) for q in h[k]} if isinstance(v, dict) and isinstance(h[k], dict) else v for k, v in sabe.items()}, h, clave)
                elif h[0] == "-":
                    self.assertNotIn(h[1:], hay, clave)
                else:
                    self.assertIn(h, hay, clave)

    @unittest.skipIf(falta(), falta() or "")
    def test_cpp(self):
        from cpp import motor
        from cpp.arreglos import SUFIJO
        m = motor()
        for titulo, codigo, espera in CPP:
            with self.subTest(titulo):
                for c in ";{}":                                             # una instrucción por línea, como en la vida real
                    codigo = codigo.replace(c, c + "\n")
                m._analiza(H + codigo, False)
                self.mira({k.replace(SUFIJO, ""): u for k, u in usos_cpp.usos(m.inst).items()}, espera)

    def test_python(self):
        for titulo, codigo, espera in PYTHON:
            with self.subTest(titulo):
                self.mira(usos_python.usos(codigo), espera)


class Giros(unittest.TestCase):
    def test_producto_vectorial(self):
        """A qué lado queda un punto se escribe de muchas maneras; de todas sale de dónde a dónde va cada vector."""
        abc = [[["a", "b"], ["a", "c"]]]
        struct = "struct P { ll x, y; P operator-(P o) const { return {x - o.x, y - o.y}; } %s };\n"
        for titulo, codigo, espera in (
                ("con tres puntos", "ll cruz(P a, P b, P c) {\n    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);\n}", {"2": abc}),
                ("al revés", "bool f(P a, P b, P c) { return (c.y - a.y) * (b.x - a.x) > (b.y - a.y) * (c.x - a.x); }", {"1": abc}),
                ("con pares y long long", "ll area(pii a, pii b, pii c) { return (long long)(b.first - a.first) * (c.second - a.second) - (long long)(b.second - a.second) * (c.first - a.first); }", {"1": abc}),
                ("en Python", "def cruz(o, a, b):\n    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])", {"2": [[["o", "a"], ["o", "b"]]]}),
                ("el segundo sale de donde llega el primero, y en dos líneas", "int v = (q.y - p.y) * (r.x - q.x) -\n        (q.x - p.x) * (r.y - q.y);", {"1": [[["p", "q"], ["q", "r"]]]}),
                ("con las coordenadas sueltas", "ll c = 1LL * (y3 - y1) * (x2 - x1) - 1LL * (y2 - y1) * (x3 - x1);", {"1": [[["(x1,y1)", "(x2,y2)"], ["(x1,y1)", "(x3,y3)"]]]}),
                ("con vectores, dos en una línea", "ll cross(P a, P b) { return a.x * b.y - a.y * b.x; }\nbool r = (cross(p[i] - p[0], q - p[0]) > 0) != (cross(p[i]-p[0], s-p[0]) > 0);",
                 {"2": [[["p[0]", "p[i]"], ["p[0]", "q"]], [["p[0]", "p[i]"], ["p[0]", "s"]]]}),
                ("con un método", struct % "ll cross(P o) const { return x * o.y - y * o.x; }" + "cout << (b - a).cross(c - a);", {"2": abc}),
                ("con un método de tres puntos", struct % "ll cross(P o) const { return x * o.y - y * o.x; }\nll cross(P b, P c) const { return (b - *this).cross(c - *this); }" + "cout << a.cross(b, c);", {"3": abc}),
                ("con un operador", struct % "ll operator^(const P& o) const { return x * o.y - y * o.x; }" + "if (((b - a) ^ (c - a)) > 0) puts(\"LEFT\");", {"2": abc}),
                ("con complejos", "double cruz(P a, P b) { return (conj(a) * b).imag(); }\ncout << cruz(b - a, c - a);", {"2": abc}),
                ("con complejos, sin función", "if ((conj(b - a) * (c - a)).imag() > 0) cout << 1;", {"1": abc}),
                ("con una clase de Python", "class V:\n    def cruz(self, o):\n        return self.x * o.y - self.y * o.x\nprint((b - a).cruz(c - a))", {"4": abc}),
                ("un producto escalar no", "ll dot(P a, P b, P c) { return (b.x - a.x) * (c.x - a.x) + (b.y - a.y) * (c.y - a.y); }", {}),
                ("una distancia tampoco", "ll d = (a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y);", {}),
                ("ni el área de un polígono", "for (int i = 0; i < n; i++) s += p[i].x * p[(i + 1) % n].y - p[(i + 1) % n].x * p[i].y;", {})):
            with self.subTest(titulo):
                self.assertEqual(giros(codigo), espera)


class Mascaras(unittest.TestCase):
    def test_conjuntos_de_bits(self):
        for codigo, esperado in (("for (int mask = 0; mask < (1 << n); mask++) if (mask >> i & 1) s += a[i];", {"mask"}), ("for (int s = m; s; s = (s - 1) & m) x++;", {"s"}),
                                 ("if (vis & (1LL << j)) continue;\nnuevo = vis | 1LL << j;", {"vis"}), ("if (__builtin_popcount(x) == 2)", {"x"}),
                                 ("for m in range(1 << n):\n    if m & (1 << i): pass", {"m"}), ("usado ^= 1 << i", {"usado"}), ("if (1 << i & mask)", {"mask"}),
                                 ("i += i & -i;\nint l = 1 << 20;\na >>= 1;", set())):
            with self.subTest(codigo):
                self.assertEqual(mascaras(codigo), esperado)


@unittest.skipIf(falta(), "hace falta un compilador de C++")
class Plantillas(unittest.TestCase):
    def test_dentro_de_una_plantilla(self):
        """Dentro de un template<class T> el compilador aún no sabe qué < ni qué push_back es, y no dice cómo se llama. Se tiene que ver lo mismo que con T = int."""
        for titulo, clase, principal in (
                ("union-find con negativos", "struct D { vector<T> p; D(int n) : p(n, -1) {}\nT raiz(T x) { return p[x] < 0 ? x : p[x] = raiz(p[x]); }\nvoid une(T a, T b) {\na = raiz(a), b = raiz(b);\nif (a == b) return;\nif (p[a] > p[b]) swap(a, b);\np[a] += p[b];\np[b] = a;\n} };",
                 "D<> d(6); d.une(1, 2); d.une(3, 4); d.une(2, 4); cout << d.raiz(1);"),
                ("montículo a mano", "struct D { vector<T> h;\nvoid mete(T x) {\nh.push_back(x);\nint i = h.size() - 1;\nwhile (i && h[(i - 1) / 2] > h[i]) {\nswap(h[i], h[(i - 1) / 2]);\ni = (i - 1) / 2;\n}\n} };", "D<> d; for (int x : {5, 3, 4, 1, 2}) d.mete(x); cout << d.h[0];"),
                ("Dijkstra", "struct D { vector<vector<pair<int, T>>> g; D(int n) : g(n) {}\nvoid une(int a, int b, T w) { g[a].push_back({b, w}); g[b].push_back({a, w}); }\nvector<T> dist(int s) {\nvector<T> d(g.size(), 1e9);\nd[s] = 0;\npriority_queue<pair<T, int>, vector<pair<T, int>>, greater<>> q;\n"
                             "q.push({0, s});\nwhile (!q.empty()) {\nauto [x, u] = q.top(); q.pop();\nif (x > d[u]) continue;\nfor (auto [v, w] : g[u]) if (x + w < d[v]) {\nd[v] = x + w;\nq.push({d[v], v});\n}\n}\nreturn d;\n} };", "D<> d(4); d.une(0, 1, 4); d.une(0, 2, 1); d.une(2, 1, 2); d.une(1, 3, 5); cout << d.dist(0)[3];"),
                ("burbuja", "void ordena(vector<T>& v) {\nint n = v.size();\nfor (int i = 0; i < n; i++)\nfor (int j = 0; j + 1 < n - i; j++)\nif (v[j] > v[j + 1]) swap(v[j], v[j + 1]);\nsort(v.begin(), v.end());\n}", "vector<int> v{5, 2, 4, 1}; ordena(v); cout << v[0];")):
            con, sin = (trazar("cpp", H + (f"template <class T = int> {clase}" if si else f"typedef int T; {clase}") + "\nint main() { " + (principal if si else principal.replace("<>", "")) + " }") for si in (True, False))
            with self.subTest(titulo):
                self.assertEqual((con["error"], con["salida"], con["variables"]), (None, sin["salida"], sin["variables"]))


if __name__ == "__main__":
    unittest.main()
