/* ---
titulo: Jefes y empleados: cuántos niveles hay
problema: https://codeforces.com/problemset/problem/115/A
original: Party
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  jefe: bosque  # 1d leida list padres salta
entrada: |
  6
  -1
  1
  1
  3
  4
  -1
salida: |
  4
--- */
// El nivel de cada uno se cuenta subiendo de jefe en jefe hasta quien no tiene. La respuesta es el más
// hondo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> jefe(n + 1);
    for (int i = 1; i <= n; i++) cin >> jefe[i];
    int hondo = 0;
    for (int i = 1; i <= n; i++) {
        int nivel = 0;
        for (int u = i; u != -1; u = jefe[u]) nivel++;
        hondo = max(hondo, nivel);
    }
    cout << hondo << "\n";
}
