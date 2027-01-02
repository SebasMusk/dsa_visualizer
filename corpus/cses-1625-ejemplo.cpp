/* ---
titulo: Caminos que pasan por todas las casillas
problema: https://cses.fi/problemset/task/1625
original: Grid Path Description
tema: completa
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  visto: rejilla  # 2d dos_indices list
entrada: |
  ?D????U??D?????
salida: |
  2
--- */
// Se prueban todos los caminos, pero se deja uno en cuanto no tiene arreglo: si se llega al final antes de tiempo, o si
// arriba y abajo está cerrado y a los dos lados abierto, porque una de las dos partes se queda sin visitar.
#include <bits/stdc++.h>
using namespace std;

string s;
int N, caminos;
bool visto[9][9];

bool libre(int f, int c) { return 0 <= f && f < N && 0 <= c && c < N && !visto[f][c]; }

void va(int f, int c, int k) {
    if (f == N - 1 && c == 0) {
        caminos += k == N * N - 1;
        return;
    }
    if (k == N * N - 1) return;
    bool arriba = libre(f - 1, c), abajo = libre(f + 1, c), izq = libre(f, c - 1), der = libre(f, c + 1);
    if (arriba && abajo && !izq && !der) return;
    if (izq && der && !arriba && !abajo) return;
    visto[f][c] = true;
    if (arriba && (s[k] == '?' || s[k] == 'U')) va(f - 1, c, k + 1);
    if (abajo && (s[k] == '?' || s[k] == 'D')) va(f + 1, c, k + 1);
    if (izq && (s[k] == '?' || s[k] == 'L')) va(f, c - 1, k + 1);
    if (der && (s[k] == '?' || s[k] == 'R')) va(f, c + 1, k + 1);
    visto[f][c] = false;
}

int main() {
    cin >> s;                                   // en el juez son 48 letras: un tablero de 7 × 7
    N = round(sqrt(s.size() + 1));
    va(0, 0, 0);
    cout << caminos << "\n";
}
