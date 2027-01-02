/* ---
titulo: Sueldos en un rango: comprimir coordenadas
problema: https://cses.fi/problemset/task/1144
original: Salary Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  sueldo: lista  # 1d list
  valores: lista  # 1d crece list ordena
  ordenes: lista  # 2d tuple_list
  gente.s: fenwick  # clase:Fenwick 1d cuenta list lowbit1
entrada: |
  5 4
  30 70 20 20 50
  ? 20 30
  ! 3 90
  ? 20 30
  ? 50 90
salida: |
  3
  2
  3
--- */
// Los sueldos llegan a mil millones, pero solo importan los que salen: se ordenan, y cada uno pasa a ser su puesto.
// Con números tan pequeños, un Fenwick cuenta cuánta gente hay hasta cada puesto.
#include <bits/stdc++.h>
using namespace std;

struct Fenwick {
    vector<int> s;
    Fenwick(int n) : s(n + 1) {}
    void suma(int i, int x) {
        for (; i < (int)s.size(); i += i & -i) s[i] += x;
    }
    int hasta(int i) {
        int total = 0;
        for (; i > 0; i -= i & -i) total += s[i];
        return total;
    }
};

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> sueldo(n + 1), valores;
    for (int i = 1; i <= n; i++) {
        cin >> sueldo[i];
        valores.push_back(sueldo[i]);
    }
    vector<tuple<char, int, int>> ordenes(q);
    for (auto& [que, a, b] : ordenes) {
        cin >> que >> a >> b;
        if (que == '!') valores.push_back(b);
    }
    sort(valores.begin(), valores.end());
    valores.erase(unique(valores.begin(), valores.end()), valores.end());
    auto puesto = [&](int x) {                 // cuántos valores hay que no pasen de x
        return int(upper_bound(valores.begin(), valores.end(), x) - valores.begin());
    };
    Fenwick gente(valores.size());
    for (int i = 1; i <= n; i++) gente.suma(puesto(sueldo[i]), 1);
    for (auto [que, a, b] : ordenes) {
        if (que == '!') {
            gente.suma(puesto(sueldo[a]), -1);
            sueldo[a] = b;
            gente.suma(puesto(b), 1);
        } else {
            cout << gente.hasta(puesto(b)) - gente.hasta(puesto(a - 1)) << "\n";
        }
    }
}
