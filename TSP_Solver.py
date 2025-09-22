# TSP_Solver.py - Main interface for TSP algorithms

from utils import load_cities_from_tsp, plot_final_route, create_animation_gif
from greedy_solver import GreedySolver
from tabu_search_solver import TabuSearchSolver
from simulated_annealing_solver import SimulatedAnnealingSolver
from genetic_algorithm_solver import GeneticAlgorithmSolver

# Dictionary of available solvers
AVAILABLE_SOLVERS = {
    "Greedy": GreedySolver,
    "Tabu Search": TabuSearchSolver,
    "Simulated Annealing": SimulatedAnnealingSolver,
    "Genetic Algorithm": GeneticAlgorithmSolver
}

def get_available_algorithms():
    """Returns a list of available algorithm names."""
    return list(AVAILABLE_SOLVERS.keys())

def get_algorithm_params(algorithm_name):
    """Returns parameter information for the specified algorithm."""
    if algorithm_name in AVAILABLE_SOLVERS:
        return AVAILABLE_SOLVERS[algorithm_name].get_params_info()
    return None

def create_solver(algorithm_name, cities_x, cities_y, **kwargs):
    """Creates and returns a solver instance for the specified algorithm."""
    if algorithm_name in AVAILABLE_SOLVERS:
        return AVAILABLE_SOLVERS[algorithm_name](cities_x, cities_y, **kwargs)
    return None

# For backward compatibility
def greedy_solve(dist_matrix, city_num):
    """Legacy function for greedy algorithm."""
    import random
    from utils import calculate_total_distance
    
    start_node = random.randint(0, city_num - 1)
    unvisited = set(range(city_num))
    unvisited.remove(start_node)
    path = [start_node]
    current_city = start_node
    while unvisited:
        nearest_city = min(unvisited, key=lambda city: dist_matrix[current_city][city])
        path.append(nearest_city)
        unvisited.remove(nearest_city)
        current_city = nearest_city
    distance = calculate_total_distance(path, dist_matrix)
    
    path_history = [(path, distance)]
    
    return path, distance, path_history