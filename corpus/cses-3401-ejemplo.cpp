/* ---
titulo: Cortar palos para que queden casi iguales
problema: https://cses.fi/problemset/task/3401
original: Stick Difference
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  X: lista  # 1d list
  P: lista  # 1d list seguidos
  pq: prioridad  # 2d heap mengua
  trozos: prioridad  # 2d heap mengua
  ventana: cola  # 1d crece deque mengua
entrada: |
  3 4
  9 4 6
salida: |
  2 2 1 1
--- */
// Cortar siempre el más largo da el menor de los largos posibles, X; y a la vez se sabe cuánto mide como mucho el más corto, P. Con más cortes de los justos, el corto tampoco puede pasar de T:
// el número n + k de todos los trozos que se pueden sacar, de mayor a menor. Para cada k se busca entre los j primeros cortes el que deja menos diferencia, X - min(P, T).
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<long long> a(n);
    for (auto& v : a) cin >> v;
    vector<long long> X(m + 1), P(m + 1);       // cortando j veces el más largo: el más largo y el más corto
    priority_queue<tuple<long long, int, int>> pq;
    for (int i = 0; i < n; i++) pq.push({a[i], i, 1});
    long long corto = *min_element(a.begin(), a.end());
    for (int j = 0; j <= m; j++) {
        auto [largo, i, c] = pq.top();
        X[j] = largo;
        P[j] = corto;
        if (c == a[i]) c--;                     // ya son todos de 1: no se puede cortar más
        pq.pop();
        c++;
        pq.push({(a[i] + c - 1) / c, i, c});
        corto = min(corto, a[i] / c);
    }
    priority_queue<tuple<long long, int, int>> trozos;
    for (int i = 0; i < n; i++) trozos.push({a[i], i, 1});
    auto siguiente = [&]() {
        auto [t, i, c] = trozos.top();
        trozos.pop();
        trozos.push({a[i] / (c + 1), i, c + 1});
        return t;
    };
    for (int i = 0; i < n; i++) siguiente();
    deque<int> ventana;                         // los j en los que manda P, de menor a mayor X - P
    int libre = 0;                              // el último j en el que manda T
    for (int k = 1; k <= m; k++) {
        long long T = siguiente();
        while (!ventana.empty() && X[ventana.back()] - P[ventana.back()] >= X[k] - P[k]) ventana.pop_back();
        ventana.push_back(k);
        while (libre + 1 <= k && P[libre + 1] >= T) libre++;
        while (!ventana.empty() && ventana.front() <= libre) ventana.pop_front();
        long long mejor = X[libre] - min(P[libre], T);
        if (!ventana.empty()) mejor = min(mejor, X[ventana.front()] - P[ventana.front()]);
        cout << mejor << " ";
    }
    cout << "\n";
}
