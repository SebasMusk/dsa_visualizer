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
    ('escribe NO y sigue', 'cpp', r'''
int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    for (int i = 1; i < n; i++) {
        if (a[i] < a[i - 1]) {
            cout << "NO\n";
            return 0;
        }
    }
    cout << "YES\n";
}
''', '            return 0;\n', '',
     ['3\n1 3 2\n', '3\n1 2 3\n', '4\n4 3 2 1\n', '1\n7\n'], None),
    ('escribe NO en una línea y sigue', 'cpp', r'''
int main() {
    int n, x;
    cin >> n;
    for (int i = 0; i < n; i++) {
        cin >> x;
        if (x < 0) { cout << "NO\n"; return 0; }
    }
    cout << "YES\n";
}
''', '{ cout << "NO\\n"; return 0; }', 'cout << "NO\\n";',
     ['3\n1 -3 2\n', '3\n1 2 3\n', '4\n-4 -3 -2 -1\n', '1\n7\n'], None),
    ('un break solo sale del bucle', 'cpp', r'''
void resuelve() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    for (int i = 1; i < n; i++) {
        if (a[i] < a[i - 1]) {
            cout << "NO\n";
            return;
        }
    }
    cout << "YES\n";
}
int main() {
    int t;
    cin >> t;
    while (t--) resuelve();
}
''', 'return;', 'break;',
     ['2\n3\n1 3 2\n3\n1 2 3\n', '1\n4\n4 3 2 1\n', '1\n1\n7\n'], None),
    ('la racha no vuelve a empezar', 'cpp', r'''
int main() {
    int n;
    cin >> n;
    int racha = 0, mejor = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        if (x == 1) racha++;
        else racha = 0;
        mejor = max(mejor, racha);
    }
    cout << mejor << "\n";
}
''', '        else racha = 0;\n', '',
     ['5\n1 1 0 1 1\n', '3\n0 0 1\n', '4\n1 1 1 1\n', '6\n1 0 1 1 0 1\n'], None),
    ('escribe en cada vuelta', 'cpp', r'''
int main() {
    int n;
    cin >> n;
    long long s = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        s += x;
    }
    cout << s << "\n";
}
''', '    }\n    cout << s << "\\n";', '        cout << s << "\\n";\n    }',
     ['3\n1 2 3\n', '1\n5\n', '2\n4 4\n'], '}\n    cout << s << "\\n";'),
    ('escribe NO y sigue', 'python', '''
n = int(input())
a = list(map(int, input().split()))
for i in range(1, n):
    if a[i] < a[i - 1]:
        print("NO")
        exit()
print("YES")
''', '        exit()\n', '',
     ['3\n1 3 2\n', '3\n1 2 3\n', '4\n4 3 2 1\n', '1\n7\n'], None),
    ('un break solo sale del bucle', 'python', '''
def resuelve():
    n = int(input())
    a = list(map(int, input().split()))
    for i in range(1, n):
        if a[i] < a[i - 1]:
            print("NO")
            return
    print("YES")
for _ in range(int(input())):
    resuelve()
''', 'return', 'break',
     ['2\n3\n1 3 2\n3\n1 2 3\n', '1\n4\n4 3 2 1\n', '1\n1\n7\n'], None),
    ('el else era del for', 'python', '''
n = int(input())
for d in range(2, n):
    if n % d == 0:
        print("no")
        break
else:
    print("primo")
''', 'else:\n    print("primo")', '    else:\n        print("primo")',
     ['7\n', '9\n', '4\n', '2\n', '25\n'], 'else:\n    print("primo")'),
    ('la racha no vuelve a empezar', 'python', '''
n = int(input())
racha = mejor = 0
for x in map(int, input().split()):
    if x == 1:
        racha += 1
    else:
        racha = 0
    mejor = max(mejor, racha)
print(mejor)
''', '    else:\n        racha = 0\n', '',
     ['5\n1 1 0 1 1\n', '3\n0 0 1\n', '4\n1 1 1 1\n', '6\n1 0 1 1 0 1\n'], None),
    ('cada vuelta pisa lo que se sabía', 'cpp', '''
int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    bool ok = true;
    for (int i = 1; i < n; i++) {
        if (a[i] < a[i - 1]) ok = false;
    }
    cout << (ok ? "YES" : "NO") << endl;
}
''', 'ok = false;\n', 'ok = false;\n        else ok = true;\n',
     ['4\n1 3 2 5\n', '3\n1 2 3\n', '4\n4 3 2 1\n', '3\n1 3 2\n', '2\n5 6\n'], 'if (a[i] < a[i - 1]) ok = false;'),
    ('cada vuelta pisa lo que se sabía', 'python', '''
n = int(input())
a = list(map(int, input().split()))
ok = True
for i in range(1, n):
    if a[i] < a[i - 1]:
        ok = False
print("YES" if ok else "NO")
''', 'ok = False\n', 'ok = False\n    else:\n        ok = True\n',
     ['4\n1 3 2 5\n', '3\n1 2 3\n', '4\n4 3 2 1\n', '3\n1 3 2\n', '2\n5 6\n'], 'ok = False'),
    ('se queda con la última comparación', 'python', '''
n = int(input())
a = list(map(int, input().split()))
ok = True
for i in range(1, n):
    if a[i] < a[i - 1]:
        ok = False
print("YES" if ok else "NO")
''', '    if a[i] < a[i - 1]:\n        ok = False\n', '    ok = a[i] >= a[i - 1]\n',
     ['4\n1 3 2 5\n', '3\n1 2 3\n', '4\n4 3 2 1\n', '3\n1 3 2\n', '2\n5 6\n'], 'ok = ok and a[i] >= a[i - 1]'),
    ('las casillas empiezan en 0', 'cpp', '''
int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> g(n);
    while (m--) {
        int a, b;
        cin >> a >> b;
        a--, b--;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    vector<bool> visto(n);
    function<void(int)> dfs = [&](int u) {
        visto[u] = true;
        for (int v : g[u]) if (!visto[v]) dfs(v);
    };
    int c = 0;
    for (int i = 0; i < n; i++) if (!visto[i]) c++, dfs(i);
    cout << c;
}
''', '        a--, b--;\n', '',
     ['6 6\n1 2\n1 3\n2 4\n3 4\n4 5\n5 6\n', '3 1\n1 2\n', '1 0\n', '4 3\n1 2\n2 3\n3 4\n', '5 4\n1 3\n3 5\n5 2\n2 4\n'], None),
    ('las casillas empiezan en 0', 'python', '''
n, m = map(int, input().split())
g = [[] for _ in range(n)]
for _ in range(m):
    a, b = map(int, input().split())
    a -= 1
    b -= 1
    g[a].append(b)
    g[b].append(a)
visto = [False] * n
def dfs(u):
    visto[u] = True
    for v in g[u]:
        if not visto[v]:
            dfs(v)
c = 0
for i in range(n):
    if not visto[i]:
        c += 1
        dfs(i)
print(c)
''', '    a -= 1\n    b -= 1\n', '',
     ['6 6\n1 2\n1 3\n2 4\n3 4\n4 5\n5 6\n', '3 1\n1 2\n', '1 0\n', '4 3\n1 2\n2 3\n3 4\n', '5 4\n1 3\n3 5\n5 2\n2 4\n'], 'a, b = a - 1, b - 1'),
    ('no la saca nadie de la cola', 'cpp', '''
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
    vector<int> dist(n + 1, -1);
    queue<int> q;
    q.push(1);
    dist[1] = 0;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : g[u]) {
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
        }
    }
    for (int i = 1; i <= n; i++) cout << dist[i] << " ";
}
''', '        q.pop();\n', '',
     ['6 6\n1 2\n1 3\n2 4\n3 4\n4 5\n5 6\n', '3 1\n1 2\n', '1 0\n', '4 3\n1 2\n2 3\n3 4\n', '5 4\n1 3\n3 5\n5 2\n2 4\n'], None),
    ('no la saca nadie de la cola', 'python', '''
from collections import deque
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
dist = [-1] * (n + 1)
q = deque([1])
dist[1] = 0
while q:
    u = q.popleft()
    for v in g[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            q.append(v)
print(*dist[1:])
''', 'q.popleft()', 'q[0]',
     ['6 6\n1 2\n1 3\n2 4\n3 4\n4 5\n5 6\n', '3 1\n1 2\n', '1 0\n', '4 3\n1 2\n2 3\n3 4\n', '5 4\n1 3\n3 5\n5 2\n2 4\n'], 'u = q.popleft()'),
    ('une los dos, y no sus raíces', 'cpp', '''
vector<int> p;
int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
int main() {
    int n, m;
    cin >> n >> m;
    p.resize(n + 1);
    iota(p.begin(), p.end(), 0);
    int c = n;
    while (m--) {
        int a, b;
        cin >> a >> b;
        if (find(a) != find(b)) {
            p[find(a)] = find(b);
            c--;
        }
    }
    cout << c;
}
''', 'p[find(a)] = find(b)', 'p[a] = b',
     ['5 4\n1 2\n1 3\n2 4\n3 4\n', '4 3\n1 2\n1 3\n1 4\n', '3 0\n', '4 4\n2 1\n2 3\n2 4\n1 4\n', '5 7\n3 1\n4 2\n1 2\n1 3\n4 2\n4 1\n5 2\n', '3 7\n1 2\n2 1\n2 1\n1 3\n3 2\n1 3\n1 3\n', '4 3\n2 1\n3 2\n2 3\n', '4 3\n2 4\n3 1\n3 2\n', '4 3\n3 1\n3 2\n1 3\n', '5 2\n3 5\n3 4\n'], None),
    ('une los dos, y no sus raíces', 'python', '''
n, m = map(int, input().split())
p = list(range(n + 1))
def find(x):
    while p[x] != x:
        x = p[x]
    return x
c = n
for _ in range(m):
    a, b = map(int, input().split())
    if find(a) != find(b):
        p[find(a)] = find(b)
        c -= 1
print(c)
''', 'p[find(a)] = find(b)', 'p[a] = b',
     ['5 4\n1 2\n1 3\n2 4\n3 4\n', '4 3\n1 2\n1 3\n1 4\n', '3 0\n', '4 4\n2 1\n2 3\n2 4\n1 4\n', '5 7\n3 1\n4 2\n1 2\n1 3\n4 2\n4 1\n5 2\n', '3 7\n1 2\n2 1\n2 1\n1 3\n3 2\n1 3\n1 3\n', '4 3\n2 1\n3 2\n2 3\n', '4 3\n2 4\n3 1\n3 2\n', '4 3\n3 1\n3 2\n1 3\n', '5 2\n3 5\n3 4\n'], None),
    ('mira la casilla antes de saber si existe', 'cpp', '''
int n, m;
vector<string> g;
void dfs(int x, int y) {
    if (x < 0 || y < 0 || x >= n || y >= m || g[x][y] == '#') return;
    g[x][y] = '#';
    dfs(x + 1, y); dfs(x - 1, y); dfs(x, y + 1); dfs(x, y - 1);
}
int main() {
    cin >> n >> m;
    g.resize(n);
    for (auto& f : g) cin >> f;
    int c = 0;
    for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) if (g[i][j] == '.') c++, dfs(i, j);
    cout << c;
}
''', "x < 0 || y < 0 || x >= n || y >= m || g[x][y] == '#'", "g[x][y] == '#' || x < 0 || y < 0 || x >= n || y >= m",
     ['3 4\n....\n.##.\n....\n', '1 1\n.\n', '2 2\n#.\n.#\n', '3 3\n.#.\n###\n.#.\n'], None),
    ('mira la casilla antes de saber si existe', 'python', '''
import sys
sys.setrecursionlimit(10000)
n, m = map(int, input().split())
g = [list(input()) for _ in range(n)]
def dfs(x, y):
    if x < 0 or y < 0 or x >= n or y >= m or g[x][y] == "#":
        return
    g[x][y] = "#"
    dfs(x + 1, y); dfs(x - 1, y); dfs(x, y + 1); dfs(x, y - 1)
c = 0
for i in range(n):
    for j in range(m):
        if g[i][j] == ".":
            c += 1
            dfs(i, j)
print(c)
''', 'x < 0 or y < 0 or x >= n or y >= m or g[x][y] == "#"', 'g[x][y] == "#" or x < 0 or y < 0 or x >= n or y >= m',
     ['3 4\n....\n.##.\n....\n', '1 1\n.\n', '2 2\n#.\n.#\n', '3 3\n.#.\n###\n.#.\n'], None),
    ('guarda la misma lista, y luego la cambia', 'python', '''
n = int(input())
res = []
def pon(i, sol):
    if i == n:
        res.append(sol[:])
        return
    for x in 0, 1:
        sol.append(x)
        pon(i + 1, sol)
        sol.pop()
pon(0, [])
for r in res:
    print(*r)
''', 'sol[:]', 'sol',
     ['2\n', '1\n', '3\n'], None),
    ('de 0 a n - 1, y era de 1 a n', 'cpp', '''
int main() {
    int n;
    cin >> n;
    long long f = 1;
    for (int i = 1; i <= n; i++) f *= i;
    cout << f;
}
''', 'int i = 1; i <= n', 'int i = 0; i < n',
     ['3\n', '5\n', '1\n', '0\n', '4\n', '2\n'], None),
    ('de 0 a n - 1, y era de 1 a n', 'python', '''
n = int(input())
for i in range(1, n + 1):
    print(i * i, end=" ")
''', 'range(1, n + 1)', 'range(n)',
     ['3\n', '5\n', '1\n', '4\n', '2\n'], None),
    ('no actualiza el mejor', 'cpp', '''
int main() {
    int n;
    cin >> n;
    int mejor = -1, en = 0;
    for (int i = 0; i < n; i++) { int x; cin >> x; if (x > mejor) { mejor = x; en = i; } }
    cout << en;
}
''', 'mejor = x; en = i;', 'en = i;',
     ['3\n1 9 4\n', '2\n1 3\n', '2\n2 2\n', '5\n1 5 2 9 3\n', '4\n9 1 2 3\n', '6\n1 2 6 4 5 3\n'], 'mejor = x;'),
    ('los dos se quedan con lo mismo', 'cpp', '''
int main() {
    int a, b;
    cin >> a >> b;
    if (a > b) { int t = a; a = b; b = t; }
    cout << a << " " << b;
}
''', 'int t = a; a = b; b = t;', 'a = b; b = a;',
     ['3 1\n', '1 3\n', '2 2\n', '5 2\n', '7 7\n', '9 1\n'], 'swap(a, b);'),
    ('dice que hay, y se pedía cuántos', 'python', '''
s = input()
t = 0
for c in s:
    if c in "aeiou":
        t += 1
print(t)
''', 't += 1', 't = 1',
     ['banana\n', 'xyz\n', 'aeiou\n', 'programacion\n', 'a\n', 'zzz\n'], 't += 1'),
    ('Floyd con la k dentro', 'cpp', '''
int main() {
    int n, m;
    cin >> n >> m;
    const int INF = 1e9;
    vector<vector<int>> d(n, vector<int>(n, INF));
    for (int i = 0; i < n; i++) d[i][i] = 0;
    while (m--) {
        int a, b, w;
        cin >> a >> b >> w;
        d[a][b] = min(d[a][b], w);
        d[b][a] = min(d[b][a], w);
    }
    for (int k = 0; k < n; k++)
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
    int s = 0;
    for (auto& f : d) for (int x : f) s = max(s, x);
    cout << s;
}
''', '    for (int k = 0; k < n; k++)\n        for (int i = 0; i < n; i++)\n            for (int j = 0; j < n; j++)\n', '    for (int i = 0; i < n; i++)\n        for (int j = 0; j < n; j++)\n            for (int k = 0; k < n; k++)\n',
     ['5 4\n1 0 1\n3 2 6\n0 3 2\n4 1 5\n', '5 4\n4 3 9\n1 4 1\n0 1 2\n2 4 1\n', '7 6\n3 4 5\n1 0 3\n6 2 4\n2 0 3\n5 1 2\n4 5 7\n', '6 5\n0 1 5\n5 2 8\n4 2 6\n1 2 4\n3 1 2\n', '7 6\n3 2 1\n4 3 9\n1 2 2\n0 3 1\n6 1 1\n5 1 6\n', '6 5\n5 0 6\n4 0 7\n3 1 9\n2 0 9\n1 5 8\n', '4 3\n1 3 6\n0 2 3\n2 3 7\n', '6 5\n1 3 8\n5 0 5\n4 2 5\n2 0 1\n0 3 1\n'], 'for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) for (int j'),
    ('Floyd con la k dentro', 'python', '''
n, m = map(int, input().split())
INF = 10 ** 9
d = [[INF] * n for _ in range(n)]
for i in range(n):
    d[i][i] = 0
for _ in range(m):
    a, b, w = map(int, input().split())
    d[a][b] = min(d[a][b], w)
    d[b][a] = min(d[b][a], w)
for k in range(n):
    for i in range(n):
        for j in range(n):
            d[i][j] = min(d[i][j], d[i][k] + d[k][j])
print(max(map(max, d)))
''', 'for k in range(n):\n    for i in range(n):\n        for j in range(n):\n            d', 'for i in range(n):\n    for j in range(n):\n        for k in range(n):\n            d',
     ['5 4\n1 0 1\n3 2 6\n0 3 2\n4 1 5\n', '5 4\n4 3 9\n1 4 1\n0 1 2\n2 4 1\n', '7 6\n3 4 5\n1 0 3\n6 2 4\n2 0 3\n5 1 2\n4 5 7\n', '6 5\n0 1 5\n5 2 8\n4 2 6\n1 2 4\n3 1 2\n', '7 6\n3 2 1\n4 3 9\n1 2 2\n0 3 1\n6 1 1\n5 1 6\n', '6 5\n5 0 6\n4 0 7\n3 1 9\n2 0 9\n1 5 8\n', '4 3\n1 3 6\n0 2 3\n2 3 7\n', '6 5\n1 3 8\n5 0 5\n4 2 5\n2 0 1\n0 3 1\n'], 'for k in range(n): for i in range(n): for j in range(n):'),
    ('los múltiplos, de uno en uno', 'cpp', '''
int main() {
    int n;
    cin >> n;
    vector<bool> p(n + 1, true);
    int c = 0;
    for (int i = 2; i <= n; i++) {
        if (!p[i]) continue;
        c++;
        for (int j = 2 * i; j <= n; j += i) p[j] = false;
    }
    cout << c;
}
''', 'j += i', 'j++',
     ['10\n', '30\n', '2\n', '1\n', '7\n', '50\n'], None),
    ('los múltiplos, de uno en uno', 'python', '''
n = int(input())
p = [True] * (n + 1)
c = 0
for i in range(2, n + 1):
    if p[i]:
        c += 1
        for j in range(2 * i, n + 1, i):
            p[j] = False
print(c)
''', 'n + 1, i)', 'n + 1)',
     ['10\n', '30\n', '2\n', '1\n', '7\n', '50\n'], None),
    ('la tabla empezaba en 1', 'cpp', '''
int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    vector<int> dp(n, 1);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++)
            if (a[j] < a[i]) dp[i] = max(dp[i], dp[j] + 1);
    cout << *max_element(dp.begin(), dp.end());
}
''', 'dp(n, 1)', 'dp(n)',
     ['5\n1 3 2 4 5\n', '1\n7\n', '4\n4 3 2 1\n', '6\n1 2 9 3 4 5\n', '3\n5 5 5\n'], None),
    ('las distancias empezaban en -1', 'cpp', '''
int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> g(n);
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    vector<int> dist(n, -1);
    queue<int> q;
    q.push(0);
    dist[0] = 0;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : g[u]) if (dist[v] < 0) dist[v] = dist[u] + 1, q.push(v);
    }
    for (int x : dist) cout << x << " ";
}
''', 'dist(n, -1)', 'dist(n)',
     ['6 6\n0 1\n0 2\n1 3\n2 3\n3 4\n4 5\n', '3 1\n0 1\n', '1 0\n', '4 3\n0 1\n1 2\n2 3\n', '5 4\n0 2\n2 4\n4 1\n1 3\n'], None),
    ('no va hacia un lado', 'cpp', '''
int main() {
    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto& f : g) cin >> f;
    int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
    int c = 0;
    for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) {
        if (g[i][j] != '.') continue;
        c++;
        queue<pair<int, int>> q;
        q.push({i, j});
        g[i][j] = '#';
        while (!q.empty()) {
            auto [x, y] = q.front();
            q.pop();
            for (int k = 0; k < 4; k++) {
                int a = x + dx[k], b = y + dy[k];
                if (a < 0 || b < 0 || a >= n || b >= m || g[a][b] != '.') continue;
                g[a][b] = '#';
                q.push({a, b});
            }
        }
    }
    cout << c;
}
''', '{0, 0, 1, -1}', '{0, 0, 1, 1}',
     ['3 5\n..#..\n#...#\n..#..\n', '4 4\n#..#\n..#.\n.#..\n....\n', '2 3\n..#\n#..\n', '1 5\n.#.#.\n', '5 5\n....#\n###..\n....#\n.####\n.....\n', '3 3\n..#\n.#.\n#..\n'], 'dy[] = {0, 0, -1, 1}'),
    ('no va hacia un lado', 'python', '''
n, m = map(int, input().split())
g = [list(input()) for _ in range(n)]
D = [(1, 0), (-1, 0), (0, 1), (0, -1)]
c = 0
for i in range(n):
    for j in range(m):
        if g[i][j] != ".":
            continue
        c += 1
        pila = [(i, j)]
        g[i][j] = "#"
        while pila:
            x, y = pila.pop()
            for dx, dy in D:
                a, b = x + dx, y + dy
                if 0 <= a < n and 0 <= b < m and g[a][b] == ".":
                    g[a][b] = "#"
                    pila.append((a, b))
print(c)
''', '(0, 1), (0, -1)]', '(0, 1), (0, 1)]',
     ['3 5\n..#..\n#...#\n..#..\n', '4 4\n#..#\n..#.\n.#..\n....\n', '2 3\n..#\n#..\n', '1 5\n.#.#.\n', '5 5\n....#\n###..\n....#\n.####\n.....\n', '3 3\n..#\n.#.\n#..\n'], '(0, -1), (0, 1)]'),
    ('no va hacia arriba', 'python', '''
n, m = map(int, input().split())
g = [list(input()) for _ in range(n)]
D = [(1, 0), (-1, 0), (0, 1), (0, -1)]
c = 0
for i in range(n):
    for j in range(m):
        if g[i][j] != ".":
            continue
        c += 1
        pila = [(i, j)]
        g[i][j] = "#"
        while pila:
            x, y = pila.pop()
            for dx, dy in D:
                a, b = x + dx, y + dy
                if 0 <= a < n and 0 <= b < m and g[a][b] == ".":
                    g[a][b] = "#"
                    pila.append((a, b))
print(c)
''', '(1, 0), (-1, 0)', '(1, 0), (1, 0)',
     ['3 5\n..#..\n#...#\n..#..\n', '4 4\n#..#\n..#.\n.#..\n....\n', '2 3\n..#\n#..\n', '1 5\n.#.#.\n', '5 5\n....#\n###..\n....#\n.####\n.....\n', '3 3\n..#\n.#.\n#..\n'], '(-1, 0), (1, 0)'),
    ('mueve el puntero que no es', 'python', '''
n, k = map(int, input().split())
a = sorted(map(int, input().split()))
i, j = 0, n - 1
hay = "NO"
while i < j:
    s = a[i] + a[j]
    if s == k:
        hay = "SI"
        break
    if s < k:
        i += 1
    else:
        j -= 1
print(hay)
''', '        i += 1\n    else:\n        j -= 1', '        j -= 1\n    else:\n        i += 1',
     ['4 9\n1 4 5 7\n', '3 20\n1 2 3\n', '5 6\n1 2 3 4 5\n', '2 5\n2 3\n', '4 3\n1 2 8 9\n'], 'if s > k:'),
    ('no resta el grado', 'cpp', '''
int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> g(n);
    vector<int> faltan(n);
    while (m--) { int a, b; cin >> a >> b; g[a].push_back(b); faltan[b]++; }
    queue<int> q;
    for (int i = 0; i < n; i++) if (faltan[i] == 0) q.push(i);
    int c = 0;
    while (!q.empty()) {
        int u = q.front(); q.pop(); c++;
        for (int v : g[u]) if (--faltan[v] == 0) q.push(v);
    }
    cout << (c == n ? "SI" : "NO");
}
''', '--faltan[v] == 0', 'faltan[v] == 0',
     ['3 2\n0 1\n1 2\n', '3 3\n0 1\n1 2\n2 0\n', '4 4\n0 1\n0 2\n1 3\n2 3\n', '2 0\n', '5 5\n0 1\n1 2\n2 3\n3 1\n3 4\n'], None),
    ('de la ventana no sale ninguno', 'python', '''
n, k = map(int, input().split())
a = list(map(int, input().split()))
s = sum(a[:k])
mejor = s
for i in range(k, n):
    s += a[i] - a[i - k]
    mejor = max(mejor, s)
print(mejor)
''', 'a[i] - a[i - k]', 'a[i]',
     ['5 2\n1 5 3 4 1\n', '3 3\n1 2 3\n', '4 1\n4 9 2 7\n', '6 3\n1 1 9 1 1 1\n', '5 4\n5 4 3 2 1\n'], None),
    ('la mochila, hacia arriba', 'cpp', '''
int main() {
    int n, W;
    cin >> n >> W;
    vector<int> dp(W + 1);
    while (n--) {
        int p, v;
        cin >> p >> v;
        for (int j = W; j >= p; j--) dp[j] = max(dp[j], dp[j - p] + v);
    }
    cout << dp[W];
}
''', 'int j = W; j >= p; j--', 'int j = p; j <= W; j++',
     ['3 5\n2 3\n3 4\n4 5\n', '1 6\n2 5\n', '2 4\n1 1\n3 7\n', '3 10\n5 10\n4 40\n6 30\n', '2 3\n4 9\n5 1\n'], None),
    ('cuenta habitaciones en todas las casillas, con la cola dentro', 'cpp', r'''
int dx[] = {0,0,1,-1};
int dy[] = {1,-1,0,0};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;

    vector<string> grid(n);

    for (int i = 0; i < n; i++)
        cin >> grid[i];
    int rooms = 0;
    queue<pair<int,int>> q ;

    for (int i =0; i<n;i++){
        for (int j = 0; j<m; j++){
            if (grid[i][j] == '#') continue;
            rooms++;
            grid[i][j] = '#';
            q.push({i,j});

            while (!q.empty()){
                auto [x,y] = q.front();
                q.pop();
                for (int d = 0; d <4; d++){
                    int nx = x+ dx[d];
                    int ny = y+dy[d];
                    if ( nx >= 0 && nx < n && ny >= 0 && ny < m && grid[nx][ny] == '.'){
                        grid[nx][ny] = '#';
                        q.push({nx,ny});
                    }
                }
            }
        }
    }
    cout << rooms << "\n";
    return 0;

}
''', "            if (grid[i][j] == '#') continue;\n", '',
     ['5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n', '1 3\n.#.\n', '2 2\n##\n##\n', '3 3\n...\n.#.\n...\n', '4 4\n.#.#\n#.#.\n.#.#\n#.#.\n'], None),
    ('cuenta habitaciones en todas las casillas, con la cola dentro', 'python', '''
from collections import deque
n, m = map(int, input().split())
g = [list(input()) for _ in range(n)]
salas = 0
for i in range(n):
    for j in range(m):
        if g[i][j] == "#": continue
        salas += 1
        g[i][j] = "#"
        q = deque([(i, j)])
        while q:
            x, y = q.popleft()
            for a, b in (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1):
                if 0 <= a < n and 0 <= b < m and g[a][b] == ".":
                    g[a][b] = "#"
                    q.append((a, b))
print(salas)
''', '        if g[i][j] == "#": continue\n', '',
     ['5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n', '1 3\n.#.\n', '2 2\n##\n##\n', '3 3\n...\n.#.\n...\n', '4 4\n.#.#\n#.#.\n.#.#\n#.#.\n'], "if g[i][j] == '#': continue"),
]
