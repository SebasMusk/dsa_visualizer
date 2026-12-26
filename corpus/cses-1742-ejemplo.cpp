/* ---
titulo: El robot que se para al pisar por donde ya pasó
problema: https://cses.fi/problemset/task/1742
original: Robot Path
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  t: tabla  # crece structs
  esquina: lista  # 2d crece parejas tuple_list
  andado: lista  # 1d crece list
  ev: intervalos  # 2d crece intervalos list ordena
  alturas: lista  # 1d crece set
entrada: |
  6
  U 3
  R 4
  D 2
  L 2
  U 4
  L 1
salida: |
  13
--- */
// Se busca en binario cuántas órdenes puede seguir sin pisar nada dos veces. Para comprobarlo, una línea vertical barre el plano: lleva las
// alturas de los tramos horizontales que corta, y en cada tramo vertical mira si alguna cae dentro.
#include <bits/stdc++.h>
using namespace std;

struct Tramo {
    int x1, y1, x2, y2;                         // sin el punto de salida, que es del tramo anterior
};

bool choca(const vector<Tramo>& t, int k) {     // ¿se pisan entre sí los k primeros?
    vector<array<int, 4>> ev;                   // x; 0 empieza, 1 vertical, 2 acaba; y de abajo, y de arriba
    for (int i = 0; i < k; i++) {
        auto [x1, y1, x2, y2] = t[i];
        if (y1 == y2) {
            ev.push_back({x1, 0, y1, y1});
            ev.push_back({x2, 2, y1, y1});
        } else ev.push_back({x1, 1, y1, y2});
    }
    sort(ev.begin(), ev.end());
    set<int> alturas;
    int columna = INT_MIN, tope = 0;            // la última vertical, y hasta dónde llegaba
    for (auto [x, que, a, b] : ev) {
        if (que == 0 && !alturas.insert(a).second) return true;
        if (que == 2) alturas.erase(a);
        if (que == 1) {
            auto it = alturas.lower_bound(a);
            if (it != alturas.end() && *it <= b) return true;
            if (x == columna && a <= tope) return true;
            columna = x;
            tope = b;
        }
    }
    return false;
}

int main() {
    int n;
    cin >> n;
    vector<Tramo> t = {{0, 0, 0, 0}};
    vector<pair<int, int>> esquina = {{0, 0}};  // dónde acaba cada tramo
    vector<long long> andado = {0};             // y cuánto lleva andado al acabarlo
    char antes = ' ';
    while (n--) {
        char d;
        int k;
        cin >> d >> k;
        if (antes + d == 'U' + 'D' || antes + d == 'L' + 'R') break;        // da media vuelta: ya está pisando lo suyo
        antes = d;
        auto [x, y] = esquina.back();
        int dx = (d == 'R') - (d == 'L'), dy = (d == 'U') - (d == 'D'), nx = x + k * dx, ny = y + k * dy;
        t.push_back({min(x + dx, nx), min(y + dy, ny), max(x + dx, nx), max(y + dy, ny)});
        esquina.push_back({nx, ny});
        andado.push_back(andado.back() + k);
    }
    int bien = 1, mal = t.size() + 1;
    while (mal - bien > 1) {
        int medio = (bien + mal) / 2;
        if (choca(t, medio)) mal = medio;
        else bien = medio;
    }
    if (bien == (int)t.size()) {
        cout << andado.back() << "\n";
        return 0;
    }
    auto [x1, y1, x2, y2] = t[bien];            // el primero que choca: ¿cuánto anda hasta el choque?
    auto [x, y] = esquina[bien - 1];
    int falta = INT_MAX;
    for (int i = 0; i < bien; i++) {
        auto [a1, b1, a2, b2] = t[i];
        if (a2 < x1 || x2 < a1 || b2 < y1 || y2 < b1) continue;
        falta = min(falta, max({a1 - x, x - a2, b1 - y, y - b2}));
    }
    cout << andado[bien - 1] + falta << "\n";
}
