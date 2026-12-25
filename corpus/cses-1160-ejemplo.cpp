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
  camino: lista  # 1d crece list
  puesto: mapa  # map mapa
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
// Siguiendo los teletransportes se acaba siempre en un ciclo. A cada planeta se le pone su distancia a la vuelta: si b está
// por delante de a en la misma cola o en el mismo ciclo, la resta de distancias dice cuántos saltos hay; y se comprueba.
#include <bits/stdc++.h>
using namespace std;

const int LOG = 5;                              // en el juez, 18
int main() {
    int n, q;
    cin >> n >> q;
    vector<vector<int>> salto(LOG, vector<int>(n + 1));
    for (int u = 1; u <= n; u++) cin >> salto[0][u];
    for (int k = 1; k < LOG; k++)
        for (int u = 1; u <= n; u++) salto[k][u] = salto[k - 1][salto[k - 1][u]];
    vector<int> hondo(n + 1, -1);                // cuántos planetas distintos se visitan saliendo de cada uno
    for (int s = 1; s <= n; s++) {
        vector<int> camino;
        map<int, int> puesto;
        int u = s;
        while (hondo[u] == -1 && !puesto.count(u)) {
            puesto[u] = camino.size();
            camino.push_back(u);
            u = salto[0][u];
        }
        int empieza = camino.size(), largo = hondo[u];
        if (largo == -1) {                      // ciclo nuevo: todos los suyos miden lo mismo
            empieza = puesto[u];
            largo = camino.size() - empieza;
            for (int i = empieza; i < (int)camino.size(); i++) hondo[camino[i]] = largo;
        }
        for (int i = empieza - 1; i >= 0; i--) hondo[camino[i]] = ++largo;
    }
    auto lleva = [&](int u, int k) {
        for (int i = 0; i < LOG; i++) if (k >> i & 1) u = salto[i][u];
        return u;
    };
    while (q--) {
        int a, b;
        cin >> a >> b;
        int k = hondo[a] - hondo[b];
        int res = -1;
        if (k >= 0 && lleva(a, k) == b) res = k;
        else if (k >= 0) {                      // quizá b está en el ciclo, y al llegar aún hay que dar parte de la vuelta
            int c = lleva(a, k), vuelta = hondo[b];
            for (int i = 0; i < vuelta && res == -1; i++) {
                if (c == b) res = k + i;
                c = salto[0][c];
            }
        }
        cout << res << "\n";
    }
}
