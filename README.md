
# TSP Solver Dashboard

Aplikasi ini adalah dashboard interaktif untuk membandingkan berbagai algoritma penyelesaian Traveling Salesman Problem (TSP) secara visual dan intuitif. Anda dapat memuat file TSP, memilih hingga 4 algoritma sekaligus, mengatur parameter, melihat hasil visualisasi rute, dan membuat animasi GIF proses pencarian solusi.

## Fitur Utama
- **Mendukung beberapa algoritma:**
    - Greedy (Nearest Neighbor)
    - Tabu Search
    - Simulated Annealing
    - Genetic Algorithm
- **Visualisasi rute** hasil tiap algoritma secara berdampingan.
- **Pengaturan parameter** untuk setiap algoritma.
- **Animasi GIF** proses pencarian solusi untuk setiap algoritma.
- **Antarmuka modern** berbasis Tkinter + Matplotlib.

## Cara Menggunakan
1. Jalankan `main_app.py`.
2. Klik "Muat File TSP" dan pilih file `.tsp` (format TSPLIB, misal `berlin52.tsp`).
3. Pilih algoritma dan atur parameter sesuai kebutuhan.
4. Klik "Jalankan Perbandingan" untuk melihat hasil visualisasi dan jarak terbaik.
5. Setelah selesai, Anda dapat membuat animasi GIF untuk setiap algoritma.

## Struktur Folder
- `main_app.py` : GUI utama
- `TSP_Solver.py` : Interface algoritma
- `utils.py` : Fungsi utilitas (visualisasi, hitung jarak, dsb)
- `greedy_solver.py`, `tabu_search_solver.py`, `simulated_annealing_solver.py`, `genetic_algorithm_solver.py` : Implementasi algoritma
- `berlin52.tsp` : Contoh file TSP

## Kebutuhan
- Python 3.8+
- Paket: `matplotlib`, `imageio`, `tsplib95`, `numpy`

Install dependensi:
```
pip install matplotlib imageio tsplib95 numpy
```

## Catatan
- Parameter algoritma sangat mempengaruhi hasil, terutama untuk Simulated Annealing dan Genetic Algorithm.
- Untuk file TSP besar, proses bisa memakan waktu lebih lama.

---

Dikembangkan untuk tugas kuliah dan eksplorasi algoritma optimasi.

