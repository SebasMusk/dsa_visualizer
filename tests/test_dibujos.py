"""Qué dibujo le toca a cada estructura, y que se pueda pintar en todos sus pasos.

Un caso por manera de escribirla. Si algo se dibuja mal, añade aquí el programa más pequeño que lo enseñe.
"""
import json
import shutil
import subprocess
import unittest

import galeria
from cpp import falta
from tests.test_visor import AQUI, dibuja
from traza import trazar
from vistas.reglas import DIBUJOS

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
CASOS = []


def caso(titulo, lenguaje, codigo, entrada="", **vistas):
    CASOS.append((titulo, lenguaje, H + codigo if lenguaje == "cpp" else codigo, entrada, vistas))


caso('viajante', 'python',
     'n = 4\n'
     'd = [[0, 3, 7, 4], [3, 0, 2, 9], [7, 2, 0, 5], [4, 9, 5, 0]]\n'
     'INF = 10**9\n'
     'dp = [[INF] * n for _ in range(1 << n)]\n'
     'dp[1][0] = 0\n'
     'for mask in range(1 << n):\n'
     '    for u in range(n):\n'
     '        if dp[mask][u] == INF or not mask >> u & 1:\n'
     '            continue\n'
     '        for v in range(n):\n'
     '            if mask >> v & 1:\n'
     '                continue\n'
     '            otra = mask | (1 << v)\n'
     '            dp[otra][v] = min(dp[otra][v], dp[mask][u] + d[u][v])\n'
     'print(min(dp[-1][u] + d[u][0] for u in range(n)))\n',
     '', dp='rejilla', d='rejilla')
caso('área', 'python',
     'n = int(input())\n'
     'p = [tuple(map(int, input().split())) for _ in range(n)]\n'
     'area = 0\n'
     'for i in range(n):\n'
     '    j = (i + 1) % n\n'
     '    area += p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1]\n'
     'print(abs(area) / 2)\n',
     '5\n0 0\n6 1\n7 5\n3 7\n-1 4\n', p='puntos')
caso('Aho-Corasick', 'cpp',
     'int to[99][26],link_[99],fin[99],n=1;\n'
     "void add(const string& s){ int u=0; for(char c:s){ int k=c-'a'; if(!to[u][k]) to[u][k]=n++; u=to[u][k]; } fin[u]++; }\n"
     'int main(){ int k; cin>>k; while(k--){ string s; cin>>s; add(s);} string t; cin>>t;\n'
     ' queue<int> q; for(int c=0;c<26;c++) if(to[0][c]) q.push(to[0][c]);\n'
     ' while(!q.empty()){ int u=q.front(); q.pop(); for(int c=0;c<26;c++){ int v=to[u][c]; if(v){ link_[v]=to[link_[u]][c]; q.push(v);} else to[u][c]=to[link_[u]][c]; } }\n'
     " int u=0,r=0; for(char c:t){ u=to[u][c-'a']; for(int v=u;v;v=link_[v]) r+=fin[v]; } cout<<r; }",
     '3\nab\nbab\nabc\nababc\n', to='trie')
caso('trie structs', 'cpp',
     'struct N{int next[26]; bool fin=false; N(){ memset(next,0,sizeof next);} };\n'
     'vector<N> t(1);\n'
     "void add(string s){ int u=0; for(char c:s){ int k=c-'a'; if(!t[u].next[k]){ t[u].next[k]=t.size(); t.emplace_back(); } u=t[u].next[k]; } t[u].fin=true; }\n"
     'int main(){ int n; cin>>n; while(n--){ string s; cin>>s; add(s);} int u=0; for(char c:string("sala")) u=t[u].next[c-\'a\']; cout<<t[u].fin; }',
     '4\ncasa\ncaso\nsol\nsala\n', t='trie')
caso('envolvente', 'cpp',
     'struct P{ long long x,y; };\n'
     'long long cruz(P o,P a,P b){ return (a.x-o.x)*(b.y-o.y)-(a.y-o.y)*(b.x-o.x); }\n'
     'int main(){ int n; cin>>n; vector<P> p(n); for(auto& q:p) cin>>q.x>>q.y; sort(p.begin(),p.end(),[](P a,P b){ return a.x<b.x||(a.x==b.x&&a.y<b.y); });\n'
     ' vector<P> h;\n'
     ' for(P q:p){\n'
     ' while(h.size()>=2&&cruz(h[h.size()-2],h.back(),q)<=0) h.pop_back();\n'
     ' h.push_back(q); }\n'
     ' cout<<h.size(); }',
     '8\n0 0\n2 1\n5 -2\n3 4\n7 1\n1 3\n6 5\n4 1\n', p='puntos', h='puntos')
caso('par más cercano', 'python',
     'pts = [(0, 0), (5, 4), (3, 1), (9, 6), (2, 7), (6, 5)]\n'
     'mejor = 10**18\n'
     'for i in range(len(pts)):\n'
     '    for j in range(i):\n'
     '        dx = pts[i][0] - pts[j][0]\n'
     '        dy = pts[i][1] - pts[j][1]\n'
     '        d = dx * dx + dy * dy\n'
     '        if d < mejor:\n'
     '            mejor = d\n'
     'print(mejor)\n',
     '', pts='puntos')

caso('pila y cola en un array', 'cpp',
     'int st[50], n = 0, c[50], h = 0, t = 0;\n'
     'int main(){ for(int i=1;i<5;i++) st[n++]=i;\n'
     ' while(n>0){ int x=st[--n]; if(x==3) st[n++]=9; }\n'
     ' c[t++]=1; while(h<t){ int u=c[h++]; if(u<6) c[t++]=u+1; } cout<<t; }',
     '', st='pila', c='lista')
caso('llamarse st no basta', 'cpp', 'int main(){ vector<int> st(8), q; st[3]=2; for(int i=0;i<4;i++) q.push_back(i); cout<<st[q[3]]; }', '', st='lista', q='lista')
caso('flujo con números de arista', 'cpp',
     'struct E{int v,cap;}; vector<E> es; vector<int> ady[9]; int niv[9];\n'
     'void une(int a,int b,int c){ ady[a].push_back(es.size()); es.push_back({b,c}); ady[b].push_back(es.size()); es.push_back({a,0}); }\n'
     'int dfs(int u){ int r=1;\n for(int i:ady[u]) if(es[i].cap>0&&!niv[es[i].v]){\n niv[es[i].v]=1; es[i].cap--; es[i^1].cap++; r+=dfs(es[i].v); }\n return r; }\n'
     'int main(){ une(1,2,3); une(2,3,1); une(1,3,2); niv[1]=1; cout<<dfs(1); }',
     '', ady='grafo', es='tabla')


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Dibujos(unittest.TestCase):
    def test_cada_estructura_con_su_dibujo(self):
        trazas, espera = {}, {}
        for titulo, lenguaje, codigo, entrada, vistas in CASOS:
            if lenguaje == "cpp" and falta():
                continue
            t = trazar(lenguaje, codigo, entrada)
            self.assertIsNone(t["error"], titulo)
            clave = f"{titulo} ({lenguaje}, {len(trazas)})"
            trazas[clave], espera[clave] = t, vistas
        for clave, r in dibuja(trazas).items():
            with self.subTest(clave):
                self.assertEqual(r["mal"], [])
                self.assertEqual({v: r["vistas"].get(v) for v in espera[clave]}, espera[clave])
                self.assertEqual(r["choques"], 0, "hay nodos encima de otros")

    def test_los_dibujos_existen(self):
        """Los nombres que usa Python son los que registra JavaScript, y todos se llaman de alguna manera en la galería."""
        r = subprocess.run(["node", str(AQUI / "visor.js"), "--dibujos"], capture_output=True, text=True, encoding="utf-8")
        hay = {d["id"] for d in json.loads(r.stdout) if not d["interno"]}
        self.assertEqual(hay, set(DIBUJOS) - {"oculta"})
        self.assertEqual(set(galeria.NOMBRES), hay | {"nodos"})


if __name__ == "__main__":
    unittest.main()
