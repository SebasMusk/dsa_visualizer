/* ---
titulo: Un vector por dentro: crecer al doble
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  v.datos: lista  # clase:Vector 1d cola_a_mano list
  nuevo: lista  # 1d list
entrada: |
  6
  4 8 1 9 3 7
salida: |
  6 8 7
--- */
// Un array no puede crecer: cuando se llena, se pide otro del doble y se copia todo. Parece caro, pero cada copia grande
// se reparte entre todos los push que la han hecho falta: al final sale a dos o tres copias por elemento.
#include <bits/stdc++.h>
using namespace std;

struct Vector {
    int* datos = new int[1];
    int hay = 0, caben = 1, copias = 0;

    void push(int x) {
        if (hay == caben) {
            int* nuevo = new int[2 * caben];
            for (int i = 0; i < hay; i++) nuevo[i] = datos[i];
            copias += hay;
            delete[] datos;
            datos = nuevo;
            caben *= 2;
        }
        datos[hay++] = x;
    }
};

int main() {
    int n;
    cin >> n;
    Vector v;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        v.push(x);
    }
    cout << v.hay << " " << v.caben << " " << v.copias << "\n";
}
