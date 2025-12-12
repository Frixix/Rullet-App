# Código completo con la predicción basada en los últimos 5 números

# Diccionario para asociar números con colores
ruleta_colores = {
    0: "verde", 1: "rojo", 2: "negro", 3: "rojo", 4: "negro", 5: "rojo", 
    6: "negro", 7: "rojo", 8: "negro", 9: "rojo", 10: "negro", 11: "rojo", 
    12: "negro", 13: "rojo", 14: "negro", 15: "rojo", 16: "negro", 17: "rojo", 
    18: "negro", 19: "rojo", 20: "negro", 21: "rojo", 22: "negro", 23: "rojo", 
    24: "negro", 25: "rojo", 26: "negro", 27: "rojo", 28: "negro", 29: "rojo", 
    30: "negro", 31: "rojo", 32: "negro", 33: "rojo", 34: "negro", 35: "rojo", 
    36: "negro"
}

# Ejemplo de patrones (estos pueden ser ajustados a tus necesidades)
patron_colores = {
    1: ["rojo", "negro", "rojo", "negro", "rojo"],
    2: ["negro", "rojo", "negro", "rojo", "negro"],
    3: ["rojo", "rojo", "rojo", "rojo", "rojo"],
    4: ["negro", "negro", "negro", "negro", "negro"]
}

# Lista para guardar los números ingresados
historial_numeros = []

# Función para analizar el patrón de colores
def analizar_patron(numero):
    # Devuelve el color correspondiente al número
    return ruleta_colores.get(numero, "desconocido")

# Guardar en un archivo el número, color y el resultado
def guardar_en_archivo(numero, color, resultado):
    with open("historial_pay_impar.txt", "a") as archivo:
        archivo.write(f"{numero}, {color}, {resultado}\n")

# Bucle para ingresar números sin regresar al menú
while True:
    try:
        numero = int(input("Ingresa el número (0-36) o escribe -1 para salir: "))
        
        if numero == -1:
            print("Hasta luego!")
            break

        if 0 <= numero <= 36:
            historial_numeros.append(numero)
            color = ruleta_colores[numero]
            resultado = analizar_patron(numero)
            guardar_en_archivo(numero, color, resultado)
            print(f"Número ingresado: {numero}, Color: {color}, Resultado: {resultado}")

            # 🔮 Predicción basada en los últimos 5 números
            if len(historial_numeros) >= 5:
                ultimos_cinco = historial_numeros[-5:]
                colores_ultimos = [ruleta_colores.get(n, "desconocido") for n in ultimos_cinco]

                secuencia_ABCD = colores_ultimos[:4]
                etapa_real_E = colores_ultimos[4]

                predicciones = []
                for num, patron in patron_colores.items():
                    if patron[:4] == secuencia_ABCD:
                        predicciones.append((num, patron[4]))

                if predicciones:
                    print("🔮 Posibles predicciones para la etapa E (quinto color esperado):")
                    for num, color_predicho in predicciones:
                        print(f"   Posible número: {num}, Color esperado: {color_predicho}")
                    print(f"🎯 Color real ingresado (etapa E actual): {etapa_real_E}")
                else:
                    print("🔮 No se encontraron coincidencias con la secuencia ABCD más reciente.")
        else:
            print("⚠ Número fuera de rango. Debe estar entre 0 y 36.")
    except ValueError:
        print("⚠ Entrada no válida. Debes ingresar un número entero.")
