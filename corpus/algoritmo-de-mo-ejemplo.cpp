/* ---
titulo: Algoritmo de Mo
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  consultas: rejilla  # 2d dos_indices list ordena
  veces: mapa  # cuenta map mapa
  respuesta: lista  # 1d list
entrada: |
  8 4
  3 2 3 1 2 5 3 1
  1 3
  5 8
  2 6
  4 7
salida: |
  2
  4
  4
  4
--- */
// Las consultas se ordenan para que los dos punteros se muevan poco: por bloques de l y, dentro, por r.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int B = max(1, (int)sqrt(n));
    vector<array<int, 3>> consultas(q);
    for (int i = 0; i < q; i++) {
        cin >> consultas[i][0] >> consultas[i][1];
        consultas[i][0]--;                  // [l, r)
        consultas[i][2] = i;
    }
    sort(consultas.begin(), consultas.end(), [&](auto& x, auto& y) {
        return pair(x[0] / B, x[1]) < pair(y[0] / B, y[1]);
    });
    map<int, int> veces;
    vector<int> respuesta(q);
    int l = 0, r = 0;
    for (auto [ql, qr, i] : consultas) {
        while (r < qr) veces[a[r++]]++;
        while (l > ql) veces[a[--l]]++;
        while (r > qr) if (--veces[a[--r]] == 0) veces.erase(a[r]);
        while (l < ql) if (--veces[a[l]] == 0) veces.erase(a[l++]); else l++;
        respuesta[i] = veces.size();
    }
    for (int x : respuesta) cout << x << "\n";
}
