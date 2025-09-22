import math
import os
import imageio
import matplotlib.pyplot as plt
import tsplib95

def load_cities_from_tsp(filepath):
    """Memuat data kota dari file .tsp menggunakan tsplib95."""
    try:
        problem = tsplib95.load(filepath)
        if not problem.node_coords:
            print("File tidak mengandung koordinat node eksplisit (NODE_COORD_SECTION).")
            return None, None
        x = [coord[0] for coord in problem.node_coords.values()]
        y = [coord[1] for coord in problem.node_coords.values()]
        return x, y
    except Exception as e:
        print(f"Gagal memuat file TSP: {e}")
        return None, None

def calculate_total_distance(path, dist_matrix):
    """Menghitung total jarak dari sebuah rute berdasarkan matriks jarak."""
    length = 0
    for i in range(len(path) - 1):
        length += dist_matrix[path[i]][path[i + 1]]
    length += dist_matrix[path[-1]][path[0]]
    return length

def create_animation_gif(x, y, path_history, algorithm_name):
    """Membuat GIF dari riwayat rute. Fungsi ini berjalan di thread utama."""
    frame_dir = "frames"
    if not os.path.exists(frame_dir):
        os.makedirs(frame_dir)
    
    filenames = []
    print(f"Membuat frame untuk GIF {algorithm_name}...")
    for i, data in enumerate(path_history):
        path, distance = data
        plt.figure()
        plt.scatter(x, y, color='black')
        path_x = [x[city] for city in path] + [x[path[0]]]
        path_y = [y[city] for city in path] + [y[path[0]]]
        plt.plot(path_x, path_y, color='blue')
        title = f'({algorithm_name}) Iterasi {i + 1} | Jarak: {distance:.2f}'
        plt.title(title)
        filename = os.path.join(frame_dir, f'iter_{i+1}.png')
        filenames.append(filename)
        plt.savefig(filename)
        plt.close()

    gif_filename = f'Animation_{algorithm_name.replace(" ", "_")}.gif'
    print(f"Menggabungkan frame menjadi {gif_filename}...")
    with imageio.get_writer(gif_filename, mode='I', duration=0.1) as writer:
        for filename in filenames:
            image = imageio.imread(filename)
            writer.append_data(image)
    for filename in filenames:
        os.remove(filename)
    os.rmdir(frame_dir)
    print(f"{gif_filename} selesai dibuat.")

def plot_final_route(x, y, path, distance, title, ax):
    """Membuat plot rute akhir pada axes matplotlib yang diberikan."""
    ax.clear()
    ax.scatter(x, y, color='black')
    path_x = [x[city] for city in path] + [x[path[0]]]
    path_y = [y[city] for city in path] + [y[path[0]]]
    ax.plot(path_x, path_y, color='blue', marker='o')
    ax.set_title(f"{title}\nJarak: {distance:.2f}")
    ax.set_xlabel("Koordinat x")
    ax.set_ylabel("Koordinat y")