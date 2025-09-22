import math
import random
from utils import calculate_total_distance

class SimulatedAnnealingSolver:
    """Kelas untuk algoritma Simulated Annealing."""
    def __init__(self, cities_x, cities_y, initial_temp=1000, cooling_rate=0.95, min_temp=1, max_iter=1000):
        self.x = cities_x
        self.y = cities_y
        self.city_num = len(cities_x)
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate
        self.min_temp = min_temp
        self.max_iter = max_iter
        self.dist_matrix = self._create_distance_matrix()
        
    def _create_distance_matrix(self):
        """Membuat matriks jarak antar kota."""
        return [[math.sqrt((self.x[i] - self.x[j])**2 + (self.y[i] - self.y[j])**2) 
                for j in range(self.city_num)] for i in range(self.city_num)]
    
    def _swap_cities(self, path, i, j):
        """Menukar posisi dua kota dalam rute."""
        new_path = path.copy()
        new_path[i], new_path[j] = new_path[j], new_path[i]
        return new_path
    
    def solve(self):
        """Menyelesaikan TSP menggunakan algoritma Simulated Annealing."""
        # Inisialisasi solusi awal secara acak
        current_path = list(range(self.city_num))
        random.shuffle(current_path)
        current_distance = calculate_total_distance(current_path, self.dist_matrix)
        
        best_path = current_path.copy()
        best_distance = current_distance
        
        temp = self.initial_temp
        path_history = [(best_path, best_distance)]
        
        iteration = 0
        while temp > self.min_temp and iteration < self.max_iter:
            # Pilih dua kota secara acak untuk ditukar
            i, j = random.sample(range(self.city_num), 2)
            
            # Buat solusi baru dengan menukar dua kota
            new_path = self._swap_cities(current_path, i, j)
            new_distance = calculate_total_distance(new_path, self.dist_matrix)
            
            # Hitung delta energi
            delta = new_distance - current_distance
            
            # Jika solusi baru lebih baik atau diterima berdasarkan probabilitas
            if delta < 0 or random.random() < math.exp(-delta / temp):
                current_path = new_path
                current_distance = new_distance
                
                # Update solusi terbaik jika ditemukan yang lebih baik
                if current_distance < best_distance:
                    best_path = current_path.copy()
                    best_distance = current_distance
                    path_history.append((best_path, best_distance))
            
            # Turunkan temperatur
            temp *= self.cooling_rate
            iteration += 1
            
            # Tambahkan ke history setiap 10 iterasi
            if iteration % 10 == 0:
                path_history.append((best_path, best_distance))
        
        return best_path, best_distance, path_history
    
    @staticmethod
    def get_params_info():
        """Return information about algorithm parameters."""
        return {
            "name": "Simulated Annealing",
            "params": [
                {"name": "initial_temp", "label": "Temperatur Awal", "default": 1000, "type": "float"},
                {"name": "cooling_rate", "label": "Tingkat Pendinginan", "default": 0.95, "type": "float"},
                {"name": "min_temp", "label": "Temperatur Minimum", "default": 1, "type": "float"},
                {"name": "max_iter", "label": "Iterasi Maksimum", "default": 1000, "type": "int"}
            ]
        }