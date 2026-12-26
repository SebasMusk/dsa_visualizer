/* ---
titulo: La lista después de k pasadas de la burbuja
problema: https://cses.fi/problemset/task/3152
original: Bubble Sort Rounds II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  mano: prioridad  # 1d heap mengua
entrada: |
  7 2
  5 8 3 9 1 4 2
salida: |
  3 5 1 4 2 8 9
--- */
// En una pasada, la burbuja lleva un número en la mano: con cada uno que se encuentra, suelta el menor de
// los dos. Dar k pasadas es llevar k en la mano, y soltar siempre el menor.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    priority_queue<int, vector<int>, greater<int>> mano;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        mano.push(x);
        if ((int)mano.size() > k) {
            cout << mano.top() << " ";
            mano.pop();
        }
    }
    while (!mano.empty()) {
        cout << mano.top() << " ";
        mano.pop();
    }
    cout << "\n";
}
