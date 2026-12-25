/* ---
titulo: La mediana de cada ventana
problema: https://cses.fi/problemset/task/1076
original: Sliding Window Median
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  menores: lista  # 1d crece set
  mayores: lista  # 1d crece set
entrada: |
  8 3
  2 4 3 5 8 1 2 1
salida: |
  3 4 5 5 2 1
--- */
// Dos multisets: los k/2 menores y los mayores. La mediana es siempre el mayor de los menores.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    multiset<int> menores, mayores;
    for (int i = 0; i < n; i++) {
        if (menores.empty() || a[i] <= *menores.rbegin()) menores.insert(a[i]);
        else mayores.insert(a[i]);
        if (i >= k) {                       // el que sale de la ventana
            auto it = menores.find(a[i - k]);
            if (it != menores.end()) menores.erase(it);
            else mayores.erase(mayores.find(a[i - k]));
        }
        while (menores.size() > mayores.size() + 1) {
            mayores.insert(*menores.rbegin());
            menores.erase(prev(menores.end()));
        }
        while (menores.size() < mayores.size()) {
            menores.insert(*mayores.begin());
            mayores.erase(mayores.begin());
        }
        if (i >= k - 1) cout << *menores.rbegin() << " ";
    }
    cout << "\n";
}
