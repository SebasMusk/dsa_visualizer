"""Por qué no acaba un bucle o una recursión. Cada caso es (programa, línea, algo de lo que dice)."""
import unittest

from cpp import falta
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
NODO = "struct Nd { int v; Nd* s; };\n"

CPP = {
    "nada cambia": ("int main(){\n int l=0,r=3;\n while(l<r){\n  int m=(l+r)/2;\n  if(m<2) l=m; else r=m;\n }\n cout<<l;\n}", 5, "cada vuelta lo deja todo como estaba, con l = 1 y r = 2"),
    "falta i++": ("int main(){\n vector<int> a{1,2,3}; int i=0; long long s=0;\n while(i<(int)a.size()){\n  s+=a[i];\n }\n cout<<s;\n}", 5, "la condición mira i y a, y dentro no cambian"),
    "cambia, pero no se ve": ("int main(){\n int n=5,s=0;\n for(int i=INT_MIN;i<1<<n;i++){\n  for(int j=0;j<20;j++) s^=j;\n  s++;\n }\n cout<<s;\n}", 5, "no es infinito, pero da demasiadas vueltas: i va por -2.1"),
    "podría cambiar": ("int main(){\n int n=5,x=10,s=0;\n while(x>0){\n  for(int j=0;j<20;j++) s^=j;\n  if(n>7) x--;\n }\n cout<<s;\n}", 5, "la condición mira x, y dentro no cambia: siempre vale 10"),
    "en una línea": ("int main(){\n vector<int> e{0,1,2}; int x=0;\n while(x!=7) x=e[x];\n cout<<x;\n}", 5, "cada vuelta lo deja todo como estaba, con x = 0"),
    "sin nada dentro": ("int main(){\n int x=0,y=5;\n while(x<y);\n cout<<x;\n}", 5, "cada vuelta lo deja todo como estaba, con x = 0 y y = 5"),
    "sin nada dentro, y una función en la condición": ("struct R{ int m; int en(int x) const { return m*x; } };\nint main(){\n vector<R> v{{3},{2}};\n for(int i=0;i<5;i++){\n  while(v.size()>1&&v[1].en(i)<=v[0].en(i));\n }\n cout<<v.size();\n}", 7, "Este bucle va por la vuelta"),
    "do while": ("int main(){\n int n=10,k=0;\n do{\n  k++;\n }while(n>5);\n cout<<k;\n}", 7, "la condición mira n, y dentro no cambia: siempre vale 10"),
    "un for hacia el otro lado": ("int main(){\n int k=0;\n for(int i=0;i<5;i--){\n  k++;\n }\n cout<<k;\n}", 5, "i va hacia abajo"),
    "la cola no se vacía": ("int main(){\n vector<vector<int>> g{{1,2},{0,2},{0,1}}; queue<int> q; q.push(0); vector<int> d(3,-1); d[0]=0;\n while(!q.empty()){\n  int u=q.front(); q.pop();\n  for(int v:g[u]){\n   d[v]=d[u]+1;\n   q.push(v);\n  }\n }\n cout<<d[2];\n}", 5, "q crece más deprisa de lo que se vacía"),
    "los mismos valores": ("int main(){\n long long n=5; int k=0;\n while(n!=0){\n  if(n%2) n=3*n+1; else n/=2;\n  k++;\n }\n cout<<k;\n}", 5, "vuelve una y otra vez a los mismos valores"),
    "la lista da la vuelta": (NODO + "int main(){\n Nd* a=new Nd{1,nullptr}; Nd* b=new Nd{2,a}; a->s=b; long long k=0;\n Nd* p=a;\n while(p){ k+=p->v; p=p->s; }\n cout<<k;\n}", 7, "p vuelve una y otra vez a los mismos nodos"),
    "se pasa de largo": ("int main(){\n int n=10;\n while(n!=0){\n  n-=3;\n }\n cout<<n;\n}", 5, "n se ha pasado de 0"),
    "while (true)": ("int main(){\n int n=10,k=0;\n while(true){\n  k++;\n  if(n<5) break;\n }\n cout<<n;\n}", 5, "solo se sale con un break"),
    "no es infinito": ("const long long N=1e11;\nint main(){\n long long s=0;\n for(long long i=0;i<N;i++) s+=i%7;\n cout<<s;\n}", 6, "tiene que llegar a 100.000.000.000"),
    "el de fuera": ("int main(){\n long long s=0; int n=1000000;\n for(int i=0;i<n;i++)\n  for(int j=0;j<n;j++) s+=i^j;\n cout<<s;\n}", 5, "tiene que llegar a 1.000.000"),
    "hasta la raíz": ("int main(){\n long long n=1000000000000000003LL; bool p=true;\n for(long long i=2;i*i<=n;i++) if(n%i==0) p=false;\n cout<<p;\n}", 5, "tiene que llegar a 1.000.000.000"),
    "falta el caso base": ("int f(int n){\n return n*f(n-1);\n}\nint main(){\n cout<<f(5);\n}", 4, "con n cada vez más pequeño"),
    "el i++ fuera, y sin llaves": ("int main(){\n int i=0;\n while(i<3)\n  cout<<i;\n i++;\n}", 5, "La línea 7, que la cambia, queda fuera del bucle: sin llaves, solo se repite una línea"),
    "el i++ detrás de la llave": ("int main(){\n int i=0,k=0;\n while(i<3){\n  k+=2;\n  k%=7;\n }\n i++;\n cout<<k;\n}", 5, "La línea 9, que la cambia, queda fuera del bucle: ¿iba antes de la llave?"),
    "escribe sin parar": ("int main(){\n int n=3;\n for(int i=0;i<n;i--) cout<<i<<endl;\n}", 5, "la condición es i<n, y i va hacia abajo"),
    "vuelve a lo mismo": ("vector<vector<int>> g{{1},{0}};\nvoid dfs(int u){\n for(int v:g[u]) dfs(v);\n}\nint main(){\n dfs(0);\n}", 5, "¿falta marcar lo que ya se ha visitado?"),
    "repite cuentas": ("long long f(int n){\n if(n<2) return n;\n return f(n-1)+f(n-2);\n}\nint main(){\n cout<<f(60);\n}", 3, "repite cuentas: f(n=1)"),
}
PYTHON = {
    "nada cambia": ("l, r = 0, 3\nwhile l < r:\n    m = (l + r) // 2\n    if m < 2: l = m\n    else: r = m\nprint(l)\n", 2, "cada vuelta lo deja todo como estaba, con l = 1 y r = 2"),
    "falta i += 1": ("a = [1, 2, 3]\ni = s = 0\nwhile i < len(a):\n    s += a[i]\nprint(s)\n", 3, "la condición mira i y a, y dentro no cambian"),
    "cambia, pero no se ve": ("n, i = 3, -10 ** 9\nwhile i < 1 << n:\n    for b in range(20):\n        x = i >> b\n    i += 1\nprint(i)\n", 2, "no es infinito, pero da demasiadas vueltas: i va por -999."),
    "en la función a la que llama": ("def sale(c):\n    t = 0\n    for i in range(5):\n        t += i * c\n    return t <= 50\nlo, hi = 0, 20\nwhile lo < hi:\n    c = (lo + hi + 1) % 2\n    if sale(c):\n        lo = c\n    else:\n        hi = c - 1\nprint(lo)\n", 7, "lo vuelve una y otra vez a los mismos valores"),
    "sin nada que cambie": ("i, n = 0, 5\nwhile i <= n:\n    i += i & -i\nprint(i)\n", 2, "cada vuelta lo deja todo como estaba, con i = 0 y n = 5"),
    "la cola no se vacía": ("g = [[1, 2], [0, 2], [0, 1]]\nq = [0]\nd = [0] * 3\nwhile q:\n    u = q.pop(0)\n    for v in g[u]:\n        d[v] = d[u] + 1\n        q.append(v)\nprint(d)\n", 4, "q crece más deprisa de lo que se vacía"),
    "crece mientras se recorre": ("a = [1, 2]\nfor x in a:\n    a.append(x + 1)\nprint(len(a))\n", 2, "a crece mientras se recorre"),
    "los mismos valores": ("n = 5\nk = 0\nwhile n != 0:\n    n = 3 * n + 1 if n % 2 else n // 2\n    k += 1\nprint(k)\n", 3, "vuelve una y otra vez a los mismos valores"),
    "se pasa de largo": ("n = 10\nwhile n != 0:\n    n -= 3\nprint(n)\n", 2, "n se ha pasado de 0"),
    "while True": ("while True:\n    print(1)\n", 1, "solo se sale con un break"),
    "no es infinito": ("s = i = 0\nwhile i < 10 ** 9:\n    s += i\n    i += 1\nprint(s)\n", 2, "tiene que llegar a 1.000.000.000"),
    "el de fuera": ("n = 10 ** 6\ns = 0\nfor i in range(n):\n    for j in range(n):\n        s += i ^ j\nprint(s)\n", 3, "tiene que llegar a 1.000.000"),
    "falta el caso base": ("def f(n):\n    return n * f(n - 1)\nprint(f(5))\n", 2, "con n cada vez más pequeño"),
    "el i += 1 fuera": ("i = 0\nwhile i < 3:\n    print(i)\n\ni += 1\n", 2, "siempre vale 0. La línea 5, que la cambia, queda fuera del bucle: ¿le falta sangría?"),
    "vuelve a lo mismo": ("import sys\nsys.setrecursionlimit(10 ** 6)\ng = [[1], [0]]\ndef dfs(u):\n    for v in g[u]:\n        dfs(v)\ndfs(0)\n", 6, "¿falta marcar lo que ya se ha visitado?"),
    "repite cuentas": ("def f(n):\n    if n < 2:\n        return n\n    return f(n - 1) + f(n - 2)\nprint(f(40))\n", 1, "repite cuentas: f(n=1)"),
}


class Bucles(unittest.TestCase):
    def mira(self, t, linea, dice):
        self.assertIsNotNone(t["error"])
        self.assertIn(dice, t["error"]["mensaje"])
        self.assertEqual((t["error"]["linea"], t["pasos"][-1]["linea"], t["pasos"][-1]["error"]), (linea, linea, t["error"]["mensaje"]))

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_cpp(self):
        for n, (codigo, linea, dice) in CPP.items():
            with self.subTest(n):
                self.mira(trazar("cpp", H + codigo, limite=.5), linea, dice)

    def test_python(self):
        for n, (codigo, linea, dice) in PYTHON.items():
            with self.subTest(n):
                self.mira(trazar("python", codigo, limite=1), linea, dice)

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_si_falta_entrada_es_por_eso(self):
        """while (n != 0) cin >> n, sin nada que leer: lo que hay que decir es que falta entrada."""
        t = trazar("cpp", H + "int main(){\n int n=1;\n while(n!=0){\n  cin>>n;\n }\n cout<<n;\n}", "5\n", limite=.5)
        self.assertEqual((t["error"]["tipo"], t["lectura"]["falta"]), ("timeout", 6))
        self.assertNotIn("bucle no acaba", t["error"]["mensaje"])
        t = trazar("cpp", H + "int main(){\n int n,x; cin>>n;\n for(int i=0;i<n;)\n  cin>>x;\n cout<<x;\n}", "2\n5 6\n", limite=.5)      # y si no, es por el bucle
        self.assertIn("Este bucle no acaba: cada vuelta lo deja todo como estaba, con i = 0 y n = 2", t["error"]["mensaje"])
        self.assertIn("le falta el i++", t["avisos"][0]["mensaje"])

    def test_una_recursion_honda_de_verdad(self):
        """Si solo es que hay muchas, no se inventa nada."""
        t = trazar("python", "def f(n):\n    return 0 if n == 0 else 1 + f(n - 1)\nprint(f(5000))\n")
        self.assertIn("setrecursionlimit", t["error"]["mensaje"])


if __name__ == "__main__":
    unittest.main()
