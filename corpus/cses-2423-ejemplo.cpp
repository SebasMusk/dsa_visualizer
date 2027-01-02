/* ---
titulo: Llenar el tablero de piezas en L
problema: https://cses.fi/problemset/task/2423
original: Filling Trominos
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  casillas: lista  # 2d parejas tuple_list
entrada: |
  2
  4 3
  2 5
salida: |
  YES
  AAB
  ABB
  CCA
  CAA
  NO
--- */
// Dos piezas hacen un bloque de 2 × 3, y con esos se llena casi todo. Si los dos lados son impares hace falta además un trozo de 9 × 5, que se busca probando. No se puede si no es
// múltiplo de 3, si un lado mide 1, o en 3 × impar.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<string> g;

void pon(vector<pair<int, int>> casillas) {     // una pieza, con la primera letra que no tenga ninguna vecina
    for (char letra = 'A';; letra++) {
        bool libre = true;
        for (auto [f, c] : casillas)
            for (auto [a, b] : {pair{f + 1, c}, {f - 1, c}, {f, c + 1}, {f, c - 1}})
                if (a >= 0 && a < n && b >= 0 && b < m && g[a][b] == letra) libre = false;
        if (!libre) continue;
        for (auto [f, c] : casillas) g[f][c] = letra;
        return;
    }
}

void bloques(int f0, int c0, int alto, int ancho) {     // de 2 × 3 si el alto es par y el ancho múltiplo de 3; si no, de 3 × 2
    bool tumbado = alto % 2 == 0 && ancho % 3 == 0;
    for (int f = f0; f < f0 + alto; f += tumbado ? 2 : 3)
        for (int c = c0; c < c0 + ancho; c += tumbado ? 3 : 2) {
            pon({{f, c}, {f + 1, c}, {f, c + 1}});
            if (tumbado) pon({{f + 1, c + 1}, {f, c + 2}, {f + 1, c + 2}});
            else pon({{f + 1, c + 1}, {f + 2, c}, {f + 2, c + 1}});
        }
}

bool busca(vector<vector<int>>& hecho, int k) {         // el trozo de 9 × 5, casilla a casilla
    while (k < 45 && hecho[k / 5][k % 5]) k++;
    if (k == 45) return true;
    int f = k / 5, c = k % 5;
    for (auto [a, b, x, y] : vector<array<int, 4>>{{0, 1, 1, 0}, {0, 1, 1, 1}, {1, 0, 1, 1}, {1, 0, 1, -1}}) {
        vector<pair<int, int>> pieza = {{f, c}, {f + a, c + b}, {f + x, c + y}};
        bool cabe = true;
        for (auto [p, q] : pieza) if (p >= 9 || q < 0 || q >= 5 || hecho[p][q]) cabe = false;
        if (!cabe) continue;
        for (auto [p, q] : pieza) hecho[p][q] = 1;
        if (busca(hecho, k)) {
            pon(pieza);
            return true;
        }
        for (auto [p, q] : pieza) hecho[p][q] = 0;
    }
    return false;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        cin >> n >> m;
        bool gira = n % 3 != 0;                 // que el alto sea el múltiplo de 3
        if (gira) swap(n, m);
        if (n % 3 || m == 1 || (n == 3 && m % 2)) {
            cout << "NO\n";
            continue;
        }
        if (m == 3 && n % 2) swap(n, m), gira = !gira;          // 9 × 3 no, y 3 × 9 tampoco: ya no llega aquí si es impar
        if (n % 3 || (n == 3 && m % 2)) {
            cout << "NO\n";
            continue;
        }
        g.assign(n, string(m, '.'));
        int f0 = 0;
        if (n % 2 && m % 2) {
            vector<vector<int>> hecho(9, vector<int>(5));
            busca(hecho, 0);
            bloques(0, 5, 9, m - 5);
            f0 = 9;
        }
        if (m % 2) {
            bloques(f0, 0, n - f0, 3);
            bloques(f0, 3, n - f0, m - 3);
        } else bloques(0, 0, n, m);
        cout << "YES\n";
        for (int i = 0; i < (gira ? m : n); i++) {
            for (int j = 0; j < (gira ? n : m); j++) cout << (gira ? g[j][i] : g[i][j]);
            cout << "\n";
        }
    }
}
