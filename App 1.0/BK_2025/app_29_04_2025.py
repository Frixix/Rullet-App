import datetime
import random

print("Bienvenido a la app de predicción de ruleta 🎰")

def registrar_fecha_inicio():
    # Obtener la fecha actual
    fecha_inicio = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    # Guardar en el archivo historial_ruleta.txt
    try:
        with open("historial_ruleta.txt", "a", encoding="utf-8") as archivo:
            archivo.write(f"Fecha de inicio del juego: {fecha_inicio}\n")
    except Exception as e:
        print(f"⚠ Error al guardar la fecha de inicio: {e}")

# Llamar a la función al iniciar la app
registrar_fecha_inicio()

# Variables de configuración
tipo_ruleta = ""
tipo_juego = ""

def configurar_entorno():
    global tipo_ruleta, tipo_juego

    print("\nConfiguración inicial:")
    print("1. Tipo de ruleta:")
    print("   a) Física")
    print("   b) Virtual")
    eleccion_ruleta = input("   Elige (a/b): ").lower()
    if eleccion_ruleta == 'a':
        tipo_ruleta = "Física"
    elif eleccion_ruleta == 'b':
        tipo_ruleta = "Virtual"
    else:
        print("   Opción no válida. Se usará 'Física' por defecto.")
        tipo_ruleta = "Física"

    print("2. Tipo de oponente:")
    print("   a) Contra humanos")
    print("   b) Contra la máquina")
    eleccion_juego = input("   Elige (a/b): ").lower()
    if eleccion_juego == 'a':
        tipo_juego = "Contra humanos"
    elif eleccion_juego == 'b':
        tipo_juego = "Contra la máquina"
    else:
        print("   Opción no válida. Se usará 'Contra humanos' por defecto.")
        tipo_juego = "Contra humanos"

    print(f"\n🎮 Configuración aplicada: Ruleta {tipo_ruleta}, jugando {tipo_juego}")

ruleta_colores = {
    0: 'verde', 1: 'rojo', 2: 'negro',3:'rojo',4: 'negro', 
    5:'rojo', 6:'negro', 7:'rojo', 8:'negro', 9:'rojo', 10:'negro', 11:'negro',
    12:'rojo', 13:'negro', 14:'rojo', 15: 'negro', 16: 'rojo',
    17: 'negro', 18: 'rojo', 19:'rojo', 20:'negro', 21:'rojo', 22:'negro', 23:'rojo',
    24:'negro', 25: 'rojo', 26:'negro', 27:'rojo', 28: 'negro', 29:'negro',30:'rojo',
    31:'negro',32:'rojo', 33:'negro',34:'rojo',35:'negro',36:'rojo'   
}

# Diccionario de patrones personalizados por número 
patron_colores = {
    0: ["verde", "verde", "verde"],  # El 0 reinicia
    1: ["rojo", "rojo", "negro"],
    2: ["rojo", "rojo", "rojo"],
    3: ["rojo", "negro", "rojo"],
    4: ["negro", "negro", "negro"],
    5: ["rojo", "negro", "rojo"],
    6: ["negro", "negro", "negro"],
    7: ["rojo", "negro", "rojo"],
    8: ["negro", "negro", "rojo"],
    9: ["rojo", "negro", "rojo"],
    10: ["negro", "negro", "rojo"],
    11: ["negro", "negro", "rojo"],
    12: ["rojo", "rojo", "negro"],
    13: ["negro", "rojo", "negro"],
    14: ["rojo", "rojo", "negro"],
    15: ["negro", "rojo", "rojo"],
    16: ["rojo", "negro", "rojo"],
    17: ["negro", "rojo", "negro"],
    18: ["rojo", "negro", "rojo"],
    19: ["rojo", "negro", "rojo"],
    20: ["negro", "rojo", "rojo"],
    21: ["rojo", "rojo", "rojo"],
    22: ["negro", "rojo", "rojo"],
    23: ["rojo", "negro", "rojo"],
    24: ["negro", "rojo", "negro"],
    25: ["rojo", "negro", "rojo"],
    26: ["negro", "negro", "rojo"],
    27: ["rojo", "rojo", "negro"],
    28: ["negro", "negro", "rojo"],
    29: ["negro", "negro", "rojo"],
    30: ["rojo", "negro", "rojo"],
    31: ["negro", "rojo", "rojo"],
    32: ["rojo", "negro", "rojo"],
    33: ["negro", "negro", "rojo"],
    34: ["rojo", "rojo", "rojo"],
    35: ["negro", "negro", "negro"],
    36: ["rojo", "rojo", "rojo"]
}

# ------------------------ FUNCIONES ------------------------
historial_numeros=[ ]
def mostrar_menu():
    print("\n--- MENÚ RULETA ---")
    print("1. Ingresar número de ruleta")
    print("2. Cargar números desde archivo")
    print("3. Ver estadísticas de colores")
    print("4. Ver top 15 números más frecuentes")
    print("5. Ver configuración actual")
    print("6. Simulación desde archivo ➡️ nuevo archivo")
    print("7. Salir")
    
#Funcion de estadistica
def contar_colores(historial):
    contador = {'rojo': 0, 'negro': 0, 'verde': 0}
    for numero in historial:
        color = ruleta_colores.get(numero, 'desconocido')
        if color in contador:
            contador[color] += 1
    return contador

#primeros 15 números 
from collections import Counter

def top_numeros(historial, top=15):
    frecuencia = Counter(historial)
    return frecuencia.most_common(top)

#guardar el archivo txt 
def guardar_en_archivo(numero, color, resultado_patron, archivo="historial_ruleta.txt"):
    try:
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(f"Número: {numero}, Color: {color}, Resultado patrón: {resultado_patron}\n")
    except Exception as e:
        print(f"⚠ Error al guardar en archivo: {e}")
        
def simulacion_archivo():
    nombre_entrada = input("Ingresa el nombre del archivo de entrada (ej. numeros_simulacion.txt): ")
    nombre_salida = input("Ingresa el nombre para el archivo de salida (ej. resultados_simulacion.txt): ")

    try:
        with open(nombre_entrada, 'r', encoding="utf-8") as archivo_in:
            contenido = archivo_in.read()

            numeros = [int(n.strip()) for n in contenido.replace('\n', ',').split(',') if n.strip().isdigit()]

            if not numeros:
                print("⚠ No se encontraron números válidos en el archivo.")
                return

            saldo = 0  # <-- Agregamos esta variable para llevar el saldo (+1 si gana, -1 si pierde)

            with open(nombre_salida, "w", encoding="utf-8") as archivo_out:
                for numero in numeros:
                    if 0 <= numero <= 36:
                        color = ruleta_colores.get(numero, "desconocido")
                        resultado_patron = analizar_patron(numero)

                       # Evaluar si acertó o falló para modificar saldo SOLO en la etapa E
                        if "Etapa E" in resultado_patron:
                            if "✅" in resultado_patron:
                                saldo += 1
                            elif "incorrecto" in resultado_patron or "reinicia" in resultado_patron:
                                saldo -= 1

                        linea = f"Número: {numero}, Color: {color}, Resultado patrón: {resultado_patron}, Saldo actual: {saldo}\n"
                        archivo_out.write(linea)

            print(f"✅ Simulación completada. {len(numeros)} números procesados y guardados en '{nombre_salida}'.")

    except FileNotFoundError:
        print("⚠ Archivo de entrada no encontrado.")
    except Exception as e:
        print(f"⚠ Ocurrió un error: {e}")

# Variables de control del patrón
patron_activo = False
patron_actual = []  # Lista con los 3 colores a verificar (C, D, E)
etapa_actual = 0    # 0 = C, 1 = D, 2 = E

def analizar_patron(numero):
    global patron_activo, patron_actual, etapa_actual

    if numero == 0:
        patron_activo = False
        patron_actual = []
        etapa_actual = 0
        return "Cayó 0. El patrón se reinicia automáticamente."

    color_real = ruleta_colores[numero]

    if not patron_activo:
        # Activamos el patrón del número ingresado
        patron_actual = patron_colores[numero]
        patron_activo = True
        etapa_actual = 0
        color_esperado = patron_actual[etapa_actual]
        if color_real == color_esperado:
            etapa_actual += 1
            return f"Patrón activado con número {numero}. Acierto en etapa C. Esperando etapa D..."
        else:
            patron_activo = False
            return f"Patrón activado con número {numero}. Pero color incorrecto en etapa C. Se reinicia."

    else:
        if etapa_actual >= 3:
            patron_activo = False
            etapa_actual = 0
            return "El patrón ya había finalizado. Se reinicia."

        color_esperado = patron_actual[etapa_actual]
        if color_real == color_esperado:
            etapa_actual += 1
            if etapa_actual == 3:
                patron_activo = False
                etapa_actual = 0
                return f"✅ Acierto en etapa E. ¡Patrón completo exitoso! Se reinicia desde C."
            else:
                proximo_color = patron_actual[etapa_actual]
                etapa_letra = chr(67 + etapa_actual)
                return f"✅ Acierto en etapa {chr(67 + etapa_actual - 1)}. Próximo color esperado: {proximo_color} (etapa {etapa_letra})"
        else:
            etapa_fallida = etapa_actual  # Guardamos antes de reiniciar
            patron_activo = False
            etapa_actual = 0
            etapa_letra = chr(67 + etapa_fallida)
            mensaje = f"❌ Fallo en etapa {etapa_letra}. Color esperado: {color_esperado}. Salió: {color_real}. Se reinicia."
            if etapa_letra == 'E':
                mensaje += " [fallo_etapa_E]"
            return mensaje

# Logica de programación 

# Configuración inicial de entorno de juego
configurar_entorno()

# 🔢 Configuración de Martingala
usar_martingala = input("¿Deseas usar simulación martingala durante esta sesión? (s/n): ").lower() == 's'

modo_martingala = 1  # Por defecto modo 1 (conteo +1 / -1)
valor_apuesta_base = 1000
apuesta_actual = valor_apuesta_base
saldo_martingala = 0
nivel_martingala = 0
niveles = [500, 1000, 2000, 4000, 8000, 16000]

if usar_martingala:
    print("\nSelecciona el tipo de simulación:")
    print("1. Conteo básico de ganancias y pérdidas (+1 / -1)")
    print("2. Martingala escalonada (500 → 1000 → ... → 16000)")
    eleccion_modo = input("Elige (1/2): ").strip()
    if eleccion_modo == "2":
        modo_martingala = 2
        try:
            base = int(input("Ingresa el valor base de la martingala (ej. 500): "))
            niveles = [base * (2 ** i) for i in range(6)]
        except:
            print("⚠ Valor inválido. Se usará escalado por defecto (500 → 16000)")
    else:
        try:
            valor_apuesta_base = int(input("Ingresa el valor base de la apuesta: "))
            apuesta_actual = valor_apuesta_base
        except:
            print("⚠ Valor inválido. Se usará 1000.")

while True:
    mostrar_menu()
    
    opcion = input("Elige una opción: ")
    
    if opcion == '1':
        while True:
            entrada = input("Ingresa el número que salió (0-36), o escribe 'salir' para volver al menú: ")
            if entrada.lower() == 'salir':
                break
            if entrada.isdigit():
                numero = int(entrada)
                if 0 <= numero <= 36:
                    historial_numeros.append(numero)
                    color = ruleta_colores[numero]
                    print(f"Número {numero} ({color}) agregado.")
                    resultado_patron = analizar_patron(numero)
                    print("▶", resultado_patron)
                    guardar_en_archivo(numero, color, resultado_patron)

                    if usar_martingala:
                        print(f"💰 Apuesta actual: ${apuesta_actual}")

                        if "etapa E" in resultado_patron:
                            if "Acierto en etapa E" in resultado_patron:
                                print("🎯 Ganó la máquina (acierto en etapa E)")
                                if modo_martingala == 1:
                                    saldo_martingala += 1
                                else:
                                    saldo_martingala += apuesta_actual
                                    nivel_martingala = 0
                                    apuesta_actual = niveles[nivel_martingala]
                            elif "Fallo en etapa E" in resultado_patron or "fallo en etapa E" in resultado_patron or "color incorrecto en etapa E" in resultado_patron:
                                print("⚠  (fallo en etapa E)")
                                if modo_martingala == 1:
                                    saldo_martingala -= 1
                                else:
                                    saldo_martingala -= apuesta_actual
                                    nivel_martingala += 1
                                    if nivel_martingala >= len(niveles):
                                        print("⚠ Último lanzamiento. CON PRECAUCIÓN: $16000")
                                        apuesta_actual = niveles[-1]
                                        nivel_martingala = len(niveles) - 1
                                    else:
                                        apuesta_actual = niveles[nivel_martingala]

                            print(f"📊 Saldo actual de la simulación: {saldo_martingala}")
                            if modo_martingala == 2:
                                print(f"🎯 Próxima apuesta sugerida: ${apuesta_actual}")
                        else:
                            print("ℹ️ No se aplica martingala (solo válida en etapa E)")

    elif opcion == '2':
        nombre_archivo = input("Ingresa el nombre del archivo (ej. numeros_ruleta.txt): ")
        try:
            with open(nombre_archivo, 'r') as archivo:
                contenido = archivo.read()
                numeros = [int(n.strip()) for n in contenido.replace('\n', ',').split(',') if n.strip().isdigit()]
                for numero in numeros:
                    if 0 <= numero <= 36:
                        historial_numeros.append(numero)
                print(f"{len(numeros)} números cargados correctamente.")
        except FileNotFoundError:
            print("Archivo no encontrado. Asegúrate de que esté en la misma carpeta que este programa.")
        except Exception as e:
            print(f"Ocurrió un error: {e}")
            
    elif opcion == '3':
        colores = contar_colores(historial_numeros)
        print("Estadísticas de colores:")
        for color, cantidad in colores.items():
            print(f"{color.capitalize()}: {cantidad}")

    elif opcion == '4':
        top = top_numeros(historial_numeros)
        print("Top 15 números más frecuentes:")
        for numero, veces in top:
            print(f"Número {numero}: {veces} veces")
            
    elif opcion == '5':
        print("\n🛠️ Configuración actual:")
        print(f"Tipo de ruleta: {tipo_ruleta}")
        print(f"Tipo de juego: {tipo_juego}")
    
    elif opcion == '6':
        simulacion_archivo()
        if usar_martingala:
                        print(f"💰 Apuesta actual: ${apuesta_actual}")

                        if "etapa E" in resultado_patron:
                            if "Acierto en etapa E" in resultado_patron:
                                print("🎯 Ganó la máquina (acierto en etapa E)")
                                if modo_martingala == 1:
                                    saldo_martingala += 1
                                else:
                                    saldo_martingala += apuesta_actual
                                    nivel_martingala = 0
                                    apuesta_actual = niveles[nivel_martingala]
                            elif "Fallo en etapa E" in resultado_patron or "fallo en etapa E" in resultado_patron or "color incorrecto en etapa E" in resultado_patron:
                                print("⚠  (fallo en etapa E)")
                                if modo_martingala == 1:
                                    saldo_martingala -= 1
                                else:
                                    saldo_martingala -= apuesta_actual
                                    nivel_martingala += 1
                                    if nivel_martingala >= len(niveles):
                                        print("⚠ Último lanzamiento. CON PRECAUCIÓN: $16000")
                                        apuesta_actual = niveles[-1]
                                        nivel_martingala = len(niveles) - 1
                                    else:
                                        apuesta_actual = niveles[nivel_martingala]

                            print(f"📊 Saldo actual de la simulación: {saldo_martingala}")
                            if modo_martingala == 2:
                                print(f"🎯 Próxima apuesta sugerida: ${apuesta_actual}")
                        else:
                            print("ℹ️ No se aplica martingala (solo válida en etapa E)")
    elif opcion == '7':
        print("Saliendo del programa. ¡Hasta pronto!")
        break
    else:
        print("Opción no válida.")