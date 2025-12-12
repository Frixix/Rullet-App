import tkinter as tk 
from tkinter import ttk 

#clase principal 

class app: 
    def _init_(self,root):
        self.root = root 
        self.root.title("simulador de apuestas")
        self.root.geometry("400x300")
        self.mostrar_ventana_bienvenida()

    def mostrar_ventana_bienvenida(self):
        self.mostrar_ventana_bienvenida = VentanaBienvenida(self.root, self.mostrar_menu_principal)

    def mostrar_menu_principal(self):
        