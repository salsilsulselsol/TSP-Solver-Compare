import random
import numpy as np
from utils import calculate_total_distance

class GeneticAlgorithmSolver:
    """Kelas untuk algoritma Genetika."""
    def __init__(self, cities_x, cities_y, population_size=100, generations=500, 
                 mutation_rate=0.01, elite_size=20, tournament_size=5):
        self.x = cities_x
        self.y = cities_y
        self.city_num = len(cities_x)
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.elite_size = elite_size
        self.tournament_size = tournament_size
        self.dist_matrix = self._create_distance_matrix()
        
    def _create_distance_matrix(self):
        """Membuat matriks jarak antar kota."""
        import math
        return [[math.sqrt((self.x[i] - self.x[j])**2 + (self.y[i] - self.y[j])**2) 
                for j in range(self.city_num)] for i in range(self.city_num)]
    
    def _create_initial_population(self):
        """Membuat populasi awal secara acak."""
        population = []
        for _ in range(self.population_size):
            route = list(range(self.city_num))
            random.shuffle(route)
            population.append(route)
        return population
    
    def _rank_routes(self, population):
        """Menghitung fitness dan mengurutkan populasi."""
        fitness_results = {}
        for i, route in enumerate(population):
            fitness_results[i] = 1 / calculate_total_distance(route, self.dist_matrix)
        return sorted(fitness_results.items(), key=lambda x: x[1], reverse=True)
    
    def _selection(self, ranked_population):
        """Memilih rute untuk reproduksi menggunakan tournament selection."""
        selection_results = []
        
        # Elitism - ambil rute terbaik
        for i in range(self.elite_size):
            selection_results.append(ranked_population[i][0])
        
        # Tournament selection untuk sisa populasi
        for _ in range(self.population_size - self.elite_size):
            tournament = random.sample(ranked_population, self.tournament_size)
            tournament_winner = max(tournament, key=lambda x: x[1])[0]
            selection_results.append(tournament_winner)
            
        return selection_results
    
    def _create_mating_pool(self, population, selection_results):
        """Membuat kumpulan rute untuk reproduksi."""
        mating_pool = []
        for i in selection_results:
            mating_pool.append(population[i])
        return mating_pool
    
    def _crossover(self, parent1, parent2):
        """Melakukan crossover antara dua rute induk."""
        child = [-1] * self.city_num
        
        # Pilih segmen dari parent1
        start, end = sorted(random.sample(range(self.city_num), 2))
        for i in range(start, end + 1):
            child[i] = parent1[i]
        
        # Isi sisa posisi dengan kota dari parent2 yang belum ada di child
        pointer = 0
        for i in range(self.city_num):
            if child[i] == -1:
                while parent2[pointer] in child:
                    pointer += 1
                child[i] = parent2[pointer]
                pointer += 1
                
        return child
    
    def _breed_population(self, mating_pool):
        """Membuat populasi baru melalui crossover."""
        children = []
        
        # Pertahankan elite
        for i in range(self.elite_size):
            children.append(mating_pool[i])
        
        # Crossover untuk sisa populasi
        for i in range(self.population_size - self.elite_size):
            parent1, parent2 = random.sample(mating_pool, 2)
            children.append(self._crossover(parent1, parent2))
            
        return children
    
    def _mutate(self, route):
        """Melakukan mutasi pada rute dengan menukar dua kota secara acak."""
        for i in range(self.city_num):
            if random.random() < self.mutation_rate:
                j = random.randint(0, self.city_num - 1)
                route[i], route[j] = route[j], route[i]
        return route
    
    def _mutate_population(self, population):
        """Melakukan mutasi pada populasi."""
        mutated_pop = []
        
        for i, route in enumerate(population):
            # Jangan mutasi elite jika elite_size > 0
            if i < self.elite_size and self.elite_size > 0:
                mutated_pop.append(route)
            else:
                mutated_pop.append(self._mutate(route))
                
        return mutated_pop
    
    def solve(self):
        """Menyelesaikan TSP menggunakan algoritma Genetika."""
        # Inisialisasi populasi
        population = self._create_initial_population()
        
        # Temukan rute terbaik awal
        ranked_population = self._rank_routes(population)
        best_route_idx = ranked_population[0][0]
        best_route = population[best_route_idx]
        best_distance = calculate_total_distance(best_route, self.dist_matrix)
        
        path_history = [(best_route, best_distance)]
        
        # Evolusi populasi
        for gen in range(self.generations):
            # Seleksi
            ranked_population = self._rank_routes(population)
            selection_results = self._selection(ranked_population)
            mating_pool = self._create_mating_pool(population, selection_results)
            
            # Crossover
            children = self._breed_population(mating_pool)
            
            # Mutasi
            population = self._mutate_population(children)
            
            # Cek rute terbaik di generasi ini
            ranked_population = self._rank_routes(population)
            current_best_idx = ranked_population[0][0]
            current_best_route = population[current_best_idx]
            current_distance = calculate_total_distance(current_best_route, self.dist_matrix)
            
            # Update rute terbaik jika ditemukan yang lebih baik
            if current_distance < best_distance:
                best_route = current_best_route
                best_distance = current_distance
                path_history.append((best_route, best_distance))
            
            # Tambahkan ke history setiap 10 generasi
            if gen % 10 == 0:
                path_history.append((best_route, best_distance))
        
        return best_route, best_distance, path_history
    
    @staticmethod
    def get_params_info():
        """Return information about algorithm parameters."""
        return {
            "name": "Genetic Algorithm",
            "params": [
                {"name": "population_size", "label": "Ukuran Populasi", "default": 100, "type": "int"},
                {"name": "generations", "label": "Jumlah Generasi", "default": 500, "type": "int"},
                {"name": "mutation_rate", "label": "Tingkat Mutasi", "default": 0.01, "type": "float"},
                {"name": "elite_size", "label": "Ukuran Elite", "default": 20, "type": "int"},
                {"name": "tournament_size", "label": "Ukuran Tournament", "default": 5, "type": "int"}
            ]
        }