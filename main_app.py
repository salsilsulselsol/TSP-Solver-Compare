import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import time
import os
import math

from TSP_Solver import get_available_algorithms, get_algorithm_params, create_solver
from utils import load_cities_from_tsp, plot_final_route, create_animation_gif

class AlgorithmFrame(ttk.LabelFrame):
    """Frame for algorithm selection and parameters."""
    def __init__(self, parent, algorithm_index, on_selection_change=None):
        super().__init__(parent, text=f"Algoritma {algorithm_index+1}", padding=16)
        self.algorithm_index = algorithm_index
        self.on_selection_change = on_selection_change
        self.param_entries = {}

        # Algorithm selection
        ttk.Label(self, text="Pilih Algoritma:", font=('Segoe UI', 10, 'bold')).pack(fill=tk.X, pady=(0,2))
        algorithms = [""] + get_available_algorithms()  # Add empty option at the beginning
        self.algorithm_combo = ttk.Combobox(self, state="readonly", values=algorithms)
        self.algorithm_combo.pack(fill=tk.X, pady=(0,8))
        self.algorithm_combo.bind("<<ComboboxSelected>>", self._on_algorithm_selected)

        # Enable checkbox
        self.enabled_var = tk.BooleanVar(value=True if algorithm_index == 0 else False)
        self.enabled_check = ttk.Checkbutton(self, text="Aktifkan", variable=self.enabled_var)
        self.enabled_check.pack(fill=tk.X, pady=(0,8))

        # Parameters frame
        self.params_frame = ttk.Frame(self)
        self.params_frame.pack(fill=tk.X, pady=(0,10))

        # GIF button (initially hidden)
        self.gif_frame = ttk.Frame(self)
        self.gif_button = ttk.Button(self.gif_frame, text="Buat GIF Animasi", 
                                    command=lambda: self.on_gif_button_clicked(),
                                    style='Accent.TButton')
        self.gif_button.pack(fill=tk.X, pady=2)

        # Results label
        self.result_label = ttk.Label(self, text="-", font=('Segoe UI', 11, 'bold'), foreground="#4F8EF7")
        self.result_label.pack(fill=tk.X, pady=(4,10))

        # Set default algorithm for first frame
        if algorithm_index == 0:
            self.algorithm_combo.current(0)
            self._on_algorithm_selected(None)
    
    def _on_algorithm_selected(self, event):
        """Handle algorithm selection change."""
        # Clear existing parameters
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        selected_algo = self.algorithm_combo.get()
        if not selected_algo:
            return
            
        # Get parameters for selected algorithm
        params_info = get_algorithm_params(selected_algo)
        if params_info and params_info["params"]:
            for param in params_info["params"]:
                param_frame = ttk.Frame(self.params_frame)
                param_frame.pack(fill=tk.X, pady=2)
                
                label = ttk.Label(param_frame, text=f"{param['label']}:")
                label.pack(side=tk.LEFT)
                
                entry = ttk.Entry(param_frame)
                entry.insert(0, str(param["default"]))
                entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)
                
                self.param_entries[param["name"]] = entry
        
        # Notify parent if callback provided
        if self.on_selection_change:
            self.on_selection_change()
    
    def get_algorithm_config(self):
        """Get the selected algorithm and its parameters."""
        if not self.enabled_var.get():
            return None
            
        selected_algo = self.algorithm_combo.get()
        if not selected_algo:
            return None
            
        params = {}
        for param_name, entry in self.param_entries.items():
            try:
                # Convert parameter to appropriate type
                param_info = next((p for p in get_algorithm_params(selected_algo)["params"] 
                                  if p["name"] == param_name), None)
                if param_info:
                    if param_info["type"] == "int":
                        params[param_name] = int(entry.get())
                    elif param_info["type"] == "float":
                        params[param_name] = float(entry.get())
                    else:
                        params[param_name] = entry.get()
            except ValueError:
                # Use default if conversion fails
                params[param_name] = param_info["default"] if param_info else entry.get()
                
        return {
            "name": selected_algo,
            "params": params
        }
    
    def show_gif_button(self, show=True):
        """Show or hide the GIF button."""
        if show:
            self.gif_frame.pack(fill=tk.X, pady=5)
        else:
            self.gif_frame.pack_forget()
    
    def on_gif_button_clicked(self):
        """Handle GIF button click."""
        # This will be overridden by the main app
        pass
    
    def update_result(self, path, distance, exec_time):
        """Update the result label with algorithm results."""
        self.result_label.config(text=f"Jarak: {distance:.2f} ({exec_time:.2f} detik)")
        
    def reset(self):
        """Reset the frame to its initial state."""
        self.result_label.config(text="-")
        self.show_gif_button(False)


class TspGuiApp:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg="#f7f7fa")
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('.', font=('Segoe UI', 10))
        style.configure('TLabel', background="#f7f7fa")
        style.configure('TFrame', background="#f7f7fa")
        style.configure('TButton', font=('Segoe UI', 10, 'bold'), padding=8, background="#4F8EF7", foreground="white")
        style.configure('Accent.TButton', font=('Segoe UI', 10, 'bold'), padding=8, background="#4F8EF7", foreground="white")
        style.map('Accent.TButton', background=[('active', '#2563eb')])
        style.configure('TEntry', padding=4)
        style.configure('TLabelframe', background="#f7f7fa", font=('Segoe UI', 11, 'bold'))
        style.configure('TLabelframe.Label', background="#f7f7fa", font=('Segoe UI', 11, 'bold'))

        self.root.title("TSP Solver Dashboard")
        # Window setup
        window_width = 1400
        window_height = 720
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        center_x = int(screen_width/2 - window_width / 2)
        center_y = int(screen_height/2 - window_height / 2) - 40
        self.root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')

        self.cities_x = None
        self.cities_y = None
        self.path_histories = {} 
        self.max_algorithms = 4  # Maximum number of algorithms to compare

        self.main_frame = ttk.Frame(self.root, padding=16)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Control panel on the left with scrollbar
        self.control_outer_frame = ttk.Frame(self.main_frame)
        self.control_outer_frame.pack(side=tk.LEFT, fill=tk.Y, padx=16, pady=8)

        # Add scrollbar
        self.control_canvas = tk.Canvas(self.control_outer_frame)
        self.scrollbar = ttk.Scrollbar(self.control_outer_frame, orient="vertical", command=self.control_canvas.yview)
        self.control_frame = ttk.LabelFrame(self.control_canvas, text="Kontrol", padding=16)

        # Configure scrolling
        self.control_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.control_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Create window in canvas for control frame
        self.control_window = self.control_canvas.create_window((0, 0), window=self.control_frame, anchor="nw")

        # Update scroll region when control frame size changes
        def configure_scroll_region(event):
            self.control_canvas.configure(scrollregion=self.control_canvas.bbox("all"))
            self.control_canvas.itemconfig(self.control_window, width=self.control_canvas.winfo_width())

        self.control_frame.bind("<Configure>", configure_scroll_region)
        self.control_canvas.bind("<Configure>", lambda e: self.control_canvas.itemconfig(self.control_window, width=self.control_canvas.winfo_width()))

        # Plot area on the right
        self.plot_frame = ttk.Frame(self.main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        # File loading section
        self.file_frame = ttk.Frame(self.control_frame)
        self.file_frame.pack(fill=tk.X, pady=(0,10))

        ttk.Button(self.file_frame, text="Muat File TSP (.tsp)", command=self.load_file, style='Accent.TButton').pack(fill=tk.X, pady=(0,6))
        self.file_label = ttk.Label(self.file_frame, text="Tidak ada file dimuat", wraplength=200)
        self.file_label.pack(fill=tk.X, pady=5)

        ttk.Separator(self.control_frame, orient='horizontal').pack(fill='x', pady=10)

        # Algorithm selection frames
        self.algorithm_frames = []
        for i in range(self.max_algorithms):
            algo_frame = AlgorithmFrame(self.control_frame, i, self.on_algorithm_selection_change)
            algo_frame.pack(fill=tk.X, pady=5)
            # Override the GIF button click handler
            algo_frame.on_gif_button_clicked = lambda idx=i: self.generate_gif(idx)
            self.algorithm_frames.append(algo_frame)

        # Run button
        self.run_button = ttk.Button(self.control_frame, text="Jalankan Perbandingan", command=self.run_solvers)
        self.run_button.pack(fill=tk.X, pady=10)

        # Status label
        self.status_label = ttk.Label(self.control_frame, text="Status: Menunggu")
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X, pady=10)

        # Setup matplotlib figure for plotting
        self.fig = Figure(figsize=(12, 6), dpi=100)
        self.fig.suptitle("Perbandingan Hasil Algoritma TSP", fontsize=16)
        # Create a grid of subplots based on max_algorithms
        self.axes = []
        rows = (self.max_algorithms + 1) // 2  # Calculate rows needed (2 columns)
        for i in range(self.max_algorithms):
            ax = self.fig.add_subplot(rows, 2, i+1)
            self.axes.append(ax)
        # Tambahkan jarak antar subplot agar tidak bertabrakan
        self.fig.subplots_adjust(hspace=0.5, wspace=0.3, top=0.88, bottom=0.10)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.fig.tight_layout(rect=[0, 0.03, 1, 0.95])

        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self):
        if messagebox.askokcancel("Keluar", "Apakah Anda yakin ingin keluar?"):
            self.root.quit()
            self.root.destroy()

    def on_algorithm_selection_change(self):
        """Handle algorithm selection changes."""
        # This could be used to dynamically update the UI based on selections
        pass

    def load_file(self):
        filepath = filedialog.askopenfilename(
            title="Pilih file TSP", 
            filetypes=(("TSP files", "*.tsp"), ("All files", "*.*"))
        )
        if not filepath:
            return
            
        self.cities_x, self.cities_y = load_cities_from_tsp(filepath)
        if self.cities_x is not None:
            filename = os.path.basename(filepath)
            self.file_label.config(text=f"File dimuat: {filename}\n({len(self.cities_x)} kota)")
            self.status_label.config(text="Status: Siap untuk dijalankan")
            
            # Reset all algorithm frames and plots
            for i, ax in enumerate(self.axes):
                ax.clear()
                ax.set_title(f"Algoritma {i+1}")
                self.algorithm_frames[i].reset()
            self.fig.tight_layout(rect=[0, 0.03, 1, 0.95])
            self.fig.subplots_adjust(hspace=0.5, wspace=0.3, top=0.88, bottom=0.10)
            self.canvas.draw()
            self.path_histories = {}
        else:
            messagebox.showerror("Error", "Gagal memproses file TSP.")

    def run_solvers(self):
        if self.cities_x is None:
            messagebox.showwarning("Peringatan", "Silakan muat file TSP terlebih dahulu.")
            return
            
        # Get configurations for enabled algorithms
        configs = []
        for frame in self.algorithm_frames:
            config = frame.get_algorithm_config()
            if config:
                configs.append(config)
        
        if not configs:
            messagebox.showwarning("Peringatan", "Pilih setidaknya satu algoritma.")
            return
            
        # Disable UI during execution
        self.run_button.config(state=tk.DISABLED)
        for frame in self.algorithm_frames:
            frame.show_gif_button(False)
            
        self.status_label.config(text="Status: Menjalankan algoritma...")
        
        # Start solver thread
        threading.Thread(target=self._solve_thread, args=(configs,), daemon=True).start()

    def _solve_thread(self, configs):
        """Run all selected algorithms in a separate thread."""
        self.path_histories = {}  # Reset path histories
        
        for i, config in enumerate(configs):
            algo_name = config["name"]
            params = config["params"]
            
            # Create solver instance
            solver = create_solver(algo_name, self.cities_x, self.cities_y, **params)
            if not solver:
                continue
                
            # Run solver and time it
            start_time = time.time()
            path, distance, history = solver.solve()
            exec_time = time.time() - start_time
            
            # Store results
            self.path_histories[i] = {
                "name": algo_name,
                "history": history,
                "path": path,
                "distance": distance,
                "time": exec_time
            }
            
            # Update UI in main thread
            frame_idx = next((idx for idx, frame in enumerate(self.algorithm_frames) 
                             if frame.get_algorithm_config() and 
                                frame.get_algorithm_config()["name"] == algo_name), i)
                                
            self.root.after(0, self.update_results, frame_idx, path, distance, exec_time, history)
        
        # Enable UI when done
        self.root.after(0, self.on_solving_complete)

    def update_results(self, frame_idx, path, distance, exec_time, history):
        """Update results for a specific algorithm."""
        # Update the corresponding algorithm frame
        self.algorithm_frames[frame_idx].update_result(path, distance, exec_time)
        
        # Update the plot
        algo_name = self.algorithm_frames[frame_idx].algorithm_combo.get()
        plot_final_route(
            self.cities_x, self.cities_y, path, distance, 
            f"Hasil {algo_name}", self.axes[frame_idx]
        )
        self.fig.tight_layout(rect=[0, 0.03, 1, 0.95])
        self.fig.subplots_adjust(hspace=0.5, wspace=0.3, top=0.88, bottom=0.10)
        self.canvas.draw()

    def on_solving_complete(self):
        """Called when all algorithms have finished running."""
        self.status_label.config(text="Status: Selesai. Siap membuat GIF.")
        self.run_button.config(state=tk.NORMAL)
        
        # Show GIF buttons for algorithms with results
        for i, frame in enumerate(self.algorithm_frames):
            if i in self.path_histories:
                frame.show_gif_button(True)

    def generate_gif(self, algorithm_idx):
        """Generate a GIF animation for the specified algorithm."""
        if algorithm_idx not in self.path_histories:
            return
            
        result = self.path_histories[algorithm_idx]
        algo_name = result["name"]
        history = result["history"]
        
        # Disable the GIF button during generation
        self.algorithm_frames[algorithm_idx].gif_button.config(state=tk.DISABLED)
        self.status_label.config(text=f"Status: Membuat GIF untuk {algo_name}...")
        
        def gif_creation_task():
            create_animation_gif(self.cities_x, self.cities_y, history, algo_name)
            self.root.after(0, self.on_gif_creation_done, algorithm_idx, algo_name)

        threading.Thread(target=gif_creation_task, daemon=True).start()

    def on_gif_creation_done(self, algorithm_idx, algo_name):
        """Called when GIF creation is complete."""
        self.status_label.config(text=f"Status: Selesai! GIF untuk {algo_name} telah dibuat.")
        self.algorithm_frames[algorithm_idx].gif_button.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = TspGuiApp(root)
    root.mainloop()