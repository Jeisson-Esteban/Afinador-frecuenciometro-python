# -*- coding: utf-8 -*-
import tkinter as tk
import numpy as np
import pyaudio as pa

class TunerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Afinador Universal")
        self.root.geometry("350x550")
        self.root.resizable(False, False)
        
        # --- Configuración del stream de audio ---
        # Tamaño del buffer de audio.
        self.CHUNK = 8192
        # Tasa de muestreo.
        self.RATE = 44100
        # Inicializa la interfaz de PyAudio.
        self.p = pa.PyAudio()
        self.stream = None
        
        # --- Variables para el tema de la interfaz ---
        # Colores para el tema oscuro.
        self.dark_theme_colors = {
            "bg": "#2c2c2c",
            "fg": "#ffffff",
            "canvas_bg": "#3c3c3c",
            "canvas_line": "#666666",
            "needle": "#ffffff"
        }
        # Colores para el tema claro.
        self.light_theme_colors = {
            "bg": "#f0f0f0",
            "fg": "#000000",
            "canvas_bg": "#ffffff",
            "canvas_line": "gray",
            "needle": "black"
        }
        self.current_theme = self.dark_theme_colors # Tema por defecto

        # Configura y lanza la interfaz de usuario.
        self.setup_ui()
        self.apply_theme()
        # Inicia el bucle de actualización del afinador.
        self.update_tuner()
        
    def get_audio_devices(self):
        """Obtiene la lista de dispositivos de entrada de audio."""
        info = self.p.get_host_api_info_by_index(0)
        num_devices = info.get('deviceCount')
        devices = []
        for i in range(0, num_devices):
            if (self.p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
                devices.append(self.p.get_device_info_by_host_api_device_index(0, i))
        return devices

    def start_stream_with_device(self, device_index):
        """Inicia el stream de audio con el dispositivo seleccionado."""
        # Cierra el stream de audio si ya está activo para evitar errores.
        if self.stream:
            if self.stream.is_active():
                self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        
        try:
            self.stream = self.p.open(
                format=pa.paInt16,
                channels=1,
                rate=self.RATE,
                input=True,
                frames_per_buffer=self.CHUNK,
                input_device_index=device_index
            )
            # Muestra un mensaje de éxito en la interfaz.
            self.note_label.config(text="Detectando...", fg=self.current_theme["fg"])
            self.freq_var.set("0 Hz")
        except Exception as e:
            # Maneja errores si no se puede iniciar el micrófono.
            self.note_label.config(text="Error de Micrófono", fg="red")
            self.freq_var.set(f"Error: {e}")
            print(f"Error al iniciar el stream de audio: {e}")

    def setup_ui(self):
        """Configura todos los widgets de la interfaz de usuario."""
        self.note_var = tk.StringVar(value="--")
        self.freq_var = tk.StringVar(value="0 Hz")

        # Botón para cambiar de tema.
        self.theme_button = tk.Button(self.root, text="Cambiar Tema", command=self.toggle_theme)
        self.theme_button.pack(pady=5)

        tk.Label(self.root, text="Nota detectada:", font=("Arial", 14)).pack(pady=10)
        
        # Etiqueta para mostrar la nota detectada.
        self.note_label = tk.Label(self.root, textvariable=self.note_var, font=("Arial", 32, "bold"))
        self.note_label.pack()

        # Etiqueta para mostrar la frecuencia en Hz.
        tk.Label(self.root, textvariable=self.freq_var, font=("Arial", 12)).pack(pady=5)
        
        # --- Medidor de afinación visual (aguja) ---
        self.canvas = tk.Canvas(self.root, width=280, height=50)
        self.canvas.pack(pady=20)
        
        self.bar_bg = self.canvas.create_rectangle(20, 10, 260, 40, outline="gray", width=2)
        self.center_line = self.canvas.create_line(140, 10, 140, 40, fill="green", width=3)
        self.canvas.create_text(20, 45, text="<--", font=("Arial", 10))
        self.canvas.create_text(260, 45, text="-->", font=("Arial", 10))
        
        # Aguja del afinador que se moverá según la afinación.
        self.needle = self.canvas.create_polygon(140, 15, 135, 35, 145, 35, fill="black", outline="black")
        
        # --- Selector de micrófono ---
        tk.Label(self.root, text="Seleccionar Micrófono:", font=("Arial", 10)).pack(pady=(10, 0))
        self.devices = self.get_audio_devices()
        self.device_names = [d['name'] for d in self.devices]
        self.device_var = tk.StringVar(self.root)
        
        if self.device_names:
            self.device_var.set(self.device_names[0])
            self.start_stream_with_device(self.devices[0]['index'])
        else:
            self.note_label.config(text="No hay Micrófonos", fg="red")

        self.device_menu = tk.OptionMenu(self.root, self.device_var, *self.device_names)
        self.device_menu.pack()
        
        tk.Button(self.root, text="Usar este micrófono", command=self.on_device_select).pack(pady=5)

        # --- Frecuenciómetro (Gráfico de la onda) ---
        tk.Label(self.root, text="Frecuenciómetro:", font=("Arial", 12)).pack(pady=(20, 5))
        self.freq_canvas = tk.Canvas(self.root, width=320, height=120)
        self.freq_canvas.pack()
        self.freq_canvas.create_line(0, 60, 320, 60, fill="gray")

    def toggle_theme(self):
        """Cambia entre el tema claro y oscuro."""
        if self.current_theme["bg"] == self.dark_theme_colors["bg"]:
            self.current_theme = self.light_theme_colors
        else:
            self.current_theme = self.dark_theme_colors
        self.apply_theme()

    def apply_theme(self):
        """Aplica los colores del tema actual a los widgets."""
        self.root.config(bg=self.current_theme["bg"])
        
        for widget in [self.note_label, self.freq_var, self.freq_canvas, self.device_menu, self.theme_button]:
            try:
                widget.config(bg=self.current_theme["bg"], fg=self.current_theme["fg"])
            except:
                pass

        self.canvas.config(bg=self.current_theme["canvas_bg"])
        self.freq_canvas.config(bg=self.current_theme["canvas_bg"])
        self.canvas.itemconfig(self.bar_bg, outline=self.current_theme["canvas_line"])
        self.canvas.itemconfig(self.needle, fill=self.current_theme["needle"], outline=self.current_theme["needle"])

    def on_device_select(self):
        """Callback para cuando el usuario selecciona un micrófono."""
        selected_device_name = self.device_var.get()
        selected_device = next((d for d in self.devices if d['name'] == selected_device_name), None)
        if selected_device:
            self.start_stream_with_device(selected_device['index'])
        
    def update_tuner(self):
        """Lee el audio, detecta la frecuencia y actualiza la interfaz."""
        # Se detiene si el stream no está activo.
        if not self.stream or not self.stream.is_active():
            self.root.after(100, self.update_tuner)
            return
        
        try:
            # Lee los datos del buffer de audio.
            data_bytes = self.stream.read(self.CHUNK, exception_on_overflow=False)
            data = np.frombuffer(data_bytes, dtype=np.int16)
            
            # Dibuja la onda en el frecuenciómetro.
            self.draw_freq_graph(data)
            
            # Detecta la frecuencia principal del audio.
            freq = self.detect_pitch_autocorr(data, self.RATE)
            
            # Procesa la frecuencia si es válida.
            if 50 < freq < 2000:
                # Convierte la frecuencia a una nota musical y su desviación en cents.
                note, cents = self.freq_to_note_with_cents(freq)
                self.note_var.set(note)
                self.freq_var.set(f"{freq:.1f} Hz")
                
                # Mueve la aguja del afinador según la desviación en cents.
                # 140 es el centro del canvas. Cada cent es un 2.4 de desplazamiento.
                needle_pos_x = 140 + (cents * 2.4)
                # Limita el movimiento de la aguja dentro de los bordes.
                needle_pos_x = max(min(needle_pos_x, 255), 25)
                
                # Actualiza la posición de la aguja.
                self.canvas.coords(self.needle, needle_pos_x, 15, needle_pos_x - 5, 35, needle_pos_x + 5, 35)

                # Cambia el color de la aguja y la nota según la precisión.
                if -5 < cents < 5:
                    self.note_label.config(fg="green")
                    self.canvas.itemconfig(self.needle, fill="green", outline="green")
                elif -15 < cents < 15:
                    self.note_label.config(fg="#ffcc00") # Amarillo
                    self.canvas.itemconfig(self.needle, fill="#ffcc00", outline="#ffcc00")
                else:
                    self.note_label.config(fg="#ff3b30") # Rojo
                    self.canvas.itemconfig(self.needle, fill="#ff3b30", outline="#ff3b30")

            else:
                # Si la frecuencia no es válida, resetea la interfaz.
                self.note_var.set("--")
                self.freq_var.set("0 Hz")
                self.note_label.config(fg=self.current_theme["fg"])
                self.canvas.coords(self.needle, 140, 15, 135, 35, 145, 35)
                self.canvas.itemconfig(self.needle, fill=self.current_theme["needle"], outline=self.current_theme["needle"])
                
        except IOError:
            pass

        # Llama a la función de nuevo en 100ms.
        self.root.after(100, self.update_tuner)

    def draw_freq_graph(self, data):
        """Dibuja el gráfico de la onda de audio en el canvas."""
        self.freq_canvas.delete("all")
        
        points = []
        x_increment = 320 / len(data)
        for i, sample in enumerate(data):
            # Normaliza la muestra de audio y la mapea al rango del canvas.
            y = 60 - (sample / 32768.0) * 50
            points.append(i * x_increment)
            points.append(y)
            
        if len(points) > 1:
            self.freq_canvas.create_line(points, fill="blue", width=2)


    def detect_pitch_autocorr(self, data, rate):
        """Detecta la frecuencia usando el método de autocorrelación."""
        if data.size == 0:
            return 0
        
        # Elimina el componente DC del audio.
        data = data - np.mean(data)
        # Calcula la autocorrelación de la señal.
        corr = np.correlate(data, data, mode="full")
        corr = corr[len(corr)//2:]

        # Encuentra el primer punto donde la pendiente es positiva (primer pico después del 0).
        d = np.diff(corr)
        if np.all(d <= 0):
            return 0
        start = np.nonzero(d > 0)[0][0]

        # Encuentra el pico principal de la autocorrelación.
        peak = np.argmax(corr[start:]) + start
        if peak == 0:
            return 0
        # La frecuencia es la tasa de muestreo dividida por la posición del pico.
        return rate / peak

    def freq_to_note_with_cents(self, freq):
        """Convierte una frecuencia en una nota y su desviación en cents."""
        A4 = 440.0
        notes = ["Do", "Do#", "Re", "Re#", "Mi", "Fa", "Fa#", "Sol", "Sol#", "La", "La#", "Si"]
        if freq <= 0:
            return "--", 0
        
        # Fórmula para convertir frecuencia a número MIDI.
        n_midi = 12 * np.log2(freq / A4) + 69
        # Redondea al número MIDI entero más cercano.
        note_midi = int(round(n_midi))
        # Calcula la frecuencia ideal para esa nota MIDI.
        note_freq = A4 * 2**((note_midi - 69) / 12)
        # Calcula la desviación en cents respecto a la frecuencia ideal.
        cents = 1200 * np.log2(freq / note_freq)
        
        # Obtiene el nombre de la nota y la octava.
        note_name = notes[note_midi % 12]
        octave = (note_midi // 12) - 1
        
        return f"{note_name}{octave}", int(cents)

    def on_close(self):
        """Cierra el stream de audio y la aplicación al salir."""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.p.terminate()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TunerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
