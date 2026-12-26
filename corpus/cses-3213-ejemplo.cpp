/* ---
titulo: Dos jarras y justo x litros
problema: https://cses.fi/problemset/task/3213
original: Water Containers Moves
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  dist: mapa  # map mapa
  previo: mapa  # grupos map mapa_listas
  pq: prioridad  # 2d heap mengua
  pasos: tabla  # structs
  hechos: lista  # crece list revuelve textos
entrada: |
  3 5 1
salida: |
  4 11
  FILL A
  MOVE A B
  FILL A
  MOVE A B
--- */
// Un estado son los litros que hay en cada jarra, y pasar de uno a otro cuesta el agua que se mueve:
// Dijkstra. Se apunta de dónde viene cada estado para poder contar los pasos.
#include <bits/stdc++.h>
using namespace std;

struct Paso {
    string que;
    int agua, p, q;                         // lo que se mueve, y lo que queda en cada jarra
};

int main() {
    int a, b, x;
    cin >> a >> b >> x;
    map<pair<int, int>, int> dist;
    map<pair<int, int>, pair<pair<int, int>, string>> previo;      // de dónde viene cada estado, y con qué paso
    priority_queue<tuple<int, int, int>, vector<tuple<int, int, int>>, greater<>> pq;
    dist[{0, 0}] = 0;
    pq.push({0, 0, 0});
    pair<int, int> meta = {-1, -1};
    while (!pq.empty()) {
        auto [d, p, q] = pq.top();
        pq.pop();
        if (d > dist[{p, q}]) continue;
        if (p == x) {
            meta = {p, q};
            break;
        }
        int ida = min(p, b - q), vuelta = min(q, a - p);        // lo que se puede pasar de una a otra
        vector<Paso> pasos = {{"FILL A", a - p, a, q}, {"FILL B", b - q, p, b}, {"EMPTY A", p, 0, q}, {"EMPTY B", q, p, 0},
                              {"MOVE A B", ida, p - ida, q + ida}, {"MOVE B A", vuelta, p + vuelta, q - vuelta}};
        for (auto& [que, agua, np, nq] : pasos) {
            pair<int, int> v = {np, nq};
            if (agua == 0 || (dist.count(v) && dist[v] <= d + agua)) continue;
            dist[v] = d + agua;
            previo[v] = {{p, q}, que};
            pq.push({d + agua, np, nq});
        }
    }
    if (meta.first < 0) {
        cout << -1 << "\n";
        return 0;
    }
    vector<string> hechos;
    for (pair<int, int> u = meta; u != pair{0, 0}; u = previo[u].first) hechos.push_back(previo[u].second);
    reverse(hechos.begin(), hechos.end());
    cout << hechos.size() << " " << dist[meta] << "\n";
    for (string& que : hechos) cout << que << "\n";
}
