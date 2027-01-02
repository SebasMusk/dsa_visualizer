/* ---
titulo: Llevar las letras de dos en dos hasta dejarlas ordenadas
problema: https://cses.fi/problemset/task/2427
original: Letter Pair Move Game
tema: completa
nivel: 3
autor: ejemplo
vistas:
  tablero: texto  # entre_si intercambia seguidos str texto
  pasos: lista  # crece list textos
  antes: mapa  # map mapa salta
  q: cola  # deque mengua textos
  u: texto  # seguidos str texto
  v: texto  # entre_si intercambia seguidos str texto
  camino: lista  # crece list revuelve textos
entrada: |
  3
  BA..AB
salida: |
  2
  ..BAAB
  AAB..B
--- */
// Con pocas casillas, un BFS por todos los tableros. Con muchas, se quitan de los lados: dos B seguidas se llevan al final, o dos A al principio, y queda uno más corto. Si no hay dos
// iguales seguidas, otro BFS, solo con las diez últimas casillas, las encuentra.
#include <bits/stdc++.h>
using namespace std;

string tablero;
vector<string> pasos;

void lleva(int de, int a) {                     // la pareja que empieza en `de`, a los huecos, que empiezan en `a`
    swap(tablero[de], tablero[a]);
    swap(tablero[de + 1], tablero[a + 1]);
    pasos.push_back(tablero);
}

bool ordenado(const string& s) {
    int a = s.rfind('A'), b = s.find('B');
    return a == -1 || b == -1 || a < b;
}

// Mueve solo las casillas de l a r - 1, hasta que estén como se pide. false si no hay manera.
bool busca(int l, int r, function<bool(const string&)> vale) {
    string s = tablero.substr(l, r - l), fin;
    map<string, string> antes;
    queue<string> q;
    antes[s] = "";
    q.push(s);
    while (!q.empty() && fin.empty()) {
        string u = q.front();
        q.pop();
        if (vale(u)) fin = u;
        int h = u.find('.');
        for (int i = 0; i + 1 < r - l; i++) {
            if (u[i] == '.' || u[i + 1] == '.') continue;
            string v = u;
            swap(v[i], v[h]);
            swap(v[i + 1], v[h + 1]);
            if (antes.count(v)) continue;
            antes[v] = u;
            q.push(v);
        }
    }
    if (fin.empty()) return false;
    vector<string> camino;
    for (; fin != s; fin = antes[fin]) camino.push_back(fin);
    reverse(camino.begin(), camino.end());
    for (string& v : camino) {
        tablero.replace(l, r - l, v);
        pasos.push_back(tablero);
    }
    return true;
}

int main() {
    int n;
    cin >> n >> tablero;
    int l = 0, r = 2 * n;                       // lo que queda por ordenar
    while (r - l > 10) {
        string s = tablero.substr(l, r - l);
        char c = count(s.begin(), s.end(), 'B') >= count(s.begin(), s.end(), 'A') ? 'B' : 'A';
        string dos(2, c);
        int meta = c == 'B' ? r - 2 : l, h = l + s.find('.');
        if (tablero.substr(meta, 2) != dos) {                                   // primero, los huecos a ese lado
            if (abs(h - meta) == 1) {                                           // pisan una de las dos: antes se apartan
                int lejos = c == 'B' ? l : r - 2;
                lleva(lejos, h);
                h = lejos;
            }
            if (h != meta) lleva(meta, h);
            size_t de = tablero.substr(l, r - l).find(dos);
            if (de != string::npos) lleva(l + de, meta);
            else if (c == 'B') busca(r - 10, r, [&](const string& u) { return u.substr(8) == dos; });      // van alternadas
            else busca(l, l + 10, [&](const string& u) { return u.substr(0, 2) == dos; });
        }
        if (c == 'B') r -= 2;
        else l += 2;
    }
    if (!busca(l, r, ordenado)) {
        cout << "-1\n";
        return 0;
    }
    cout << pasos.size() << "\n";
    for (string& s : pasos) cout << s << "\n";
}
