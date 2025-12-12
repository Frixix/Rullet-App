import re
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os

def extraer_numeros(archivo_entrada, archivo_salida):
    with open(archivo_entrada, 'r', encoding='utf-8') as f:
        contenido = f.read()

    numeros = re.findall(r'\d+', contenido)
    numeros_formateados = ', '.join(numeros) + ','

    with open(archivo_salida, 'w', encoding='utf-8') as f:
        f.write(numeros_formateados)

def seleccionar_archivo():
    archivo = filedialog.askopenfilename(
        title="Seleccionar archivo de entrada",
        filetypes=[("Archivos de texto", "*.txt")]
    )
    if archivo:
        # Preguntar el nombre del archivo de salida
        nombre_salida = simpledialog.askstring(
            "Nombre del archivo de salida",
            "¿Cómo quieres llamar al archivo de salida? (Sin extensión)"
        )

        if nombre_salida:
            carpeta = os.path.dirname(archivo)
            archivo_salida = os.path.join(carpeta, nombre_salida + '.txt')

            try:
                extraer_numeros(archivo, archivo_salida)
                messagebox.showinfo("Éxito", f"Archivo creado: {archivo_salida}")
            except Exception as e:
                messagebox.showerror("Error", f"Ocurrió un error: {e}")
        else:
            messagebox.showwarning("Aviso", "No escribiste un nombre para el archivo de salida.")

def crear_ventana():
    ventana = tk.Tk()
    ventana.title("Extractor de Números")
    ventana.geometry("300x150")

    etiqueta = tk.Label(ventana, text="Selecciona tu archivo .txt", font=("Arial", 12))
    etiqueta.pack(pady=20)

    boton = tk.Button(ventana, text="Seleccionar Archivo", command=seleccionar_archivo, font=("Arial", 10))
    boton.pack()

    ventana.mainloop()

if __name__ == "__main__":
    crear_ventana()
