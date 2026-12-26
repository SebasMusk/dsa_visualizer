/* ---
titulo: Huir de los monstruos: BFS con varias salidas
problema: https://cses.fi/problemset/task/1194
original: Monsters
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  mapa: rejilla  # dos_indices list textos
  LETRA: oculta  # desplaza fija str texto
  DF: oculta  # 1d desplaza fija list
  DC: oculta  # 1d desplaza fija list
  monstruo: rejilla  # 2d dos_indices list
  dist: rejilla  # 2d dos_indices list
  por: rejilla  # 2d dos_indices list
  q: cola  # 2d deque mengua parejas
  camino: texto  # revuelve str texto
entrada: |
  5 6
  ######
  #M..A#
  #.#..#
  #....#
  ###.##
salida: |
  YES
  4
  DDLD
--- */
// Primero, cuándo llega un monstruo a cada casilla: un BFS que empieza en todos a la vez.
// Luego, el nuestro: solo pisa casillas a las que llega antes que ellos.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<string> mapa;
const string LETRA = "UDLR";
const int DF[] = {-1, 1, 0, 0}, DC[] = {0, 0, -1, 1};

int main() {
    cin >> n >> m;
    mapa.resize(n);
    vector<vector<int>> monstruo(n, vector<int>(m, 99)), dist(n, vector<int>(m, -1));
    vector<vector<char>> por(n, vector<char>(m, ' '));
    queue<pair<int, int>> q;
    pair<int, int> yo;
    for (int i = 0; i < n; i++) {
        cin >> mapa[i];
        for (int j = 0; j < m; j++) {
            if (mapa[i][j] == 'M') monstruo[i][j] = 0, q.push({i, j});
            if (mapa[i][j] == 'A') yo = {i, j};
        }
    }
    while (!q.empty()) {
        auto [i, j] = q.front();
        q.pop();
        for (int d = 0; d < 4; d++) {
            int ni = i + DF[d], nj = j + DC[d];
            if (ni < 0 || nj < 0 || ni == n || nj == m || mapa[ni][nj] == '#' || monstruo[ni][nj] < 99) continue;
            monstruo[ni][nj] = monstruo[i][j] + 1;
            q.push({ni, nj});
        }
    }
    q.push(yo);
    dist[yo.first][yo.second] = 0;
    while (!q.empty()) {
        auto [i, j] = q.front();
        q.pop();
        if (i == 0 || j == 0 || i == n - 1 || j == m - 1) {
            string camino;
            for (int d; dist[i][j] > 0; i -= DF[d], j -= DC[d]) {
                d = LETRA.find(por[i][j]);
                camino += por[i][j];
            }
            reverse(camino.begin(), camino.end());
            cout << "YES\n" << camino.size() << "\n" << camino << "\n";
            return 0;
        }
        for (int d = 0; d < 4; d++) {
            int ni = i + DF[d], nj = j + DC[d];
            if (mapa[ni][nj] == '#' || dist[ni][nj] != -1 || dist[i][j] + 1 >= monstruo[ni][nj]) continue;
            dist[ni][nj] = dist[i][j] + 1;
            por[ni][nj] = LETRA[d];
            q.push({ni, nj});
        }
    }
    cout << "NO\n";
}
