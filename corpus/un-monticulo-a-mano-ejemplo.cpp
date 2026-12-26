/* ---
titulo: Un montículo a mano
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  h: monticulo  # 1d crece entre_si hijos1 intercambia list mengua ordena_a_mano seguidos
entrada: |
  10
  mete 5
  mete 9
  mete 2
  mete 7
  mete 1
  saca
  mete 4
  mete 3
  saca
  saca
salida: |
  1
  2
  3
--- */
// Árbol guardado en una lista: los hijos de i están en 2i y 2i + 1, y ningún hijo es menor que su padre.
#include <bits/stdc++.h>
using namespace std;

vector<int> h = {0};                        // h[0] no se usa

void mete(int x) {
    h.push_back(x);
    int i = h.size() - 1;
    while (i > 1 && h[i] < h[i / 2]) {      // sube mientras sea menor que su padre
        swap(h[i], h[i / 2]);
        i /= 2;
    }
}

int saca() {
    int menor = h[1];
    h[1] = h.back();
    h.pop_back();
    int n = h.size() - 1, i = 1;
    while (2 * i <= n) {                    // baja cambiándose por su hijo menor
        int hijo = 2 * i;
        if (hijo < n && h[hijo + 1] < h[hijo]) hijo++;
        if (h[i] <= h[hijo]) break;
        swap(h[i], h[hijo]);
        i = hijo;
    }
    return menor;
}

int main() {
    int q;
    cin >> q;
    while (q--) {
        string orden;
        cin >> orden;
        if (orden == "mete") {
            int x;
            cin >> x;
            mete(x);
        } else if (h.size() == 1) cout << "vacío\n";
        else cout << saca() << "\n";
    }
}
