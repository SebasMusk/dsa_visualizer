/* ---
titulo: Mínimo de cada ventana: cola monótona
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d list
  dq: cola  # 1d crece deque mengua
  mins: lista  # 1d crece list
entrada: |
  8 3
  2 4 3 5 8 1 2 1
salida: |
  2 3 3 1 1 1
--- */
// Si detrás de un número viene otro menor o igual, el primero ya no será nunca el mínimo: se quita. En la cola quedan de menor a mayor, y el mínimo de la ventana es siempre
// el de delante.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> x(n);
    for (int& v : x) cin >> v;
    deque<int> dq;
    vector<int> mins;
    for (int i = 0; i < n; i++) {
        while (!dq.empty() && x[dq.back()] >= x[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();
        if (i >= k - 1) mins.push_back(x[dq.front()]);
    }
    for (int v : mins) cout << v << " ";
    cout << "\n";
}
