"""Qué hechos se sacan del código. Cada caso es un patrón que se escribe de mil maneras; la mayoría
salió de leer soluciones de gente distinta. El signo menos delante significa «este hecho, no»."""
import unittest

from cpp import falta
from vistas import usos_cpp, usos_python

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
CPP, PYTHON = [], []


def cpp(titulo, codigo, **espera):
    CPP.append((titulo, codigo, espera))


def python(titulo, codigo, **espera):
    PYTHON.append((titulo, codigo, espera))


cpp('laaksonen', 'int link[9],size_[9]; int find(int x){ while(x!=link[x]) x=link[x]; return x; } void unite(int a,int b){ a=find(a); b=find(b); if(size_[a]<size_[b]) swap(a,b); size_[a]+=size_[b]; link[b]=a; } int main(){ unite(1,2); }', link=['busca_raiz'])
cpp('kuhn', 'vector<int> g[9]; int mt[9]; bool vis[9]; bool dfs(int u){ for(int v:g[u]){ if(vis[v]) continue; vis[v]=true; if(!mt[v]||dfs(mt[v])){ mt[v]=u; return true; } } return false; } int main(){ g[1].push_back(2); dfs(1); }', g=['bipartito','-vecinos','-filas_ajenas'])
cpp('euler', 'vector<int> g[9]; vector<int> r; void dfs(int u){ while(!g[u].empty()){ int v=g[u].back(); g[u].pop_back(); dfs(v);} r.push_back(u);} int main(){ g[1].push_back(2); dfs(1); }', g=['vecinos'])
cpp('dijkstra', 'int main(){ vector<vector<pair<int,int>>> g(9); g[1].push_back({2,3}); vector<int> d(9,99); priority_queue<pair<int,int>> pq; pq.push({0,1}); while(!pq.empty()){ auto [w,u]=pq.top(); pq.pop(); for(auto [v,c]:g[u]) if(d[u]+c<d[v]){ d[v]=d[u]+c; pq.push({-d[v],v}); } } }', g=['vecinos'])
cpp('dirigido solo vis', 'int main(){ vector<int> g[9]; g[1].push_back(2); bool vis[9]={}; queue<int> q; q.push(1); while(q.size()){ int u=q.front(); q.pop(); for(int v:g[u]) if(!vis[v]){ vis[v]=1; q.push(v);} } }', g=['vecinos','-filas_ajenas'])
cpp('bellman', 'int main(){ vector<tuple<int,int,int>> e; e.push_back({1,2,3}); vector<int> d(9,99); for(int i=0;i<3;i++) for(auto [a,b,w]:e) d[b]=min(d[b],d[a]+w); }', e=['aristas'])
cpp('kruskal struct', 'struct E{int u,v,w;}; int p[9]; int find(int x){ return p[x]==x?x:p[x]=find(p[x]); } int main(){ vector<E> e; e.push_back({1,2,3}); for(auto&x:e) if(find(x.u)!=find(x.v)) p[find(x.u)]=find(x.v); }', e=['aristas'], p=['busca_raiz','comprime'])
cpp('trie structs', 'struct N{int next[26]; bool fin;}; vector<N> t; void add(string s){ int u=0; for(char c:s){ if(!t[u].next[c-97]){ t[u].next[c-97]=t.size(); t.emplace_back(); } u=t[u].next[c-97]; } } int main(){ t.emplace_back(); add("ab"); }', t=['crea_nodo','salta2'])
cpp('trie matriz contador', 'int to[99][26],n=1; void add(string s){ int u=0; for(char c:s){ int&x=to[u][c-97]; if(!to[u][c-97]) to[u][c-97]=n++; u=to[u][c-97]; } } int main(){ add("ab"); }', to=['crea_nodo','salta2'])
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
cpp('compresion', 'int main(){ int n=5; int a[9],b[9]; for(int i=0;i<n;i++) a[i]=lower_bound(b,b+n,a[i])-b; }', a=['-busca_raiz'])
cpp('consultas', 'int main(){ vector<vector<pair<int,int>>> q(9); vector<int> ans(9),a(9); q[3].push_back({1,2}); for(int r=0;r<9;r++) for(auto [l,id]:q[r]) ans[id]=a[r]+l; }', q=['filas_ajenas','-vecinos'])
cpp('adj con structs', 'struct A{int to,c;}; vector<A> g[9]; int d[9]; void dfs(int u,int p){ for(auto&e:g[u]) if(e.to!=p){ d[e.to]=d[u]+e.c; dfs(e.to,u);} } int main(){ g[1].push_back({2,3}); g[2].push_back({1,3}); dfs(1,0); }', g=['vecinos'])
cpp('adj por indice', 'vector<int> g[9]; bool vis[9]; void dfs(int u){ vis[u]=1; for(int i=0;i<(int)g[u].size();i++){ int v=g[u][i]; if(!vis[v]) dfs(v);} } int main(){ g[1].push_back(2); dfs(1); }', g=['vecinos'])
python('dijkstra', 'import heapq\ng={1:[(2,3)]}\nd={1:0}\npq=[(0,1)]\nwhile pq:\n    w,u=heapq.heappop(pq)\n    for v,c in g[u]:\n        if w+c<d.get(v,99):\n            d[v]=w+c\n            heapq.heappush(pq,(d[v],v))\n', g=['vecinos'], pq=['heapq'])
python('kruskal', 'e=[(3,1,2)]\np=list(range(9))\ndef find(x):\n    while p[x]!=x:\n        p[x]=p[p[x]]\n        x=p[x]\n    return x\nfor w,a,b in sorted(e):\n    if find(a)!=find(b):\n        p[find(a)]=find(b)\n', p=['busca_raiz','comprime'], e=['aristas'])
python('trie', 't=[{}]\nfor s in ("ab","ac"):\n    u=0\n    for c in s:\n        if c not in t[u]:\n            t[u][c]=len(t)\n            t.append({})\n        u=t[u][c]\n', t=['crea_nodo','salta2'])
python('bfs', 'from collections import deque\ng=[[] for _ in range(9)]\ng[1].append(2)\nq=deque([1])\nvis={1}\nwhile q:\n    u=q.popleft()\n    for v in g[u]:\n        if v not in vis:\n            vis.add(v)\n            q.append(v)\n', g=['vecinos'])
python('grafo a medias', 'g=[[] for _ in range(9)]\nfor _ in range(3):\n    a,b=1,2\n    g[a].append(b)\n    g[b].append(a)\n', g=['vecinos'])


class Hechos(unittest.TestCase):
    def mira(self, usos, espera):
        for clave, hechos in espera.items():
            hay = usos[clave].hechos if clave in usos else {}
            for h in hechos:
                if h[0] == "-":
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


if __name__ == "__main__":
    unittest.main()
