/* ---
titulo: Elegir programadores y artistas
problema: https://cses.fi/problemset/task/2426
original: Programmers and Artists
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  p: lista  # 2d ordena parejas tuple_list
  programan: lista  # 1d crece list
  pintan: lista  # 1d crece list
  res: lista  # 1d list
  pq: prioridad  # 1d heap mengua
  delante: lista  # 1d fija list raiz_negativa
  detras: lista  # 1d fija list
entrada: |
  2 1 5
  7 3
  4 8
  6 5
  9 9
  2 6
salida: |
  24
--- */
// Se ordenan por cuánto mejor programan que pintan. Entre los elegidos, los programadores van delante: si no, cambiando a dos de papel se gana. Se prueba cada corte, con los a mejores
// de delante y los b mejores de detrás, que se llevan con una cola de prioridad.
#include <bits/stdc++.h>
using namespace std;

vector<long long> mejores(const vector<long long>& v, int k) {     // res[i]: lo que suman los k mayores de los i primeros
    int n = v.size();
    vector<long long> res(n + 1, -1);                   // -1: no hay bastantes
    priority_queue<long long, vector<long long>, greater<long long>> pq;
    long long suma = 0;
    if (k == 0) res[0] = 0;
    for (int i = 0; i < n; i++) {
        pq.push(v[i]);
        suma += v[i];
        if ((int)pq.size() > k) {
            suma -= pq.top();                           // sobra el más pequeño
            pq.pop();
        }
        if ((int)pq.size() == k) res[i + 1] = suma;
    }
    return res;
}

int main() {
    int a, b, n;
    cin >> a >> b >> n;
    vector<pair<long long, long long>> p(n);
    for (auto& [x, y] : p) cin >> x >> y;
    sort(p.begin(), p.end(), [](auto& u, auto& v) { return u.first - u.second > v.first - v.second; });
    vector<long long> programan, pintan;
    for (auto [x, y] : p) programan.push_back(x);
    for (int i = n - 1; i >= 0; i--) pintan.push_back(p[i].second);
    vector<long long> delante = mejores(programan, a), detras = mejores(pintan, b);
    long long mejor = 0;
    for (int i = 0; i <= n; i++)
        if (delante[i] >= 0 && detras[n - i] >= 0) mejor = max(mejor, delante[i] + detras[n - i]);
    cout << mejor << "\n";
}
