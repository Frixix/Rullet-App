# ------------------------ IMPORTACIONES ------------------------
import datetime
import random
from collections import Counter

# ------------------------ CONFIGURACIÓN INICIAL ------------------------
print("Bienvenido a la app de predicción de ruleta 🎰")

def registrar_fecha_inicio():
    fecha_inicio = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    try:
        with open("historial_ruleta.txt", "a", encoding="utf-8") as archivo:
            archivo.write(f"Fecha de inicio del juego: {fecha_inicio}\n")
    except Exception as e:
        print(f"⚠ Error al guardar la fecha de inicio: {e}")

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

# ------------------------ DATOS Y ESTRUCTURAS ------------------------
ruleta_colores = {
    0: 'verde', 1: 'rojo', 2: 'negro', 3:'rojo', 4: 'negro', 
    5:'rojo', 6:'negro', 7:'rojo', 8:'negro', 9:'rojo', 10:'negro', 11:'negro',
    12:'rojo', 13:'negro', 14:'rojo', 15: 'negro', 16: 'rojo',
    17: 'negro', 18: 'rojo', 19:'rojo', 20:'negro', 21:'rojo', 22:'negro', 23:'rojo',
    24:'negro', 25: 'rojo', 26:'negro', 27:'rojo', 28: 'negro', 29:'negro', 30:'rojo',
    31:'negro', 32:'rojo', 33:'negro', 34:'rojo', 35:'negro', 36:'rojo'   
}

# Patrones de colores para predicción (para opción 7 y opción 1)
patron_colores = {
    1: ["rojo", "negro", "rojo", "negro", "rojo"],
    2: ["negro", "rojo", "negro", "rojo", "negro"],
    3: ["rojo", "rojo", "rojo", "rojo", "rojo"],
    4: ["negro", "negro", "negro", "negro", "negro"],
    5: ["rojo", "negro", "rojo", "rojo", "negro"],
    6: ["negro", "rojo", "negro", "negro", "rojo"],
    7: ["verde", "rojo", "negro", "rojo", "verde"]
}

# Patrones de paridad para predicción (para opción 8 y predicción en opción 1)
patron_paridad = {
    1: ["par", "impar", "par", "impar", "par"],
    2: ["impar", "par", "impar", "par", "impar"],
    3: ["par", "par", "par", "par", "par"],
    4: ["impar", "impar", "impar", "impar", "impar"],
    5: ["par", "impar", "par", "par", "impar"],
    6: ["impar", "par", "impar", "impar", "par"],
    7: ["par", "par", "impar", "par", "impar"]
}

# ------------------------ FUNCIONES ------------------------
historial_numeros = []

def mostrar_menu():
    print("\n--- MENÚ RULETA ---")
    print("1. Ingresar número de ruleta")
    print("2. Cargar números desde archivo")
    print("3. Ver estadísticas de colores")
    print("4. Ver top 15 números más frecuentes")
    print("5. Ver configuración actual")
    print("6. Simulación desde archivo ➡️ nuevo archivo")
    print("7. Predicción de los últimos 5 números")
    print("8. Predicción de par/impar de los últimos 5 números")
    print("9. Salir")

# ------------------------ FUNCIONES DE UTILIDAD ------------------------
def contar_colores(historial):
    contador = {'rojo': 0, 'negro': 0, 'verde': 0}
    for numero in historial:
        color = ruleta_colores.get(numero, 'desconocido')
        if color in contador:
            contador[color] += 1
    return contador

def top_numeros(historial, top=15):
    frecuencia = Counter(historial)
    return frecuencia.most_common(top)

def guardar_en_archivo(numero, resultado, resultado_patron, prediccion_paridad="", cambio_saldo=0, archivo="historial_ruleta.txt"):
    try:
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(f"Número: {numero}, Resultado: {resultado}, Resultado patrón: {resultado_patron}, Predicción paridad: {prediccion_paridad}, Cambio saldo: {cambio_saldo}\n")
    except Exception as e:
        print(f"⚠ Error al guardar en archivo: {e}")

def predecir_paridad_etapa_E():
    if len(historial_numeros) < 5:
        conteo_paridad = {"par": 0, "impar": 0}
        for num in historial_numeros:
            paridad = "par" if num == 0 or num % 2 == 0 else "impar"
            conteo_paridad[paridad] += 1
        total = sum(conteo_paridad.values())
        if total == 0:
            return "⚠ No hay datos suficientes para predecir.", "par"
        paridad_mas_probable = max(conteo_paridad, key=conteo_paridad.get)
        probabilidad = (conteo_paridad[paridad_mas_probable] / total) * 100
        mensaje = f"🔮 Predicción de paridad para etapa E (basada en historial): {paridad_mas_probable} ({probabilidad:.1f}% de probabilidad)"
        return mensaje, paridad_mas_probable

    ultimos_cinco = historial_numeros[-5:]
    paridades_ultimos = ["par" if n == 0 or n % 2 == 0 else "impar" for n in ultimos_cinco]
    secuencia_ABCD = paridades_ultimos[:4]

    predicciones = []
    for num, patron in patron_paridad.items():
        if patron[:4] == secuencia_ABCD:
            predicciones.append((num, patron[4]))

    if predicciones:
        conteo_paridad = {"par": 0, "impar": 0}
        for _, paridad_predicha in predicciones:
            conteo_paridad[paridad_predicha] += 1
        total_predicciones = len(predicciones)
        paridad_mas_probable = max(conteo_paridad, key=conteo_paridad.get)
        probabilidad = (conteo_paridad[paridad_mas_probable] / total_predicciones) * 100
        mensaje = f"🔮 Predicción de paridad para etapa E: {paridad_mas_probable} ({probabilidad:.1f}% de probabilidad)"
        if total_predicciones > 1:
            mensaje += f"\n   Patrones encontrados: {', '.join(f'Patrón {num}' for num, _ in predicciones)}"
    else:
        conteo_paridad = {"par": 0, "impar": 0}
        for num in historial_numeros:
            paridad = "par" if num == 0 or num % 2 == 0 else "impar"
            conteo_paridad[paridad] += 1
        total = sum(conteo_paridad.values())
        paridad_mas_probable = max(conteo_paridad, key=conteo_paridad.get)
        probabilidad = (conteo_paridad[paridad_mas_probable] / total) * 100
        mensaje = f"🔮 Predicción de paridad para etapa E (basada en historial): {paridad_mas_probable} ({probabilidad:.1f}% de probabilidad)"

    return mensaje, paridad_mas_probable

def modo_prediccion_patrones():
    global historial_numeros, saldo_martingala, apuesta_actual, nivel_martingala

    print("\n🧠 Modo de predicción basado en patrones de los últimos 5 números.")
    print("Ingresa los números que van saliendo en la ruleta (0 a 36). Escribe -1 para salir.\n")

    while True:
        try:
            numero = int(input("Ingresa el número (0-36) o -1 para salir: "))
            if numero == -1:
                print("🔚 Saliendo del modo predicción.")
                break
            if 0 <= numero <= 36:
                historial_numeros.append(numero)
                color = ruleta_colores.get(numero, "desconocido")
                resultado_patron = f"Color ingresado: {color}"

                guardar_en_archivo(numero, color, resultado_patron)

                print(f"🎲 Número ingresado: {numero} | 🎨 Color: {color}")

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
                        print("\n🔮 Posibles predicciones para el 5.º color (Etapa E):")
                        for num, color_predicho in predicciones:
                            print(f"   🔢 Patrón {num}: Color esperado = {color_predicho}")
                        print(f"🎯 Color real ingresado (etapa E actual): {etapa_real_E}")

                        if usar_martingala:
                            print(f"💰 Apuesta actual: ${apuesta_actual}")
                            color_apostado = predicciones[0][1] if predicciones else None
                            if color_apostado and color_apostado == etapa_real_E:
                                print("🎯 Acierto en etapa E (predicción correcta)")
                                if modo_martingala == 1:
                                    saldo_martingala += 1
                                else:
                                    saldo_martingala += apuesta_actual
                                    nivel_martingala = 0
                                    apuesta_actual = niveles[nivel_martingala]
                            else:
                                print("⚠ Fallo en etapa E (predicción incorrecta)")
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
                        print("⚠ No se encontraron coincidencias con la secuencia ABCD más reciente.\n")
            else:
                print("⚠ Número fuera de rango. Debe estar entre 0 y 36.")
        except ValueError:
            print("⚠ Entrada no válida. Debes ingresar un número entero.")

def modo_prediccion_paridad():
    global historial_numeros, saldo_martingala, apuesta_actual, nivel_martingala

    print("\n🧠 Modo de predicción basado en par/impar de los últimos 5 números.")
    print("Ingresa los números que van saliendo en la ruleta (0 a 36). Escribe -1 para salir.\n")

    while True:
        try:
            numero = int(input("Ingresa el número (0-36) o -1 para salir: "))
            if numero == -1:
                print("🔚 Saliendo del modo predicción.")
                break
            if 0 <= numero <= 36:
                historial_numeros.append(numero)
                paridad = "par" if numero == 0 or numero % 2 == 0 else "impar"
                resultado_patron = f"Paridad ingresada: {paridad}"

                guardar_en_archivo(numero, paridad, resultado_patron)

                print(f"🎲 Número ingresado: {numero} | 🔢 Paridad: {paridad}")

                if len(historial_numeros) >= 5:
                    ultimos_cinco = historial_numeros[-5:]
                    paridades_ultimos = ["par" if n == 0 or n % 2 == 0 else "impar" for n in ultimos_cinco]

                    secuencia_ABCD = paridades_ultimos[:4]
                    etapa_real_E = paridades_ultimos[4]

                    predicciones = []
                    for num, patron in patron_paridad.items():
                        if patron[:4] == secuencia_ABCD:
                            predicciones.append((num, patron[4]))

                    if predicciones:
                        print("\n🔮 Posibles predicciones para la 5.ª paridad (Etapa E):")
                        for num, paridad_predicha in predicciones:
                            print(f"   🔢 Patrón {num}: Paridad esperada = {paridad_predicha}")
                        print(f"🎯 Paridad real ingresada (etapa E actual): {etapa_real_E}")

                        if usar_martingala:
                            print(f"💰 Apuesta actual: ${apuesta_actual}")
                            paridad_apostada = predicciones[0][1] if predicciones else None
                            if paridad_apostada and paridad_apostada == etapa_real_E:
                                print("🎯 Acierto en etapa E (predicción correcta)")
                                if modo_martingala == 1:
                                    saldo_martingala += 1
                                else:
                                    saldo_martingala += apuesta_actual
                                    nivel_martingala = 0
                                    apuesta_actual = niveles[nivel_martingala]
                            else:
                                print("⚠ Fallo en etapa E (predicción incorrecta)")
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
                        print("⚠ No se encontraron coincidencias con la secuencia ABCD más reciente.\n")
            else:
                print("⚠ Número fuera de rango. Debe estar entre 0 y 36.")
        except ValueError:
            print("⚠ Entrada no válida. Debes ingresar un número entero.")

# Variables de control del patrón (para opción 1)
patron_activo = False
patron_actual = []
etapa_actual = 0

def analizar_patron(numero):
    global patron_activo, patron_actual, etapa_actual

    if numero == 0:
        patron_activo = False
        patron_actual = []
        etapa_actual = 0
        return "Cayó 0. El patrón se reinicia automáticamente.", ""

    color_real = ruleta_colores[numero]

    if not patron_activo:
        patron_actual = patron_colores.get(numero, ["rojo", "negro", "rojo"])
        patron_activo = True
        etapa_actual = 0
        color_esperado = patron_actual[etapa_actual]
        if color_real == color_esperado:
            etapa_actual += 1
            return f"Patrón activado con número {numero}. Acierto en etapa C. Esperando etapa D...", ""
        else:
            patron_activo = False
            return f"Patrón activado con número {numero}. Pero color incorrecto en etapa C. Se reinicia.", ""

    else:
        if etapa_actual >= 3:
            patron_activo = False
            etapa_actual = 0
            return "El patrón ya había finalizado. Se reinicia.", ""

        color_esperado = patron_actual[etapa_actual]
        prediccion_paridad = ""
        if color_real == color_esperado:
            etapa_actual += 1
            if etapa_actual == 3:
                patron_activo = False
                etapa_actual = 0
                return f"✅ Acierto en etapa E. ¡Patrón completo exitoso! Se reinicia desde C.", ""
            else:
                proximo_color = patron_actual[etapa_actual]
                etapa_letra = chr(67 + etapa_actual)
                mensaje = f"✅ Acierto en etapa {chr(67 + etapa_actual - 1)}. Próximo color esperado: {proximo_color} (etapa {etapa_letra})"
                if etapa_letra == 'E':
                    prediccion_mensaje, prediccion_paridad = predecir_paridad_etapa_E()
                    mensaje += f"\n{prediccion_mensaje}"
                return mensaje, prediccion_paridad
        else:
            etapa_fallida = etapa_actual
            patron_activo = False
            etapa_actual = 0
            etapa_letra = chr(67 + etapa_fallida)
            mensaje = f"❌ Fallo en etapa {etapa_letra}. Color esperado: {color_esperado}. Salió: {color_real}. Se reinicia."
            if etapa_letra == 'E':
                mensaje += " [fallo_etapa_E]"
            return mensaje, ""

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

            saldo = 0

            with open(nombre_salida, "w", encoding="utf-8") as archivo_out:
                for numero in numeros:
                    if 0 <= numero <= 36:
                        color = ruleta_colores.get(numero, "desconocido")
                        resultado_patron, _ = analizar_patron(numero)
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

# Configuración inicial de entorno de juego
configurar_entorno()

# 🔢 Configuración de Martingala
usar_martingala = input("¿Deseas usar simulación martingala durante esta sesión? (s/n): ").lower() == 's'

modo_martingala = 1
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

# Bucle principal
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
                    paridad_real = "par" if numero == 0 or numero % 2 == 0 else "impar"
                    print(f"Número {numero} ({color}, {paridad_real}) agregado.")
                    resultado_patron, prediccion_paridad = analizar_patron(numero)
                    print("▶", resultado_patron)
                    
                    cambio_saldo = 0
                    if usar_martingala and "etapa E" in resultado_patron.lower():
                        print(f"💰 Apuesta actual: ${apuesta_actual}")
                        acierto_color = "Acierto en etapa E" in resultado_patron
                        acierto_paridad = prediccion_paridad == paridad_real if prediccion_paridad else False
                        
                        if acierto_color and acierto_paridad:
                            print("🎯 ¡Acierto en color y paridad! Ganaste.")
                            cambio_saldo = 1 if modo_martingala == 1 else apuesta_actual
                            saldo_martingala += cambio_saldo
                            nivel_martingala = 0
                            apuesta_actual = niveles[nivel_martingala]
                        elif acierto_color or acierto_paridad:
                            print("⚠ Acierto parcial (solo color o solo paridad). Sin cambio en saldo.")
                            cambio_saldo = 0
                        else:
                            print("❌ Fallo en color y paridad. Perdiste.")
                            cambio_saldo = -1 if modo_martingala == 1 else -apuesta_actual
                            saldo_martingala += cambio_saldo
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
                    
                    guardar_en_archivo(numero, f"{color}, {paridad_real}", resultado_patron, prediccion_paridad, cambio_saldo)
                else:
                    print("⚠ Número fuera de rango. Debe estar entre 0 y 36.")
            else:
                print("⚠ Entrada no válida. Debes ingresar un número entero.")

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

    elif opcion == '7':
        modo_prediccion_patrones()

    elif opcion == '8':
        modo_prediccion_paridad()

    elif opcion == '9':
        print("Saliendo del programa. ¡Hasta pronto!")
        break

    else:
        print("Opción no válida.")