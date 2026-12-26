/* ---
titulo: Unir archivos: Huffman
problema: https://cses.fi/problemset/task/1161
original: Stick Divisions
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  pq: prioridad  # 1d heap mengua
entrada: |
  5
  4 3 7 1 5
salida: |
  44
--- */
// Lo que se une pronto se paga muchas veces, así que primero se unen siempre los dos más pequeños. Un
// montículo los da enseguida, y lo que sale vuelve a entrar en él.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    priority_queue<long long, vector<long long>, greater<long long>> pq;
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        pq.push(x);
    }
    long long coste = 0;
    while (pq.size() > 1) {
        long long a = pq.top();
        pq.pop();
        long long b = pq.top();
        pq.pop();
        coste += a + b;
        pq.push(a + b);
    }
    cout << coste << "\n";
}
