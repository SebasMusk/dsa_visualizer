/* ---
titulo: Quiénes pueden ir al zoo: grupos y mochila
problema: https://cses.fi/problemset/task/1706
original: School Excursion
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  hay: lista  # 1d cuenta list
  puede: lista  # 1d list no_enteros
entrada: |
  7 4
  1 2
  2 3
  5 6
  1 3
salida: |
  1111111
--- */
// Los que tienen que ir juntos forman grupos: DSU. Después, qué cantidades salen sumando grupos: una mochila. Si hay muchos del mismo tamaño se juntan de dos en dos, y así quedan
// pocos.
#include <bits/stdc++.h>
using namespace std;

vector<int> padre;

int raiz(int u) {
    if (padre[u] != u) padre[u] = raiz(padre[u]);
    return padre[u];
}

int main() {
    int n, m;
    cin >> n >> m;
    padre.resize(n + 1);
    iota(padre.begin(), padre.end(), 0);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        padre[raiz(a)] = raiz(b);
    }
    vector<int> tam(n + 1), hay(n + 1);                 // hay[t]: cuántos grupos de t
    for (int u = 1; u <= n; u++) tam[raiz(u)]++;
    for (int u = 1; u <= n; u++) hay[tam[u]]++;
    vector<bool> puede(n + 1);
    puede[0] = true;
    for (int t = 1; t <= n; t++) {
        for (; hay[t] > 2; hay[t] -= 2) hay[2 * t]++;   // dos de t valen por uno de 2t
        for (; hay[t] > 0; hay[t]--)
            for (int s = n; s >= t; s--)
                if (puede[s - t]) puede[s] = true;
    }
    for (int i = 1; i <= n; i++) cout << puede[i];
    cout << "\n";
}
