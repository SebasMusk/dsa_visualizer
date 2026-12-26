/* ---
titulo: ¿Pueden estar todas estas aristas a la vez?
problema: https://cses.fi/problemset/task/3408
original: MST Edge Set Check
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  hechos: pila  # 2d crece mengua parejas solo_el_final tuple_list
  porPeso: cubetas  # fila_crece grupos map mapa_listas
  aristas: rejilla  # 2d list
  bien: lista  # 1d list no_enteros
  lista: aristas  # 2d aristas list ordena
entrada: |
  4 5 2
  1 2 1
  2 3 2
  1 3 2
  3 4 3
  1 4 3
  2
  2 3
  2
  1 4
salida: |
  NO
  YES
--- */
// Las de cada peso se miran por separado: con las más baratas ya puestas, las del conjunto no pueden cerrar un ciclo entre ellas. Se prueban uniendo, y se deshace
// para el conjunto siguiente.
#include <bits/stdc++.h>
using namespace std;

int n, m, q;
vector<int> padre, tam;
vector<pair<int, int>> hechos;                  // (el colgado, su nuevo padre), para poder deshacer

int raiz(int u) {
    while (padre[u] != u) u = padre[u];
    return u;
}

bool une(int a, int b) {
    a = raiz(a);
    b = raiz(b);
    if (a == b) return false;
    if (tam[a] > tam[b]) swap(a, b);
    padre[a] = b;
    tam[b] += tam[a];
    hechos.push_back({a, b});
    return true;
}

int main() {
    cin >> n >> m >> q;
    padre.resize(n + 1);
    iota(padre.begin(), padre.end(), 0);
    tam.assign(n + 1, 1);
    map<int, vector<array<int, 3>>> porPeso;    // peso → (conjunto, a, b); el conjunto q son todas
    vector<array<int, 3>> aristas(m);
    for (auto& [a, b, w] : aristas) {
        cin >> a >> b >> w;
        porPeso[w].push_back({q, a, b});
    }
    for (int s = 0; s < q; s++) {
        int k;
        cin >> k;
        while (k--) {
            int i;
            cin >> i;
            auto [a, b, w] = aristas[i - 1];
            porPeso[w].push_back({s, a, b});
        }
    }
    vector<bool> bien(q, true);
    for (auto& [w, lista] : porPeso) {
        sort(lista.begin(), lista.end());
        int antes = -1;
        for (auto [s, a, b] : lista) {
            if (s != antes)
                while (!hechos.empty()) {       // empieza otro conjunto
                    auto [u, p] = hechos.back();
                    hechos.pop_back();
                    padre[u] = u;
                    tam[p] -= tam[u];
                }
            antes = s;
            if (!une(a, b) && s < q) bien[s] = false;
        }
        hechos.clear();                         // las del último, que son todas, se quedan
    }
    for (bool x : bien) cout << (x ? "YES" : "NO") << "\n";
}
