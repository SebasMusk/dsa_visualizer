/* ---
titulo: Los vuelos que faltan para poder ir a cualquier sitio
problema: https://cses.fi/problemset/task/1685
original: New Flight Routes
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sig: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  bajo: lista  # 1d list
  grupo: lista  # 1d list raiz_negativa
  pila: pila  # 1d crece list mengua solo_el_final
  alguna: lista  # 1d crece list
  visto: lista  # 1d list no_enteros
  llega: lista  # 1d list no_enteros
  usado: lista  # 1d list no_enteros
  origen: lista  # 1d crece list
  meta: lista  # 1d crece list
  sobran: lista  # 1d crece fija list mengua
  vuelos: aristas  # 2d aristas crece parejas tuple_list
entrada: |
  6 5
  1 2
  2 3
  3 2
  4 3
  4 5
salida: |
  3
  2 4
  5 6
  6 1
--- */
// Se juntan las ciudades que ya se alcanzan entre sí. En lo que queda, a los orígenes no llega nadie y de los finales no sale nadie: hacen falta tantos vuelos como el mayor de
// los dos números. Se empareja cada origen con un final al que llegue, se encadenan esas parejas en un círculo, y el resto se cuelga de él.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj, grupos;
vector<vector<int>> ady, sig;
vector<int> num, bajo, grupo, pila, alguna;     // alguna[g]: una ciudad del grupo g
vector<bool> visto;

void dfs(int u) {
    num[u] = bajo[u] = ++reloj;
    pila.push_back(u);
    for (int v : ady[u]) {
        if (!num[v]) dfs(v);
        if (grupo[v] < 0) bajo[u] = min(bajo[u], bajo[v]);
    }
    if (bajo[u] < num[u]) return;
    while (grupo[u] < 0) {
        grupo[pila.back()] = grupos;
        pila.pop_back();
    }
    alguna.push_back(u);
    grupos++;
}

int busca(int g) {                              // un final sin usar al que se llegue desde g
    visto[g] = true;
    if (sig[g].empty()) return g;
    for (int h : sig[g])
        if (!visto[h]) {
            int x = busca(h);
            if (x >= 0) return x;
        }
    return -1;
}

int main() {
    cin >> n >> m;
    ady.resize(n + 1);
    num.resize(n + 1);
    bajo.resize(n + 1);
    grupo.assign(n + 1, -1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
    }
    for (int u = 1; u <= n; u++) if (!num[u]) dfs(u);
    if (grupos == 1) {
        cout << 0 << "\n";
        return 0;
    }
    sig.resize(grupos);
    visto.resize(grupos);
    vector<bool> llega(grupos), usado(grupos);
    for (int u = 1; u <= n; u++)
        for (int v : ady[u])
            if (grupo[u] != grupo[v]) {
                sig[grupo[u]].push_back(grupo[v]);
                llega[grupo[v]] = true;
            }
    vector<int> origen, meta, sobran;         // origen[i] llega a meta[i]
    for (int g = 0; g < grupos; g++) {
        if (llega[g]) continue;
        int x = busca(g);
        if (x < 0) sobran.push_back(g);
        else {
            origen.push_back(g);
            meta.push_back(x);
            usado[x] = true;
        }
    }
    vector<pair<int, int>> vuelos;
    int k = origen.size();
    for (int i = 0; i < k; i++) vuelos.push_back({meta[i], origen[(i + 1) % k]});
    for (int g = 0; g < grupos; g++) {          // los finales sin pareja: con un origen sin pareja o, si no quedan, al círculo
        if (!sig[g].empty() || usado[g]) continue;
        int a = origen[0];
        if (!sobran.empty()) a = sobran.back(), sobran.pop_back();
        vuelos.push_back({g, a});
    }
    for (int g : sobran) vuelos.push_back({meta[0], g});
    cout << vuelos.size() << "\n";
    for (auto [g, h] : vuelos) cout << alguna[g] << " " << alguna[h] << "\n";
}
