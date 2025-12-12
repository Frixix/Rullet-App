import tkinter as tk
from tkinter import ttk
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Colores de la ruleta europea
rojos = {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}
negros = {2,4,6,8,10,11,13,15,17,20,22,24,26,28,29,31,33,35}
verde = {0}

class RuletaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Registro de Números de Ruleta")
        self.numeros = []

        self.setup_ui()

    def setup_ui(self):
        self.label_historial = tk.Label(self.root, text="Historial de Números:")
        self.label_historial.pack()

        self.lista_resultados = tk.Listbox(self.root, height=5, width=50)
        self.lista_resultados.pack()

        self.boton_deshacer = tk.Button(self.root, text="Deshacer último número", command=self.deshacer_numero, bg="#f87171")
        self.boton_deshacer.pack(pady=5)

        # Cuadrícula de botones del 0 al 36
        self.frame_botones = tk.Frame(self.root)
        self.frame_botones.pack(pady=10)

        for i in range(0, 37):
            color = self.obtener_color(i)
            btn = tk.Button(self.frame_botones, text=str(i), width=4, height=2,
                            bg=color, fg='white' if i != 0 else 'black',
                            command=lambda num=i: self.agregar_numero(num))
            row = i // 6
            col = i % 6
            btn.grid(row=row, column=col, padx=3, pady=3)

        # Área de gráficas
        self.fig, self.ax = plt.subplots(figsize=(4, 3))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack()

    def obtener_color(self, numero):
        if numero in rojos:
            return "#ef4444"  # rojo
        elif numero in negros:
            return "#1e293b"  # negro
        else:
            return "#22c55e"  # verde (0)

    def agregar_numero(self, numero):
        self.numeros.append(numero)
        self.lista_resultados.insert(tk.END, f"Número: {numero}")
        self.lista_resultados.yview_moveto(1.0)  # Scroll automático
        self.actualizar_grafica()

    def deshacer_numero(self):
        if self.numeros:
            self.numeros.pop()
            self.lista_resultados.delete(tk.END)
            self.actualizar_grafica()

    def actualizar_grafica(self):
        self.ax.clear()
        conteo = Counter(self.numeros)
        if conteo:
            numeros = list(conteo.keys())
            frecuencias = list(conteo.values())
            colores = [self.obtener_color(n) for n in numeros]
            self.ax.bar(numeros, frecuencias, color=colores)
            self.ax.set_title("Frecuencia de Números")
            self.ax.set_xlabel("Número")
            self.ax.set_ylabel("Frecuencia")
        self.canvas.draw()

# Ejecutar la app
root = tk.Tk()
app = RuletaApp(root)
root.mainloop()
