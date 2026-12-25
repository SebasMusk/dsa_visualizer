/* ---
titulo: Dos que suman lo que piden, en una clase
problema: https://leetcode.com/problems/two-sum/
original: Two Sum
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  nums: lista  # 1d fija list
  sitio: mapa  # map mapa
entrada: |
  nums = [3, 8, 5, 1, 9], target = 6
salida: |
  [2,3]
--- */
// Una tabla guarda por qué sitios se ha pasado. De cada número se mira si ya ha salido el que le falta para llegar.
class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        unordered_map<int, int> sitio;
        for (int i = 0; i < (int)nums.size(); i++) {
            int falta = target - nums[i];
            if (sitio.count(falta)) return {sitio[falta], i};
            sitio[nums[i]] = i;
        }
        return {};
    }
};
