/* ---
titulo: Un camino que pasa por toda la rejilla, de un sitio a otro
problema: https://cses.fi/problemset/task/2418
original: Grid Path Construction
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: lista  # 2d crece mengua parejas seguidos tuple_list
  visto: rejilla  # 2d dos_indices list
entrada: |
  2
  4 4 1 1 3 4
  2 3 1 2 2 2
salida: |
  YES
  RRRDLLLDDRURDRU
  NO
--- */
// Si abajo hay dos filas sin ninguno de los dos extremos, se resuelve sin ellas y luego se añaden: donde el camino va pegado a ese borde, se desvía y les da la vuelta. Si no, se
// corta la rejilla en dos, con un extremo en cada parte. Lo mismo vale girándola. Lo muy pequeño, probando.
#include <bits/stdc++.h>
using namespace std;

using Casilla = pair<int, int>;
using Camino = vector<Casilla>;

bool posible(int n, int m, Casilla a, Casilla b) {
    if (n > m) return posible(m, n, {a.second, a.first}, {b.second, b.first});         // de lado
    auto [y1, x1] = a;
    auto [y2, x2] = b;
    if (a == b) return n * m == 1;
    int ca = (y1 + x1) % 2, cb = (y2 + x2) % 2;                 // colores, como en un tablero: el camino los va alternando
    if (n * m % 2 ? ca || cb : ca == cb) return false;
    if (n == 1) return min(x1, x2) == 0 && max(x1, x2) == m - 1;
    if (n == 2 && x1 == x2 && x1 > 0 && x1 < m - 1) return false;
    if (n == 3 && m % 2 == 0) {
        if (!ca) swap(y1, y2), swap(x1, x2);
        if (y1 == 1 ? x1 < x2 : x1 < x2 - 1) return false;      // el de color distinto a las esquinas de su lado queda encerrado
    }
    return true;
}

bool prueba(int n, int m, Casilla b, Camino& c, vector<vector<bool>>& visto) {
    if (c.back() == b) return (int)c.size() == n * m;
    auto [y, x] = c.back();
    for (auto [p, q] : {pair{y + 1, x}, {y, x + 1}, {y - 1, x}, {y, x - 1}}) {
        if (p < 0 || q < 0 || p >= n || q >= m || visto[p][q]) continue;
        visto[p][q] = true;
        c.push_back({p, q});
        if (prueba(n, m, b, c, visto)) return true;
        c.pop_back();
        visto[p][q] = false;
    }
    return false;
}

Camino busca(int n, int m, Casilla a, Casilla b, int giros = 0) {
    if (n * m > 9 && giros < 4) {
        if (a.first < n - 2 && b.first < n - 2 && posible(n - 2, m, a, b)) {           // sin las dos de abajo
            Camino c = busca(n - 2, m, a, b);
            for (int i = 0; i + 1 < (int)c.size(); i++) {
                if (c[i].first != n - 3 || c[i + 1].first != n - 3) continue;
                int j = min(c[i].second, c[i + 1].second);
                Camino vuelta;
                for (int x = j; x >= 0; x--) vuelta.push_back({n - 2, x});
                for (int x = 0; x < m; x++) vuelta.push_back({n - 1, x});
                for (int x = m - 1; x > j; x--) vuelta.push_back({n - 2, x});
                if (c[i].second > j) reverse(vuelta.begin(), vuelta.end());
                c.insert(c.begin() + i + 1, vuelta.begin(), vuelta.end());
                return c;
            }
        }
        for (int f = a.first + 1; f <= b.first; f++)            // cortando por encima de la fila f, con a arriba y b abajo
            for (int x = 0; x < m; x++)
                if (posible(f, m, a, {f - 1, x}) && posible(n - f, m, {0, x}, {b.first - f, b.second})) {
                    Camino c = busca(f, m, a, {f - 1, x});
                    for (auto [y, q] : busca(n - f, m, {0, x}, {b.first - f, b.second})) c.push_back({y + f, q});
                    return c;
                }
        Camino c = busca(m, n, {a.second, n - 1 - a.first}, {b.second, n - 1 - b.first}, giros + 1);
        for (auto& [y, x] : c) tie(y, x) = pair(n - 1 - x, y);  // y se vuelve a girar
        return c;
    }
    Camino c = {a};
    vector<vector<bool>> visto(n, vector<bool>(m));
    visto[a.first][a.second] = true;
    prueba(n, m, b, c, visto);
    return c;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, m, y1, x1, y2, x2;
        cin >> n >> m >> y1 >> x1 >> y2 >> x2;
        Casilla a = {y1 - 1, x1 - 1}, b = {y2 - 1, x2 - 1};
        if (!posible(n, m, a, b)) {
            cout << "NO\n";
            continue;
        }
        Camino c = busca(n, m, a, b);
        string s;
        for (int i = 0; i + 1 < n * m; i++) {
            if (c[i].first == c[i + 1].first) s += c[i].second < c[i + 1].second ? 'R' : 'L';
            else s += c[i].first < c[i + 1].first ? 'D' : 'U';
        }
        cout << "YES\n" << s << "\n";
    }
}
