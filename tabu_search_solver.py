# Tabu Search adalah algoritma metaheuristik yang mencari solusi optimal dengan menghindari siklus lokal menggunakan memori tabu.
import math
import random
from utils import calculate_total_distance


class TabuSearchSolver:
    """
    Kelas untuk membungkus semua logika algoritma Tabu Search.
    Tabu Search adalah algoritma pencarian solusi yang menggunakan memori tabu untuk menghindari solusi yang sudah pernah dikunjungi,
    sehingga dapat keluar dari local optimum. Algoritma ini melakukan eksplorasi tetangga solusi dengan beberapa jenis operasi (swap, reversion, insertion),
    dan menyimpan solusi terbaik yang ditemukan selama iterasi.
    """
    def __init__(self, cities_x, cities_y, max_iter=200, stagnation_limit=50):
        # Inisialisasi parameter dan data kota
        self.x = cities_x
        self.y = cities_y
        self.city_num = len(cities_x)
        self.max_iter = max_iter  # Jumlah maksimum iterasi
        self.stagnation_limit = stagnation_limit  # Batas iterasi tanpa perbaikan sebelum berhenti
        # Matriks jarak antar kota
        self.dist_matrix = [[self._euclidean_dist(i, j) for j in range(self.city_num)] for i in range(self.city_num)]
        self.gbest_path = []  # Menyimpan rute terbaik global
        self.gbest_distance = float('inf')  # Menyimpan jarak terbaik global


    def _euclidean_dist(self, i, j):
        # Menghitung jarak Euclidean antara dua kota
        return math.sqrt((self.x[i] - self.x[j])**2 + (self.y[i] - self.y[j])**2)


    def _swap(self, sol, i, j):
        # Menukar dua kota pada solusi
        new_sol = sol.copy(); new_sol[i], new_sol[j] = sol[j], sol[i]; return new_sol


    def _reversion(self, sol, i, j):
        # Membalik urutan kota antara indeks i dan j
        new_sol = sol.copy(); ind1, ind2 = min(i, j), max(i, j); new_sol[ind1:ind2+1] = new_sol[ind1:ind2+1][::-1]; return new_sol


    def _insertion(self, sol, i, j):
        # Memindahkan kota di posisi i ke posisi j
        new_sol = sol.copy(); city_to_insert = new_sol.pop(i); new_sol.insert(j, city_to_insert); return new_sol


    def _act(self, sol, action):
        # Melakukan aksi (swap, reversion, insertion) pada solusi
        action_type, i, j = action
        if action_type == 1: return self._swap(sol, i, j)
        elif action_type == 2: return self._reversion(sol, i, j)
        else: return self._insertion(sol, i, j)


    def solve(self):
        """
        Menjalankan algoritma Tabu Search dan selalu mengembalikan riwayat path.
        1. Inisialisasi solusi acak.
        2. Buat daftar aksi tetangga (swap, reversion, insertion).
        3. Untuk setiap iterasi:
           a. Cari solusi tetangga terbaik yang tidak tabu atau memenuhi aspirasi.
           b. Update solusi saat ini dan tabu list.
           c. Jika solusi lebih baik dari global best, simpan dan reset stagnasi.
           d. Simpan riwayat solusi terbaik untuk animasi.
           e. Berhenti jika stagnasi terlalu lama.
        """
        # 1. Inisialisasi solusi acak
        sol = list(range(self.city_num))
        random.shuffle(sol)
        
        self.gbest_path = sol.copy()
        self.gbest_distance = calculate_total_distance(self.gbest_path, self.dist_matrix)
        stagnation_counter = 0  # Menghitung iterasi tanpa perbaikan

        path_history_for_gif = []  # Menyimpan riwayat solusi terbaik

        # 2. Buat daftar aksi tetangga
        action_list = []
        # Swap
        for i in range(self.city_num - 1):
            for j in range(i + 1, self.city_num):
                action_list.append([1, i, j])
        # Reversion
        for i in range(self.city_num - 1):
            for j in range(i + 1, self.city_num):
                if abs(i - j) > 1:
                    action_list.append([2, i, j])
        # Insertion
        for i in range(self.city_num):
            for j in range(self.city_num):
                if i != j:
                    action_list.append([3, i, j])
        
        na = len(action_list)  # Jumlah aksi
        TC = [0] * na  # Tabu Counter untuk setiap aksi
        TL = round(math.sqrt(na))  # Tabu Length (panjang tabu)

        # 3. Iterasi utama
        for t in range(self.max_iter):
            best_candidate_length = float('inf')
            best_candidate_index = -1
            # a. Cari tetangga terbaik
            for i in range(na):
                new_sol = self._act(sol, action_list[i])
                new_length = calculate_total_distance(new_sol, self.dist_matrix)
                
                is_not_tabu = TC[i] == 0  # Aksi tidak tabu
                aspiration_met = new_length < self.gbest_distance  # Aspirasi: solusi lebih baik dari global best

                if is_not_tabu or aspiration_met:
                    if new_length < best_candidate_length:
                        best_candidate_length = new_length
                        best_candidate_sol = new_sol
                        best_candidate_index = i
            # b. Update solusi dan tabu list
            sol = best_candidate_sol
            for i in range(na):
                TC[i] = max(0, TC[i] - 1)  # Kurangi tabu counter
            if best_candidate_index != -1:
                TC[best_candidate_index] = TL  # Set aksi terpilih menjadi tabu
            # c. Update global best jika ada perbaikan
            if best_candidate_length < self.gbest_distance:
                self.gbest_distance = best_candidate_length
                self.gbest_path = sol.copy()
                stagnation_counter = 0
            else:
                stagnation_counter += 1
            # d. Simpan riwayat solusi terbaik
            path_history_for_gif.append((self.gbest_path, self.gbest_distance))
            # e. Berhenti jika stagnasi
            if stagnation_counter >= self.stagnation_limit:
                print(f"Berhenti karena stagnasi pada iterasi {t+1}")
                break
        
        return self.gbest_path, self.gbest_distance, path_history_for_gif
        
    @staticmethod
    def get_params_info():
        """
        Mengembalikan informasi parameter yang dapat diatur untuk algoritma Tabu Search.
        """
        return {
            "name": "Tabu Search",
            "params": [
                {"name": "max_iter", "label": "Iterasi Maksimum", "default": 200, "type": "int"},
                {"name": "stagnation_limit", "label": "Batas Stagnasi", "default": 50, "type": "int"}
            ]
        }