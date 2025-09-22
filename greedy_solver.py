import random
from utils import calculate_total_distance

class GreedySolver:
    """Kelas untuk algoritma Greedy (Nearest Neighbor)."""
    def __init__(self, cities_x, cities_y, **kwargs):
        self.cities_x = cities_x
        self.cities_y = cities_y
        self.city_num = len(cities_x)
        self.dist_matrix = self._create_distance_matrix()
        
    def _create_distance_matrix(self):
        """Membuat matriks jarak antar kota."""
        import math
        return [[math.sqrt((self.cities_x[i] - self.cities_x[j])**2 + 
                          (self.cities_y[i] - self.cities_y[j])**2) 
                for j in range(self.city_num)] for i in range(self.city_num)]
    
    def solve(self):
        """
        Menyelesaikan TSP menggunakan algoritma Greedy (Nearest Neighbor).
        """
        start_node = random.randint(0, self.city_num - 1)
        unvisited = set(range(self.city_num))
        unvisited.remove(start_node)
        path = [start_node]
        current_city = start_node
        
        while unvisited:
            nearest_city = min(unvisited, key=lambda city: self.dist_matrix[current_city][city])
            path.append(nearest_city)
            unvisited.remove(nearest_city)
            current_city = nearest_city
            
        distance = calculate_total_distance(path, self.dist_matrix)
        path_history = [(path, distance)]
        
        return path, distance, path_history
        
    @staticmethod
    def get_params_info():
        """Return information about algorithm parameters."""
        return {
            "name": "Greedy (Nearest Neighbor)",
            "params": []  # No parameters for greedy algorithm
        }