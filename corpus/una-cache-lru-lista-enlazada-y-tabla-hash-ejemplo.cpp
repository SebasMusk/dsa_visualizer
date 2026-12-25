/* ---
titulo: Una caché LRU: lista enlazada y tabla hash
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  usados: lista  # 2d crece mengua parejas tuple_list
  donde: mapa  # map mapa
entrada: |
  3 9
  mete 1 10
  mete 2 20
  mete 3 30
  usa 1
  mete 4 40
  usa 2
  usa 3
  mete 1 11
  usa 1
salida: |
  10
  -1
  30
  11
--- */
// La lista va de lo último que se ha usado a lo más antiguo, y la tabla dice en qué nodo está cada clave.
// Lo que se usa pasa delante; si no cabe algo nuevo, se tira lo del final. Todo sin recorrer nada.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int caben, q;
    cin >> caben >> q;
    list<pair<int, int>> usados;
    unordered_map<int, list<pair<int, int>>::iterator> donde;
    while (q--) {
        string que;
        int clave, valor;
        cin >> que >> clave;
        auto it = donde.find(clave);
        if (que == "usa") {
            if (it == donde.end()) {
                cout << -1 << "\n";
                continue;
            }
            usados.splice(usados.begin(), usados, it->second);
            cout << usados.front().second << "\n";
        } else {
            cin >> valor;
            if (it != donde.end()) {
                usados.erase(it->second);
            } else if ((int)usados.size() == caben) {
                donde.erase(usados.back().first);
                usados.pop_back();
            }
            usados.push_front({clave, valor});
            donde[clave] = usados.begin();
        }
    }
}
