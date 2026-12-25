/* ---
titulo: Máquinas de una fábrica: buscar la respuesta
problema: https://cses.fi/problemset/task/1620
original: Factory Machines
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  k: lista  # 1d list
entrada: |
  3 7
  3 2 5
salida: |
  8
--- */
// Cuanto más tiempo, más productos: si con x llega, con más también. Entonces la respuesta se busca por mitades, como en una lista ordenada, y solo hay que saber contar
// cuántos se hacen en un tiempo dado.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int n;
ll t;
vector<ll> k;

bool llega(ll x) {
    ll hechas = 0;
    for (int i = 0; i < n; i++) {
        hechas += x / k[i];
        if (hechas >= t) return true;
    }
    return false;
}

int main() {
    cin >> n >> t;
    k.resize(n);
    for (ll& x : k) cin >> x;
    ll lo = 0, hi = t * *min_element(k.begin(), k.end()), ans = -1;      // como mucho, lo que tarda la más rápida ella sola
    while (lo <= hi) {
        ll mid = (lo + hi) / 2;
        if (llega(mid)) {
            ans = mid;
            hi = mid - 1;
        } else lo = mid + 1;
    }
    cout << ans << "\n";
}
