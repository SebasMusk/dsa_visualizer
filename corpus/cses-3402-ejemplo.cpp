/* ---
titulo: Hacer k parejas que se parezcan lo más posible, para cada k
problema: https://cses.fi/problemset/task/3402
original: Minimum Cost Pairs
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list ordena
  d: lista  # 1d list no_enteros
  izq: lista  # 1d list
  der: lista  # 1d list
  quitada: lista  # 1d list no_enteros
  pq: prioridad  # 2d heap mengua
entrada: |
  8
  4 1 9 6 12 5 14 9
salida: |
  0 1 3 6
--- */
// Ordenados, cada pareja son dos vecinos: hay que elegir k distancias que no estén pegadas. Se coge siempre la menor; pero en su lugar se deja «las dos de al lado menos ella», que es lo que
// costaría arrepentirse. Un montículo da la menor, y una lista enlazada dice quién hay al lado.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> x(n);
    for (auto& v : x) cin >> v;
    sort(x.begin(), x.end());
    const long long NUNCA = 1e15;
    vector<long long> d(n + 1, NUNCA);          // d[i]: del i-ésimo al siguiente, contando desde 1
    vector<int> izq(n + 1), der(n + 1);
    vector<bool> quitada(n + 1);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    for (int i = 1; i < n; i++) {
        d[i] = x[i] - x[i - 1];
        izq[i] = i - 1, der[i] = i + 1;
        pq.push({d[i], i});
    }
    izq[n] = n - 1;
    der[0] = 1;
    long long total = 0;
    for (int k = 1; k <= n / 2; k++) {
        while (quitada[pq.top().second] || pq.top().first != d[pq.top().second]) pq.pop();
        int i = pq.top().second, a = izq[i], b = der[i];
        pq.pop();
        total += d[i];
        cout << total << " ";
        d[i] = min(NUNCA, d[a] + d[b] - d[i]);
        if (a > 0) {
            quitada[a] = true;
            izq[i] = izq[a];
            der[izq[a]] = i;
        }
        if (b < n) {
            quitada[b] = true;
            der[i] = der[b];
            izq[der[b]] = i;
        }
        pq.push({d[i], i});
    }
    cout << "\n";
}
