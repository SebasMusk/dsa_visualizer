"""Los fallos de siempre: un programa que está bien, qué se le cambia, y las entradas con las que se nota. Lo que tiene que salir lo dice el que está bien.

(nombre, lenguaje, el programa, lo que está bien, lo que se pone en su lugar, las entradas, cómo se arregla si no es dejándolo igual que estaba)
"""
from __future__ import annotations

from typing import List, Optional, Tuple

FALLOS: List[Tuple[str, str, str, str, str, List[str], Optional[str]]] = [
    ('parejas: la j, desde la i', 'cpp', r'''
int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int& y : a) cin >> y;
    int c = 0;
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if (a[i] + a[j] == x) c++;
        }
    }
    cout << c << "\n";
}
''', 'int j = i + 1', 'int j = 0',
     ['4 5\n1 4 2 3\n', '3 2\n1 1 1\n', '1 2\n1\n', '5 10\n5 5 5 1 9\n'], None),
    ('no se le da nada a la primera casilla', 'cpp', r'''
int main() {
    int n, x;
    cin >> n >> x;
    vector<int> c(n);
    for (int& y : c) cin >> y;
    vector<long long> f(x + 1);
    f[0] = 1;
    for (int s = 1; s <= x; s++) {
        for (int y : c) {
            if (y <= s) f[s] += f[s - y];
        }
    }
    cout << f[x] << "\n";
}
''', '    f[0] = 1;\n', '',
     ['3 9\n2 3 5\n', '1 3\n2\n', '2 4\n1 2\n'], None),
    ('la última racha no se mira', 'cpp', r'''
int main() {
    string s;
    cin >> s;
    int mejor = 0, racha = 1;
    for (int i = 1; i < (int)s.size(); i++) {
        if (s[i] == s[i - 1]) {
            racha++;
        } else {
            mejor = max(mejor, racha);
            racha = 1;
        }
    }
    mejor = max(mejor, racha);
    cout << mejor << "\n";
}
''', '    }\n    mejor = max(mejor, racha);\n', '    }\n',
     ['ATTCGGGA\n', 'AAAA\n', 'ABBB\n', 'A\n'], 'mejor = max(mejor, racha);'),
    ('le falta un else', 'cpp', r'''
int main() {
    int n;
    cin >> n;
    for (int i = 1; i <= n; i++) {
        if (i % 15 == 0) cout << "FB ";
        else if (i % 3 == 0) cout << "F ";
        else if (i % 5 == 0) cout << "B ";
    }
    int x = n;
    if (x > 10) x -= 10;
    else if (x > 5) x += 100;
    cout << x << "\n";
}
''', '    else if (x > 5)', '    if (x > 5)',
     ['17\n', '7\n', '3\n', '12\n'], None),
    ('un grafo sin sentidos, apuntado solo en uno', 'cpp', r'''
vector<int> g[100];
bool visto[100];
void ve(int u) {
    visto[u] = true;
    for (int v : g[u]) {
        if (!visto[v]) ve(v);
    }
}
int main() {
    int n, m;
    cin >> n >> m;
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    int c = 0;
    for (int i = 1; i <= n; i++) {
        if (!visto[i]) c++, ve(i);
    }
    cout << c << "\n";
}
''', '        g[b].push_back(a);\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 3\n4 1\n3 1\n2 3\n'], None),
    ('lo mismo, con pesos', 'cpp', r'''
vector<pair<int, int>> g[100];
int main() {
    int n, m;
    cin >> n >> m;
    while (m--) {
        int a, b, w;
        cin >> a >> b >> w;
        g[a].push_back({b, w});
        g[b].push_back({a, w});
    }
    vector<int> d(n + 1, 1e9);
    priority_queue<pair<int, int>> q;
    d[1] = 0;
    q.push({0, 1});
    while (!q.empty()) {
        auto [x, u] = q.top();
        q.pop();
        if (-x > d[u]) continue;
        for (auto [v, w] : g[u]) {
            if (d[u] + w < d[v]) {
                d[v] = d[u] + w;
                q.push({-d[v], v});
            }
        }
    }
    cout << d[n] << "\n";
}
''', '        g[b].push_back({a, w});\n', '',
     ['3 2\n3 2 5\n2 1 4\n', '2 1\n2 1 7\n', '3 3\n1 2 1\n3 2 1\n1 3 9\n'], None),
    ('no se cuenta a él mismo', 'cpp', r'''
vector<int> h[100];
int alto(int u) {
    int m = 0;
    for (int v : h[u]) m = max(m, alto(v));
    return m + 1;
}
int main() {
    int n;
    cin >> n;
    for (int i = 2; i <= n; i++) {
        int p;
        cin >> p;
        h[p].push_back(i);
    }
    cout << alto(1) << "\n";
}
''', 'return m + 1;', 'return m;',
     ['4\n1 1 2\n', '1\n', '3\n1 2\n'], None),
    ('l + r / 2', 'cpp', r'''
int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int& y : a) cin >> y;
    int l = 0, r = n - 1, en = -1;
    for (int k = 0; k < 50 && l <= r; k++) {
        int m = (l + r) / 2;
        if (a[m] == x) {
            en = m;
            break;
        }
        if (a[m] < x) l = m + 1;
        else r = m - 1;
    }
    cout << en << "\n";
}
''', '(l + r) / 2', 'l + r / 2',
     ['5 9\n1 3 5 7 9\n', '5 7\n1 3 5 7 9\n', '4 2\n1 2 3 4\n', '6 1\n1 2 3 4 5 6\n'], None),
    ('el resto de un negativo', 'cpp', r'''
int main() {
    int n;
    cin >> n;
    vector<int> c(n);
    c[0] = 1;
    long long s = 0, t = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        s += x;
        int r = (s % n + n) % n;
        t += c[r]++;
    }
    cout << t << "\n";
}
''', '(s % n + n) % n', 'abs(s % n)',
     ['5\n3 1 2 7 4\n', '3\n-1 2 -4\n', '4\n-1 -3 5 2\n', '5\n-2 1 -2 1 2\n'], '(s % n + n) % n'),
    ('una división entera', 'cpp', r'''
int main() {
    int n, s = 0;
    cin >> n;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        s += x;
    }
    double m = 1.0 * s / n;
    cout << fixed << setprecision(3) << m << "\n";
}
''', '1.0 * s / n', 's / n',
     ['2\n1 2\n', '3\n1 1 2\n', '1\n5\n'], None),
    ('la mochila, recorrida al revés', 'cpp', r'''
int main() {
    int n, x;
    cin >> n >> x;
    vector<int> f(x + 1), p(n), v(n);
    for (int& y : p) cin >> y;
    for (int& y : v) cin >> y;
    for (int i = 0; i < n; i++) {
        for (int j = x; j >= p[i]; j--) {
            f[j] = max(f[j], f[j - p[i]] + v[i]);
        }
    }
    cout << f[x] << "\n";
}
''', 'int j = x; j >= p[i]; j--', 'int j = p[i]; j <= x; j++',
     ['4 10\n4 8 5 3\n5 12 8 1\n', '1 10\n2\n3\n', '2 5\n2 3\n4 4\n'], None),
    ('las monedas por dentro, y era por fuera', 'cpp', r'''
int main() {
    int n, x;
    cin >> n >> x;
    vector<int> c(n);
    for (int& y : c) cin >> y;
    vector<long long> f(x + 1);
    f[0] = 1;
    for (int y : c) {
        for (int s = 1; s <= x; s++) {
            if (y <= s) f[s] += f[s - y];
        }
    }
    cout << f[x] << "\n";
}
''', '    for (int y : c) {\n        for (int s = 1; s <= x; s++) {\n', '    for (int s = 1; s <= x; s++) {\n        for (int y : c) {\n',
     ['3 9\n2 3 5\n', '2 4\n1 2\n', '1 3\n2\n'], None),
    ('al volver no se deja como estaba', 'cpp', r'''
int n, a[10];
bool usada[10];
vector<int> v;
void prueba(int k) {
    if (k == n) {
        for (int x : v) cout << x << ' ';
        cout << "\n";
        return;
    }
    for (int i = 0; i < n; i++) {
        if (usada[i]) continue;
        usada[i] = true;
        v.push_back(a[i]);
        prueba(k + 1);
        v.pop_back();
        usada[i] = false;
    }
}
int main() {
    cin >> n;
    for (int i = 0; i < n; i++) cin >> a[i];
    prueba(0);
}
''', '        usada[i] = false;\n', '',
     ['2\n1 2\n', '3\n3 1 2\n', '1\n4\n'], None),
    ('al volver no se quita', 'cpp', r'''
int n, a[10];
bool usada[10];
vector<int> v;
void prueba(int k) {
    if (k == n) {
        for (int x : v) cout << x << ' ';
        cout << "\n";
        return;
    }
    for (int i = 0; i < n; i++) {
        if (usada[i]) continue;
        usada[i] = true;
        v.push_back(a[i]);
        prueba(k + 1);
        v.pop_back();
        usada[i] = false;
    }
}
int main() {
    cin >> n;
    for (int i = 0; i < n; i++) cin >> a[i];
    prueba(0);
}
''', '        v.pop_back();\n', '',
     ['2\n1 2\n', '3\n3 1 2\n', '1\n4\n'], None),
    ('de l a r hay r - l + 1', 'cpp', r'''
int main() {
    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int& y : a) cin >> y;
    int l = 0, s = 0, mejor = 0;
    for (int r = 0; r < n; r++) {
        s += a[r];
        while (s > k) s -= a[l++];
        mejor = max(mejor, r - l + 1);
    }
    cout << mejor << "\n";
}
''', 'r - l + 1', 'r - l',
     ['5 7\n2 3 1 4 9\n', '1 5\n5\n', '3 1\n2 2 2\n', '4 100\n1 2 3 4\n'], None),
    ('la distancia no aumenta', 'cpp', r'''
int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> g(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    vector<int> d(n + 1, -1);
    queue<int> q;
    d[1] = 0;
    q.push(1);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : g[u]) {
            if (d[v] == -1) {
                d[v] = d[u] + 1;
                q.push(v);
            }
        }
    }
    cout << d[n] << "\n";
}
''', 'd[v] = d[u] + 1', 'd[v] = d[u]',
     ['3 2\n1 2\n2 3\n', '2 1\n1 2\n', '4 3\n1 2\n2 4\n1 3\n'], None),
    ('parejas: la j, desde la i', 'python', '''
n, x = map(int, input().split())
a = list(map(int, input().split()))
c = 0
for i in range(n):
    for j in range(i + 1, n):
        if a[i] + a[j] == x:
            c += 1
print(c)
''', 'range(i + 1, n)', 'range(n)',
     ['4 5\n1 4 2 3\n', '3 2\n1 1 1\n', '1 2\n1\n', '5 10\n5 5 5 1 9\n'], None),
    ('no se le da nada a la primera casilla', 'python', '''
n, x = map(int, input().split())
c = list(map(int, input().split()))
f = [0] * (x + 1)
f[0] = 1
for s in range(1, x + 1):
    for y in c:
        if y <= s:
            f[s] += f[s - y]
print(f[x])
''', 'f[0] = 1\n', '',
     ['3 9\n2 3 5\n', '1 3\n2\n', '2 4\n1 2\n'], None),
    ('la última racha no se mira', 'python', '''
s = input()
mejor, racha = 0, 1
for i in range(1, len(s)):
    if s[i] == s[i - 1]:
        racha += 1
    else:
        mejor = max(mejor, racha)
        racha = 1
mejor = max(mejor, racha)
print(mejor)
''', '        racha = 1\nmejor = max(mejor, racha)\n', '        racha = 1\n',
     ['ATTCGGGA\n', 'AAAA\n', 'ABBB\n', 'A\n'], 'mejor = max(mejor, racha)'),
    ('le falta un else', 'python', '''
x = int(input())
if x > 10:
    x -= 10
elif x > 5:
    x += 100
print(x)
''', 'elif x > 5', 'if x > 5',
     ['17\n', '7\n', '3\n', '12\n'], None),
    ('un grafo sin sentidos, apuntado solo en uno', 'python', '''
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
visto = [False] * (n + 1)
def ve(u):
    visto[u] = True
    for v in g[u]:
        if not visto[v]:
            ve(v)
c = 0
for i in range(1, n + 1):
    if not visto[i]:
        c += 1
        ve(i)
print(c)
''', '    g[b].append(a)\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 3\n4 1\n3 1\n2 3\n'], None),
    ('lo mismo, con pesos', 'python', '''
import heapq
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, w = map(int, input().split())
    g[a].append((b, w))
    g[b].append((a, w))
d = [10 ** 9] * (n + 1)
d[1] = 0
q = [(0, 1)]
while q:
    x, u = heapq.heappop(q)
    if x > d[u]:
        continue
    for v, w in g[u]:
        if d[u] + w < d[v]:
            d[v] = d[u] + w
            heapq.heappush(q, (d[v], v))
print(d[n])
''', '    g[b].append((a, w))\n', '',
     ['3 2\n3 2 5\n2 1 4\n', '2 1\n2 1 7\n', '3 3\n1 2 1\n3 2 1\n1 3 9\n'], None),
    ('no se cuenta a él mismo', 'python', '''
n = int(input())
h = [[] for _ in range(n + 1)]
if n > 1:
    for i, p in enumerate(map(int, input().split()), 2):
        h[p].append(i)
def alto(u):
    m = 0
    for v in h[u]:
        m = max(m, alto(v))
    return m + 1
print(alto(1))
''', 'return m + 1', 'return m',
     ['4\n1 1 2\n', '1\n', '3\n1 2\n'], None),
    ('l + r / 2', 'python', '''
n, x = map(int, input().split())
a = list(map(int, input().split()))
l, r, en = 0, n - 1, -1
for k in range(50):
    if l > r:
        break
    m = (l + r) // 2
    if a[m] == x:
        en = m
        break
    if a[m] < x:
        l = m + 1
    else:
        r = m - 1
print(en)
''', '(l + r) // 2', 'l + r // 2',
     ['5 9\n1 3 5 7 9\n', '5 7\n1 3 5 7 9\n', '4 2\n1 2 3 4\n', '6 1\n1 2 3 4 5 6\n'], None),
    ('una división entera', 'python', '''
n = int(input())
s = sum(map(int, input().split()))
print(s / n)
''', 's / n', 's // n',
     ['2\n1 2\n', '3\n1 1 2\n', '1\n5\n'], None),
    ('la mochila, recorrida al revés', 'python', '''
n, x = map(int, input().split())
p = list(map(int, input().split()))
v = list(map(int, input().split()))
f = [0] * (x + 1)
for i in range(n):
    for j in range(x, p[i] - 1, -1):
        f[j] = max(f[j], f[j - p[i]] + v[i])
print(f[x])
''', 'range(x, p[i] - 1, -1)', 'range(p[i], x + 1)',
     ['4 10\n4 8 5 3\n5 12 8 1\n', '1 10\n2\n3\n', '2 5\n2 3\n4 4\n'], 'range(x, p[i] - 1, -1)'),
    ('las monedas por dentro, y era por fuera', 'python', '''
n, x = map(int, input().split())
c = list(map(int, input().split()))
f = [0] * (x + 1)
f[0] = 1
for y in c:
    for s in range(1, x + 1):
        if y <= s:
            f[s] += f[s - y]
print(f[x])
''', 'for y in c:\n    for s in range(1, x + 1):\n', 'for s in range(1, x + 1):\n    for y in c:\n',
     ['3 9\n2 3 5\n', '2 4\n1 2\n', '1 3\n2\n'], None),
    ('al volver no se deja como estaba', 'python', '''
n = int(input())
a = input().split()
usada = [False] * n
v = []
def prueba(k):
    if k == n:
        print(*v)
        return
    for i in range(n):
        if usada[i]:
            continue
        usada[i] = True
        v.append(a[i])
        prueba(k + 1)
        v.pop()
        usada[i] = False
prueba(0)
''', '        usada[i] = False\n', '',
     ['2\n1 2\n', '3\n3 1 2\n', '1\n4\n'], None),
    ('al volver no se quita', 'python', '''
n = int(input())
a = input().split()
usada = [False] * n
v = []
def prueba(k):
    if k == n:
        print(*v)
        return
    for i in range(n):
        if usada[i]:
            continue
        usada[i] = True
        v.append(a[i])
        prueba(k + 1)
        v.pop()
        usada[i] = False
prueba(0)
''', '        v.pop()\n', '',
     ['2\n1 2\n', '3\n3 1 2\n', '1\n4\n'], None),
    ('de l a r hay r - l + 1', 'python', '''
n, k = map(int, input().split())
a = list(map(int, input().split()))
l = s = mejor = 0
for r in range(n):
    s += a[r]
    while s > k:
        s -= a[l]
        l += 1
    mejor = max(mejor, r - l + 1)
print(mejor)
''', 'r - l + 1', 'r - l',
     ['5 7\n2 3 1 4 9\n', '1 5\n5\n', '3 1\n2 2 2\n', '4 100\n1 2 3 4\n'], None),
    ('la distancia no aumenta', 'python', '''
from collections import deque
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
d = [-1] * (n + 1)
d[1] = 0
q = deque([1])
while q:
    u = q.popleft()
    for v in g[u]:
        if d[v] == -1:
            d[v] = d[u] + 1
            q.append(v)
print(d[n])
''', 'd[v] = d[u] + 1', 'd[v] = d[u]',
     ['3 2\n1 2\n2 3\n', '2 1\n1 2\n', '4 3\n1 2\n2 4\n1 3\n'], None),
    ('no se marca al entrar', 'cpp', r'''
vector<int> g[100];
bool visto[100];
void ve(int u) {
    visto[u] = true;
    for (int v : g[u]) {
        if (!visto[v]) ve(v);
    }
}
int main() {
    int n, m;
    cin >> n >> m;
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    int c = 0;
    for (int i = 1; i <= n; i++) {
        if (!visto[i]) {
            c++;
            ve(i);
        }
    }
    cout << c << "\n";
}
''', '    visto[u] = true;\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 4\n4 1\n3 1\n2 3\n1 2\n'], 'visto[v] = true;'),
    ('no se marca después de mirar', 'cpp', r'''
vector<int> g[100];
bool visto[100];
void ve(int u) {
    if (visto[u]) return;
    visto[u] = true;
    for (int v : g[u]) ve(v);
}
int main() {
    int n, m;
    cin >> n >> m;
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    int c = 0;
    for (int i = 1; i <= n; i++) {
        if (!visto[i]) {
            c++;
            ve(i);
        }
    }
    cout << c << "\n";
}
''', '    visto[u] = true;\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 4\n4 1\n3 1\n2 3\n1 2\n'], None),
    ('no se marca al meterlo en la cola', 'cpp', r'''
int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> g(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    vector<bool> visto(n + 1);
    queue<int> q;
    q.push(1);
    visto[1] = true;
    int c = 0;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        c++;
        for (int v : g[u]) {
            if (!visto[v]) {
                visto[v] = true;
                q.push(v);
            }
        }
    }
    cout << c << "\n";
}
''', '                visto[v] = true;\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 4\n4 1\n3 1\n2 3\n1 2\n', '3 3\n1 2\n2 3\n1 3\n'], None),
    ('un while que no avanza', 'cpp', r'''
int main() {
    int n, i = 0, s = 0;
    cin >> n;
    while (i < n) {
        s += i;
        i++;
    }
    cout << s << "\n";
}
''', '        i++;\n', '',
     ['4\n', '1\n', '7\n'], None),
    ('un contador que no cuenta', 'cpp', r'''
int main() {
    int n, k, cuantos = 0;
    cin >> n >> k;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        if (x > k) {
            cuantos++;
        }
    }
    cout << cuantos << "\n";
}
''', '            cuantos++;\n', '',
     ['4 2\n1 2 3 4\n', '2 5\n1 2\n'], None),
    ('un = por un ==', 'cpp', r'''
int main() {
    int a, b;
    cin >> a >> b;
    if (a == b) cout << "si\n";
    else cout << "no\n";
}
''', 'a == b', 'a = b',
     ['4 4\n', '1 2\n'], None),
    ('no se para al llegar al final', 'cpp', r'''
int n;
vector<int> v;
void f(int k) {
    if (k == n) {
        for (int x : v) cout << x;
        cout << "\n";
        return;
    }
    for (int x = 0; x < 2; x++) {
        v.push_back(x);
        f(k + 1);
        v.pop_back();
    }
}
int main() {
    cin >> n;
    f(0);
}
''', '        return;\n', '',
     ['1\n', '2\n'], None),
    ('una búsqueda que no acaba', 'cpp', r'''
int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int& y : a) cin >> y;
    int l = 0, r = n - 1;
    while (l < r) {
        int m = (l + r) / 2;
        if (a[m] < x) l = m + 1;
        else r = m;
    }
    cout << l << "\n";
}
''', 'l = m + 1', 'l = m',
     ['5 9\n1 3 5 7 9\n', '5 7\n1 3 5 7 9\n', '4 2\n1 2 3 4\n'], None),
    ('se sale por el final', 'cpp', r'''
int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& y : a) cin >> y;
    int c = 0;
    for (int i = 0; i < n - 1; i++) {
        if (a[i] < a[i + 1]) c++;
    }
    cout << c << "\n";
}
''', 'i < n - 1', 'i < n',
     ['5\n1 3 2 7 9\n', '1\n5\n', '4\n4 3 2 1\n'], None),
    ('se salta el caso base', 'cpp', r'''
int f(int n) {
    if (n <= 1) return 1;
    return f(n - 1) + f(n - 2);
}
int main() {
    int n;
    cin >> n;
    cout << f(n) << "\n";
}
''', 'n <= 1', 'n == 1',
     ['5\n', '1\n', '3\n'], None),
    ('no se marca al entrar', 'python', '''
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
visto = [False] * (n + 1)
def ve(u):
    visto[u] = True
    for v in g[u]:
        if not visto[v]:
            ve(v)
c = 0
for i in range(1, n + 1):
    if not visto[i]:
        c += 1
        ve(i)
print(c)
''', '    visto[u] = True\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 4\n4 1\n3 1\n2 3\n1 2\n'], 'visto[v] = True'),
    ('no se marca después de mirar', 'python', '''
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
visto = set()
def ve(u):
    if u in visto:
        return
    visto.add(u)
    for v in g[u]:
        ve(v)
c = 0
for i in range(1, n + 1):
    if i not in visto:
        c += 1
        ve(i)
print(c)
''', '    visto.add(u)\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '4 4\n4 1\n3 1\n2 3\n1 2\n'], None),
    ('no se marca al meterlo en la cola', 'python', '''
from collections import deque
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
visto = [False] * (n + 1)
visto[1] = True
q = deque([1])
c = 0
while q:
    u = q.popleft()
    c += 1
    for v in g[u]:
        if not visto[v]:
            visto[v] = True
            q.append(v)
print(c)
''', '            visto[v] = True\n', '',
     ['4 2\n2 1\n4 3\n', '3 2\n3 1\n2 1\n', '2 0\n', '3 3\n1 2\n2 3\n1 3\n'], None),
    ('un while que no avanza', 'python', '''
n = int(input())
i = s = 0
while i < n:
    s += i
    i += 1
print(s)
''', '    i += 1\n', '',
     ['4\n', '1\n', '7\n'], None),
    ('un contador que no cuenta', 'python', '''
n, k = map(int, input().split())
cuantos = 0
for x in map(int, input().split()):
    if x > k:
        cuantos += 1
print(cuantos)
''', 'cuantos += 1', 'pass',
     ['4 2\n1 2 3 4\n', '2 5\n1 2\n'], None),
    ('no se para al llegar al final', 'python', '''
n = int(input())
v = []
def f(k):
    if k == n:
        print(*v)
        return
    for x in range(2):
        v.append(x)
        f(k + 1)
        v.pop()
f(0)
''', '        return\n', '',
     ['1\n', '2\n'], None),
    ('una búsqueda que no acaba', 'python', '''
n, x = map(int, input().split())
a = list(map(int, input().split()))
l, r = 0, n - 1
while l < r:
    m = (l + r) // 2
    if a[m] < x:
        l = m + 1
    else:
        r = m
print(l)
''', 'l = m + 1', 'l = m',
     ['5 9\n1 3 5 7 9\n', '5 7\n1 3 5 7 9\n'], None),
    ('se sale por el final', 'python', '''
n = int(input())
a = list(map(int, input().split()))
c = 0
for i in range(n - 1):
    if a[i] < a[i + 1]:
        c += 1
print(c)
''', 'range(n - 1)', 'range(n)',
     ['5\n1 3 2 7 9\n', '1\n5\n', '4\n4 3 2 1\n'], None),
    ('se salta el caso base', 'python', '''
def f(n):
    if n <= 1:
        return 1
    return f(n - 1) + f(n - 2)
print(f(int(input())))
''', 'n <= 1', 'n == 1',
     ['5\n', '1\n', '3\n'], None),
]
