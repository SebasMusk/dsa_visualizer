/* ---
titulo: De un planeta a otro
problema: https://cses.fi/problemset/task/1160
original: Planets Queries II
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  salto: rejilla  # 2d dos_indices list
  hondo: lista  # 1d list
  puesto: lista  # 1d list
  largo: lista  # 1d list
  cuando: lista  # 1d list
  camino: lista  # 1d cola_a_mano crece list
entrada: |
  6 4
  2 3 4 2 1 3
  1 4
  5 3
  4 3
  3 1
salida: |
  3
  3
  2
  -1
--- */
// Siguiendo los teletransportes se acaba siempre en un ciclo. A cada planeta se le pone su distancia a la vuelta: si b está por delante de a en la misma cola, la resta de distancias dice
// cuántos saltos hay; y se comprueba. Si b está en el ciclo, al llegar aún hay que dar parte de la vuelta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    int LOG = __lg(n) + 1;
    vector<vector<int>> salto(LOG, vector<int>(n + 1));
    for (int u = 1; u <= n; u++) cin >> salto[0][u];
    for (int k = 1; k < LOG; k++)
        for (int u = 1; u <= n; u++) salto[k][u] = salto[k - 1][salto[k - 1][u]];
    vector<int> hondo(n + 1, -1), puesto(n + 1), largo(n + 1);      // cuántos planetas distintos se visitan saliendo de cada uno; y en los del ciclo, su sitio en él y lo que mide
    vector<int> cuando(n + 1);
    for (int s = 1; s <= n; s++) {
        vector<int> camino;
        int u = s;
        while (hondo[u] == -1 && cuando[u] != s) {
            cuando[u] = s;
            puesto[u] = camino.size();
            camino.push_back(u);
            u = salto[0][u];
        }
        int empieza = camino.size(), van = hondo[u];
        if (van == -1) {                        // ciclo nuevo: todos los suyos miden lo mismo
            empieza = puesto[u];
            van = camino.size() - empieza;
            for (int i = empieza; i < (int)camino.size(); i++) hondo[camino[i]] = largo[camino[i]] = van;
        }
        for (int i = empieza - 1; i >= 0; i--) hondo[camino[i]] = ++van;
    }
    auto lleva = [&](int u, int k) {
        for (int i = 0; i < LOG; i++) if (k >> i & 1) u = salto[i][u];
        return u;
    };
    while (q--) {
        int a, b;
        cin >> a >> b;
        int k = hondo[a] - hondo[b], res = -1;
        if (k >= 0) {
            int c = lleva(a, k);
            if (c == b) res = k;
            else if (largo[b] && largo[c]) {    // los dos, en un ciclo: ¿el mismo?
                int falta = (puesto[b] - puesto[c] + largo[b]) % largo[b];
                if (lleva(c, falta) == b) res = k + falta;
            }
        }
        cout << res << "\n";
    }
}
