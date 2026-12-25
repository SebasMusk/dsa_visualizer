/* ---
titulo: Rectas que van llegando, y cuál gana en x
problema: https://cses.fi/problemset/task/3429
original: Lines and Queries I
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # hijos1 intercambia rectas structs
entrada: |
  6
  1 1 0
  1 -1 9
  2 2
  1 0 6
  2 4
  2 10
salida: |
  7
  6
  10
--- */
// Árbol de Li Chao: cada tramo guarda la recta que gana en su punto medio. La que pierde solo puede ganar a un lado, y baja a esa mitad. Para
// preguntar por x basta mirar las rectas que hay de la raíz a su hoja.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long a = 0, b = -4e18;
    long long en(long long x) const { return a * x + b; }
};

const int MAX = 15;                             // en el juez, 10^5
vector<Recta> t(4 * (MAX + 1));

void pon(Recta r, int p, int izq, int der) {
    int medio = (izq + der) / 2;
    if (r.en(medio) > t[p].en(medio)) swap(r, t[p]);
    if (izq == der) return;
    if (r.en(izq) > t[p].en(izq)) pon(r, 2 * p, izq, medio);
    if (r.en(der) > t[p].en(der)) pon(r, 2 * p + 1, medio + 1, der);
}

long long mayor(int x, int p, int izq, int der) {
    if (izq == der) return t[p].en(x);
    int medio = (izq + der) / 2;
    long long abajo = x <= medio ? mayor(x, 2 * p, izq, medio) : mayor(x, 2 * p + 1, medio + 1, der);
    return max(t[p].en(x), abajo);
}

int main() {
    int n;
    cin >> n;
    while (n--) {
        int que;
        cin >> que;
        if (que == 1) {
            Recta r;
            cin >> r.a >> r.b;
            pon(r, 1, 0, MAX);
        } else {
            int x;
            cin >> x;
            cout << mayor(x, 1, 0, MAX) << "\n";
        }
    }
}
