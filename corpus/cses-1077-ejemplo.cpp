/* ---
titulo: Ventana que se desliza: igualarlos con el menor coste
problema: https://cses.fi/problemset/task/1077
original: Sliding Window Cost
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  bajos: lista  # 1d crece set
  altos: lista  # 1d crece set
  v: lista  # 1d list
entrada: |
  6 3
  4 1 7 3 3 9
salida: |
  6 6 4 6
--- */
// Lo mejor es llevarlos todos a la mediana. Se guardan en dos mitades: la de los pequeños, que tiene la mediana al final, y la de los grandes. Con lo
// que suma cada mitad, el coste es una cuenta.
#include <bits/stdc++.h>
using namespace std;

multiset<int> bajos, altos;
long long sumaB, sumaA;

void iguala() {                                 // los bajos son los mismos que los altos, o uno más
    while (bajos.size() > altos.size() + 1) {
        int x = *bajos.rbegin();
        bajos.erase(prev(bajos.end()));
        altos.insert(x);
        sumaB -= x;
        sumaA += x;
    }
    while (bajos.size() < altos.size()) {
        int x = *altos.begin();
        altos.erase(altos.begin());
        bajos.insert(x);
        sumaA -= x;
        sumaB += x;
    }
}

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    for (int i = 0; i < n; i++) {
        if (bajos.empty() || v[i] <= *bajos.rbegin()) bajos.insert(v[i]), sumaB += v[i];
        else altos.insert(v[i]), sumaA += v[i];
        iguala();
        if (i >= k) {
            int x = v[i - k];
            auto it = bajos.find(x);
            if (it != bajos.end()) bajos.erase(it), sumaB -= x;
            else altos.erase(altos.find(x)), sumaA -= x;
            iguala();
        }
        if (i >= k - 1) {
            long long mediana = *bajos.rbegin();
            cout << mediana * (long long)bajos.size() - sumaB + sumaA - mediana * (long long)altos.size() << " ";
        }
    }
    cout << "\n";
}
