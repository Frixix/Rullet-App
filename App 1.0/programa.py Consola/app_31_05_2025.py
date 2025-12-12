import tkinter as tk
from ttkbootstrap import Style
from ttkbootstrap.constants import *

# Crear ventana principal
ventana = tk.Tk()
ventana.title("🎰 Predicción Ruleta")
ventana.geometry("600x400")
ventana.resizable(False, False)

# Aplicar un estilo moderno
style = Style(theme="darkly")  # Puedes cambiar por otros como 'flatly', 'cyborg', 'superhero'

# Título principal
titulo = tk.Label(ventana, text="Predicción de Ruleta 🎲", font=("Helvetica", 20, "bold"), fg="#ffd700", bg="#1e1e1e")
titulo.pack(pady=20)

# Botón de configuración de entorno
from ttkbootstrap.widgets import Button

btn_configurar = Button(ventana, text="Configurar Entorno", bootstyle=SUCCESS, width=25)
btn_configurar.pack(pady=10)

# Botón para ingresar número
btn_ingresar = Button(ventana, text="Ingresar Número", bootstyle=PRIMARY, width=25)
btn_ingresar.pack(pady=10)

# Botón para ver estadísticas
btn_estadisticas = Button(ventana, text="Ver Estadísticas", bootstyle=WARNING, width=25)
btn_estadisticas.pack(pady=10)

# Botón de salir
btn_salir = Button(ventana, text="Salir", bootstyle=DANGER, width=25, command=ventana.destroy)
btn_salir.pack(pady=20)

# Fondo oscuro general
ventana.configure(bg="#1e1e1e")

ventana.mainloop()
