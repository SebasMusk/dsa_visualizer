/* ---
titulo: Semáforos en una calle
problema: https://cses.fi/problemset/task/1163
original: Traffic Lights
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  semaforos: lista  # 1d crece set
  tramos: lista  # 1d crece set
entrada: |
  12 4
  5 9 2 7
salida: |
  7 5 4 3
--- */
// Un set con los semáforos y un multiset con los tramos que dejan: cada semáforo nuevo parte un tramo en dos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int x, n;
    cin >> x >> n;
    set<int> semaforos = {0, x};
    multiset<int> tramos = {x};
    while (n--) {
        int p;
        cin >> p;
        auto der = semaforos.upper_bound(p), izq = prev(der);
        tramos.erase(tramos.find(*der - *izq));
        tramos.insert(p - *izq);
        tramos.insert(*der - p);
        semaforos.insert(p);
        cout << *tramos.rbegin() << " ";
    }
    cout << "\n";
}
