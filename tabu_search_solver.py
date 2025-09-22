import math
import random
from utils import calculate_total_distance

class TabuSearchSolver:
    """Kelas untuk membungkus semua logika algoritma Tabu Search."""
    def __init__(self, cities_x, cities_y, max_iter=200, stagnation_limit=50):
        self.x = cities_x
        self.y = cities_y
        self.city_num = len(cities_x)
        self.max_iter = max_iter
        self.stagnation_limit = stagnation_limit
        self.dist_matrix = [[self._euclidean_dist(i, j) for j in range(self.city_num)] for i in range(self.city_num)]
        self.gbest_path = []
        self.gbest_distance = float('inf')

    def _euclidean_dist(self, i, j):
        return math.sqrt((self.x[i] - self.x[j])**2 + (self.y[i] - self.y[j])**2)

    def _swap(self, sol, i, j):
        new_sol = sol.copy(); new_sol[i], new_sol[j] = sol[j], sol[i]; return new_sol

    def _reversion(self, sol, i, j):
        new_sol = sol.copy(); ind1, ind2 = min(i, j), max(i, j); new_sol[ind1:ind2+1] = new_sol[ind1:ind2+1][::-1]; return new_sol

    def _insertion(self, sol, i, j):
        new_sol = sol.copy(); city_to_insert = new_sol.pop(i); new_sol.insert(j, city_to_insert); return new_sol

    def _act(self, sol, action):
        action_type, i, j = action
        if action_type == 1: return self._swap(sol, i, j)
        elif action_type == 2: return self._reversion(sol, i, j)
        else: return self._insertion(sol, i, j)

    def solve(self):
        """Menjalankan algoritma Tabu Search dan selalu mengembalikan riwayat path."""
        sol = list(range(self.city_num))
        random.shuffle(sol)
        
        self.gbest_path = sol.copy()
        self.gbest_distance = calculate_total_distance(self.gbest_path, self.dist_matrix)
        stagnation_counter = 0

        path_history_for_gif = []

        action_list = []
        for i in range(self.city_num - 1):
            for j in range(i + 1, self.city_num): action_list.append([1, i, j])
        for i in range(self.city_num - 1):
            for j in range(i + 1, self.city_num):
                if abs(i - j) > 1: action_list.append([2, i, j])
        for i in range(self.city_num):
            for j in range(self.city_num):
                if i != j: action_list.append([3, i, j])
        
        na = len(action_list)
        TC = [0] * na
        TL = round(math.sqrt(na))

        for t in range(self.max_iter):
            best_candidate_length = float('inf')
            best_candidate_index = -1
            
            for i in range(na):
                new_sol = self._act(sol, action_list[i])
                new_length = calculate_total_distance(new_sol, self.dist_matrix)
                
                is_not_tabu = TC[i] == 0
                aspiration_met = new_length < self.gbest_distance

                if is_not_tabu or aspiration_met:
                    if new_length < best_candidate_length:
                        best_candidate_length = new_length
                        best_candidate_sol = new_sol
                        best_candidate_index = i
            
            sol = best_candidate_sol
            
            for i in range(na): TC[i] = max(0, TC[i] - 1)
            if best_candidate_index != -1: TC[best_candidate_index] = TL
            
            if best_candidate_length < self.gbest_distance:
                self.gbest_distance = best_candidate_length
                self.gbest_path = sol.copy()
                stagnation_counter = 0
            else:
                stagnation_counter += 1
            
            path_history_for_gif.append((self.gbest_path, self.gbest_distance))
            
            if stagnation_counter >= self.stagnation_limit:
                print(f"Berhenti karena stagnasi pada iterasi {t+1}")
                break
        
        return self.gbest_path, self.gbest_distance, path_history_for_gif
        
    @staticmethod
    def get_params_info():
        """Return information about algorithm parameters."""
        return {
            "name": "Tabu Search",
            "params": [
                {"name": "max_iter", "label": "Iterasi Maksimum", "default": 200, "type": "int"},
                {"name": "stagnation_limit", "label": "Batas Stagnasi", "default": 50, "type": "int"}
            ]
        }