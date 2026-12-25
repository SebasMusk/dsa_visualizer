/* ---
titulo: Torres de Hanoi
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  torre: cubetas  # 2d_desigual fila_crece fila_mengua list recorre_fila
entrada: |
  3
salida: |
  7
--- */
// Para mover n discos: se apartan n - 1, se mueve el grande y se ponen los n - 1 encima.
#include <bits/stdc++.h>
using namespace std;

vector<int> torre[3];
int movimientos = 0;

void mueve(int n, int de, int a, int aparte) {
    if (n == 0) return;
    mueve(n - 1, de, aparte, a);
    int disco = torre[de].back();
    torre[de].pop_back();
    torre[a].push_back(disco);
    movimientos++;
    mueve(n - 1, aparte, a, de);
}

int main() {
    int n;
    cin >> n;
    for (int disco = n; disco >= 1; disco--) torre[0].push_back(disco);
    mueve(n, 0, 2, 1);
    cout << movimientos << "\n";
}
