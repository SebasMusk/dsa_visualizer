/* ---
titulo: Las k sumas más pequeñas de m números
problema: https://cses.fi/problemset/task/3109
original: K Subset Sums II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list ordena seguidos
  pq: prioridad  # heap mengua structs
entrada: |
  6 3 8
  4 1 7 2 9 3
salida: |
  6 7 8 9 10 11 12 12
--- */
// Con los números ordenados, la más pequeña es la de los m primeros. Las demás salen de mover: primero el último, luego el penúltimo sin pasarse de él… Así cada grupo sale de uno solo que
// suma menos, y un montículo los va dando en orden.
#include <bits/stdc++.h>
using namespace std;

struct Grupo {
    long long suma;
    int cual, donde, tope;                      // el que se mueve, dónde está y hasta dónde puede llegar
    bool operator>(const Grupo& otro) const { return suma > otro.suma; }
};

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<long long> x(n);
    for (auto& v : x) cin >> v;
    sort(x.begin(), x.end());
    priority_queue<Grupo, vector<Grupo>, greater<Grupo>> pq;
    pq.push({accumulate(x.begin(), x.begin() + m, 0LL), m - 1, m - 1, n - 1});
    while (k--) {
        auto [suma, cual, donde, tope] = pq.top();
        pq.pop();
        cout << suma << " ";
        if (donde < tope) pq.push({suma + x[donde + 1] - x[donde], cual, donde + 1, tope});
        if (cual > 0 && donde > cual) pq.push({suma + x[cual] - x[cual - 1], cual - 1, cual, donde - 1});     // ese se queda, y empieza el anterior
    }
    cout << "\n";
}
