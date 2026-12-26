/* ---
titulo: Ordenar con dos pilas
problema: https://cses.fi/problemset/task/2402
original: Two Stacks Sorting
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list
  debajo: lista  # 1d fija list
  distinto: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  bloques: tabla  # crece mengua solo_el_final structs
  nuevo.arriba: lista  # clase:Bloque 1d entre_si intercambia list
  nuevo.abajo: lista  # clase:Bloque 1d entre_si intercambia list
  juntos: tabla  # 1d structs
  b.arriba: lista  # clase:Bloque 1d entre_si intercambia list
  b.abajo: lista  # clase:Bloque 1d entre_si intercambia list
entrada: |
  6
  3 4 1 6 2 5
salida: |
  IMPOSSIBLE
--- */
// Dos números no pueden ir en la misma pila si el pequeño entra antes y sigue dentro cuando llega el grande. Los que están relacionados forman bloques: dos pilas que se pueden cambiar de lado.
// El nuevo junta todos los bloques en los que hay alguno menor que él; los menores tienen que quedar en el mismo lado, y él en el otro.
#include <bits/stdc++.h>
using namespace std;

struct Bloque {
    int arriba[2] = {0, 0}, abajo[2] = {0, 0};  // lo de encima y lo del fondo de cada pila; 0 si está vacía
};

int main() {
    int n;
    cin >> n;
    vector<int> x(n), debajo(n + 1);
    vector<vector<int>> distinto(n + 1);        // los que no pueden estar en la misma pila
    vector<Bloque> bloques;
    int sale = 1;                               // el siguiente que tiene que salir
    for (int& v : x) {
        cin >> v;
        Bloque nuevo;                           // en la pila 0, los menores que v
        vector<Bloque> juntos;
        while (!bloques.empty()) {
            Bloque b = bloques.back();
            bool en0 = b.arriba[0] && b.arriba[0] < v, en1 = b.arriba[1] && b.arriba[1] < v;
            if (!en0 && !en1) break;
            if (en0 && en1) {
                cout << "IMPOSSIBLE\n";
                return 0;
            }
            if (en1) {
                swap(b.arriba[0], b.arriba[1]);
                swap(b.abajo[0], b.abajo[1]);
            }
            distinto[v].push_back(b.arriba[0]);
            distinto[b.arriba[0]].push_back(v);
            bloques.pop_back();
            for (int k : {0, 1}) {              // el de encima, sobre este
                if (!b.arriba[k]) continue;
                if (nuevo.arriba[k]) debajo[nuevo.abajo[k]] = b.arriba[k];
                else nuevo.arriba[k] = b.arriba[k];
                nuevo.abajo[k] = b.abajo[k];
            }
        }
        debajo[v] = nuevo.arriba[1];
        if (!nuevo.arriba[1]) nuevo.abajo[1] = v;
        nuevo.arriba[1] = v;
        bloques.push_back(nuevo);
        while (!bloques.empty()) {              // salen los que se pueda
            Bloque& b = bloques.back();
            int k = b.arriba[0] == sale ? 0 : 1;
            if (b.arriba[k] != sale) break;
            b.arriba[k] = debajo[sale];
            sale++;
            if (!b.arriba[0] && !b.arriba[1]) bloques.pop_back();
        }
    }
    vector<int> pila(n + 1);
    for (int i = 1; i <= n; i++) {
        if (pila[i]) continue;
        pila[i] = 1;
        queue<int> q;
        q.push(i);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int v : distinto[u])
                if (!pila[v]) {
                    pila[v] = 3 - pila[u];
                    q.push(v);
                }
        }
    }
    for (int v : x) cout << pila[v] << " ";
    cout << "\n";
}
