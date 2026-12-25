"""Una clase Solution sin main, como se entrega en LeetCode: se la llama con la entrada del enunciado."""
import unittest

from cpp import falta
from leetcode import FaltaEntrada, elige, escribe, lee, limpia
from traza import prueba, trazar

SUMA_PY = """
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        visto = {}
        for i, x in enumerate(nums):
            if target - x in visto:
                return [visto[target - x], i]
            visto[x] = i
"""
SUMA_CPP = """
class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        unordered_map<int, int> visto;
        for (int i = 0; i < nums.size(); i++) {
            if (visto.count(target - nums[i])) return {visto[target - nums[i]], i};
            visto[nums[i]] = i;
        }
        return {};
    }
};
"""
PYTHON = [
    ("dos parámetros con nombre", SUMA_PY, "nums = [2,7,11,15], target = 9", "[0,1]"),
    ("uno por línea, sin nombres", SUMA_PY, "[3,2,4]\n6", "[1,2]"),
    ("el ejemplo entero", SUMA_PY, "Input: nums = [3,3], target = 6\nOutput: [0,1]\nExplanation: 3 + 3 = 6", "[0,1]"),
    ("un árbol que entra", "class Solution:\n    def hondo(self, root: Optional[TreeNode]) -> int:\n        return 1 + max(self.hondo(root.left), self.hondo(root.right)) if root else 0\n",
     "root = [3,9,20,null,null,15,7]", "3"),
    ("un árbol que sale", "class Solution:\n    def gira(self, root):\n        if root:\n            root.left, root.right = self.gira(root.right), self.gira(root.left)\n        return root\n"
     .replace("root):", "root: Optional[TreeNode]) -> Optional[TreeNode]:"), "[4,2,7,1,null,6]", "[4,7,2,null,6,null,1]"),
    ("un árbol vacío", "class Solution:\n    def gira(self, root: Optional[TreeNode]) -> Optional[TreeNode]:\n        return root\n", "root = []", "[]"),
    ("una lista enlazada", "class Solution:\n    def gira(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        antes = None\n        while head:\n"
     "            head.next, antes, head = antes, head, head.next\n        return antes\n", "head = [1,2,3]", "[3,2,1]"),
    ("cambia lo que recibe", "class Solution:\n    def ceros(self, nums: List[int]) -> None:\n        k = 0\n        for i in range(len(nums)):\n            if nums[i]:\n"
     "                nums[k], nums[i] = nums[i], nums[k]\n                k += 1\n", "nums = [0,1,0,3,12]", "[1,3,12,0,0]"),
    ("lo que allí se da por importado", "class Solution:\n    def f(self, n: int) -> float:\n        @cache\n        def g(i):\n            return 1 if i < 2 else g(i - 1) + g(i - 2)\n"
     "        q = deque([g(n)])\n        c = Counter('aab')\n        return min(inf, sqrt(q[0] * 8)) + c['a'] + bisect_left([1, 3], 2)\n", "n = 5", "11.00000"),
    ("texto, booleano y clase a la antigua", "class Solution(object):\n    def pal(self, s):\n        i, j = 0, len(s) - 1\n        while i < j:\n            if s[i] != s[j]:\n"
     "                return False\n            i += 1\n            j -= 1\n        return True\n", 's = "level"', "true"),
    ("diseñar una clase", "class Pila:\n    def __init__(self):\n        self.v = []\n    def push(self, x: int) -> None:\n        self.v.append((x, min(x, self.v[-1][1]) if self.v else x))\n"
     "    def pop(self) -> None:\n        self.v.pop()\n    def menor(self) -> int:\n        return self.v[-1][1]\n",
     '["Pila","push","push","menor","pop","menor"]\n[[],[2],[1],[],[],[]]', "[null,null,null,1,null,2]"),
]
CPP = [
    ("dos parámetros con nombre", SUMA_CPP, "nums = [2,7,11,15], target = 9", "[0,1]"),
    ("en otro orden", SUMA_CPP, "target = 6, nums = [3,2,4]", "[1,2]"),
    ("con sus include", "#include <bits/stdc++.h>\nusing namespace std;\n" + SUMA_CPP, "[3,3]\n6", "[0,1]"),
    ("listas enlazadas, y una de ellas", "class Solution {\npublic:\n    ListNode* junta(vector<ListNode*>& lists) {\n        ListNode cab; ListNode* fin = &cab;\n"
     "        for (auto l : lists) while (l) { fin->next = l; fin = l; l = l->next; }\n        return cab.next;\n    }\n};", "lists = [[1,4],[],[2]]", "[1,4,2]"),
    ("un árbol, y su definición en un comentario", "/**\n * struct TreeNode {\n *     int val;\n * };\n */\nclass Solution {\npublic:\n    TreeNode* gira(TreeNode* root) {\n        if (!root) return nullptr;\n"
     "        swap(root->left, root->right);\n        gira(root->left); gira(root->right);\n        return root;\n    }\n};", "root = [4,2,7,1,null,6]", "[4,7,2,null,6,null,1]"),
    ("cambia lo que recibe", "class Solution {\npublic:\n    void rota(vector<vector<int>>& m) {\n        int n = m.size();\n        for (int i = 0; i < n; i++) for (int j = 0; j < i; j++) swap(m[i][j], m[j][i]);\n"
     "        for (auto& f : m) reverse(f.begin(), f.end());\n    }\n};", "m = [[1,2],[3,4]]", "[[3,1],[4,2]]"),
    ("textos, letras, decimales y booleanos", "class Solution {\npublic:\n    double f(string s, vector<vector<char>>& g, double x, bool si, vector<string>& w, long long k) {\n"
     "        return s.size() + (g[1][0] == 'c') + x + si + w[1].size() + k;\n    }\n};", 's = "a b", g = [["a","b"],["c","d"]], x = 0.25, si = true, w = ["", "xy"], k = 10', "17.25000"),
    ("otras funciones, privadas y static", "class Solution {\n    vector<vector<int>> r; vector<int> v;\n    void va(vector<int>& a, int i) { if (i == a.size()) { r.push_back(v); return; } va(a, i + 1); v.push_back(a[i]); va(a, i + 1); v.pop_back(); }\n"
     "public:\n    static bool cmp(int a, int b) { return a > b; }\n    vector<vector<int>> partes(vector<int>& nums) { sort(nums.begin(), nums.end(), cmp); va(nums, 0); return r; }\n};", "nums = [1,2]", "[[],[1],[2],[2,1]]"),
    ("diseñar una clase, con iteradores", "class Cache {\n    int cabe; list<pair<int, int>> l; unordered_map<int, list<pair<int, int>>::iterator> en;\npublic:\n    Cache(int n) : cabe(n) {}\n"
     "    int get(int k) {\n        if (!en.count(k)) return -1;\n        l.splice(l.begin(), l, en[k]);\n        return en[k]->second;\n    }\n    void put(int k, int v) {\n"
     "        if (get(k) != -1) { en[k]->second = v; return; }\n        if ((int)l.size() == cabe) { en.erase(l.back().first); l.pop_back(); }\n        l.push_front({k, v});\n        en[k] = l.begin();\n    }\n};",
     '["Cache","put","put","get","put","get"]\n[[2],[1,1],[2,2],[1],[3,3],[2]]', "[null,null,null,1,null,-1]"),
]


class Entrada(unittest.TestCase):
    def test_leer(self):
        self.assertEqual(lee('nums = [1,2], s = "a, b" k = -3\n'), [("nums", [1, 2]), ("s", "a, b"), ("k", -3)])
        self.assertEqual(lee("[1,[2]]\ntrue\n2.5"), [(None, [1, [2]]), (None, True), (None, 2.5)])
        self.assertEqual(limpia("Input: x = 1\nOutput: 2\nExplanation: x = 3").strip(), "x = 1")
        with self.assertRaises(ValueError):
            lee("nums = [1, 2")

    def test_a_quien_se_llama(self):
        """El juez llama al método que pide lo que hay en la entrada, y no a los que lo ayudan."""
        codigo = "    int f(int a, int b) { return g(a); }\n    int g(int a) { return h(a, a); }\n    int h(int a, int b) { return a; }"
        m = [("f", ["a", "b"]), ("g", ["a"]), ("h", ["a", "b"])]
        self.assertEqual(elige(m, codigo, ["a", "b"])[0], "f")
        self.assertEqual(elige(m, codigo, [None, None])[0], "f")

    def test_escribir(self):
        self.assertEqual([escribe(x) for x in (None, True, 2.5, 'a"b', [1, [True]], (1, 2))], ["null", "true", "2.50000", '"a\\"b"', "[1,[true]]", "[1,2]"])


class LeetCode(unittest.TestCase):
    def mira(self, lenguaje, casos):
        for titulo, codigo, entrada, espera in casos:
            with self.subTest(titulo):
                t = trazar(lenguaje, codigo, entrada)
                self.assertEqual((t["salida"].strip(), t["error"]), (espera, None))
                llamadas = [p["llamada"]["texto"] for p in t["pasos"] if p.get("llamada")]
                self.assertTrue(llamadas, "se ve por dentro")
                self.assertFalse([x for x in llamadas if x.startswith("Solution")], "la clase se da por sabida")
                self.assertFalse([p["linea"] for p in t["pasos"] if not 0 <= p["linea"] <= codigo.count("\n") + 1])

    def test_python(self):
        self.mira("python", PYTHON)

    @unittest.skipIf(falta(), falta() or "")
    def test_cpp(self):
        self.mira("cpp", CPP)

    def test_falta_algo_en_la_entrada(self):
        """Dice qué hay que escribir. No es un fallo del programa."""
        for lenguaje, codigo in (("python", SUMA_PY), ("cpp", SUMA_CPP)):
            if lenguaje == "cpp" and falta():
                continue
            for entrada in ("", "nums = [1,2]", "5\n1 2 3 4 5\n", "a = [1], b = 2"):
                with self.subTest(lenguaje, entrada=entrada), self.assertRaises(FaltaEntrada) as e:
                    trazar(lenguaje, codigo, entrada)
                self.assertEqual(str(e.exception), "«twoSum» recibe nums y target: escríbelo en la entrada, como en LeetCode: nums = …, target = …")

    def test_un_metodo_que_aun_no_esta(self):
        """Se ve lo que llega a hacer, y qué falta por escribir."""
        for lenguaje, codigo in (("python", "class Pila:\n    def __init__(self):\n        self.v = []\n    def push(self, x):\n        self.v.append(x)\n"),
                                 ("cpp", "class Pila {\n    vector<int> v;\npublic:\n    void push(int x) {\n        v.push_back(x);\n    }\n};")):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                t = trazar(lenguaje, codigo, '["Pila","push","pop"]\n[[],[4],[]]')
                self.assertEqual((t["error"]["tipo"], t["error"]["linea"]), ("entrada", 0))
                self.assertIn("«pop»", t["error"]["mensaje"])
                self.assertEqual([v for p in t["pasos"] for n, v in p.get("cambia", {}).items() if n.endswith(".v")][-1], [4])

    def test_otros_casos(self):
        """Los demás casos de prueba no vuelven a compilar: el juez lee cada entrada."""
        for lenguaje, codigo in (("python", SUMA_PY), ("cpp", SUMA_CPP)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                trazar(lenguaje, codigo, "nums = [2,7], target = 9")
                r = prueba(lenguaje, codigo, ["nums = [3,2,4], target = 6", "target = 6, nums = [3,3]", "nums = [1]"])
                self.assertEqual([x["salida"].strip() for x in r[:2]], ["[1,2]", "[0,1]"])
                self.assertIn("«twoSum» recibe nums y target", r[2]["error"]["mensaje"])

    @unittest.skipIf(falta(), falta() or "")
    def test_un_programa_normal_no_cambia(self):
        """Con main, o si la clase la usa el propio programa, no hay juez que valga."""
        for lenguaje, codigo in (("cpp", "#include <iostream>" + SUMA_CPP.replace("vector", "std::vector").replace("unordered_map", "std::unordered_map") + "int main() { std::vector<int> v{1, 2}; std::cout << Solution().twoSum(v, 3)[1]; }"),
                                 ("python", SUMA_PY + "\nprint(Solution().twoSum([1, 2], 3)[1])\n")):
            with self.subTest(lenguaje):
                self.assertEqual(trazar(lenguaje, codigo, "nums = [5,5], target = 10")["salida"].strip(), "1")


if __name__ == "__main__":
    unittest.main()
