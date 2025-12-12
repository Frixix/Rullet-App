"""
ruleta_predictor.py
Versión mejorada y modular de la App: Predicción Inteligente de la Ruleta

Instrucciones:
- Guarda este archivo como `ruleta_predictor.py`.
- Ejecuta con: python3 ruleta_predictor.py
- El programa funciona en consola y exporta historial a .txt (y opcionalmente a .csv).
- Está organizado en funciones y con docstrings para facilitar su extensión (GUI, Excel, IA).

Autor: Tú (adaptado/optimizado por el asistente)
Fecha: 2025
"""

from collections import Counter
from typing import List, Dict, Tuple, Optional
import os
import csv

# -----------------------
# Configuración por defecto
# -----------------------
HISTORIAL_TXT = "historial_ruleta.txt"
HISTORIAL_CSV = "historial_ruleta.csv"

# Mapeo número -> color (ruleta europea 0..36)
RULETA_COLORES: Dict[int, str] = {
    0: "verde",
    1: "rojo", 2: "negro", 3: "rojo", 4: "negro", 5: "rojo", 6: "negro",
    7: "rojo", 8: "negro", 9: "rojo", 10: "negro", 11: "negro", 12: "rojo",
    13: "negro", 14: "rojo", 15: "negro", 16: "rojo", 17: "negro", 18: "rojo",
    19: "rojo", 20: "negro", 21: "rojo", 22: "negro", 23: "rojo", 24: "negro",
    25: "rojo", 26: "negro", 27: "rojo", 28: "negro", 29: "negro", 30: "rojo",
    31: "negro", 32: "rojo", 33: "negro", 34: "rojo", 35: "negro", 36: "rojo"
}

# Diccionario de patrones por número (C, D, E)
# Puedes personalizar estos patrones; son el núcleo del análisis.
PATRON_COLORES: Dict[int, List[str]] = {
    0: ["verde", "verde", "verde"],
    1: ["rojo", "rojo", "negro"], 2: ["rojo", "rojo", "rojo"], 3: ["rojo", "negro", "rojo"],
    4: ["negro", "negro", "negro"], 5: ["rojo", "negro", "rojo"], 6: ["negro", "negro", "negro"],
    7: ["rojo", "negro", "rojo"], 8: ["negro", "negro", "rojo"], 9: ["rojo", "negro", "rojo"],
    10: ["negro", "negro", "rojo"], 11: ["negro", "negro", "rojo"], 12: ["rojo", "rojo", "negro"],
    13: ["negro", "rojo", "negro"], 14: ["rojo", "rojo", "negro"], 15: ["negro", "rojo", "rojo"],
    16: ["rojo", "negro", "rojo"], 17: ["negro", "rojo", "negro"], 18: ["rojo", "negro", "rojo"],
    19: ["rojo", "negro", "rojo"], 20: ["negro", "rojo", "rojo"], 21: ["rojo", "rojo", "rojo"],
    22: ["negro", "rojo", "rojo"], 23: ["rojo", "negro", "rojo"], 24: ["negro", "rojo", "negro"],
    25: ["rojo", "negro", "rojo"], 26: ["negro", "negro", "rojo"], 27: ["rojo", "rojo", "negro"],
    28: ["negro", "negro", "rojo"], 29: ["negro", "negro", "rojo"], 30: ["rojo", "negro", "rojo"],
    31: ["negro", "rojo", "rojo"], 32: ["rojo", "negro", "rojo"], 33: ["negro", "negro", "rojo"],
    34: ["rojo", "rojo", "rojo"], 35: ["negro", "negro", "negro"], 36: ["rojo", "rojo", "rojo"]
}

# -----------------------
# Estado global (manejado por funciones)
# -----------------------
historial_numeros: List[int] = []
config = {
    "tipo_ruleta": "Física",
    "tipo_juego": "Contra humanos",
    "usar_martingala": False,
    "modo_martingala": 1,      # 1 = conteo, 2 = escalonada
    "valor_apuesta_base": 1000,
    "niveles_martingala": [500, 1000, 2000, 4000, 8000, 16000]
}

# Variables internas del sistema de patrones
patron_activo: bool = False
patron_actual: List[str] = []
etapa_actual: int = 0  # 0=C,1=D,2=E

# Variables martingala (estado de simulación)
saldo_martingala: float = 0.0
nivel_martingala: int = 0
apuesta_actual: int = 0


# -----------------------
# Utilidades de archivo
# -----------------------
def guardar_linea_txt(texto: str, archivo: str = HISTORIAL_TXT) -> None:
    """Agrega una línea al archivo de historial (crea si no existe)."""
    try:
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(texto + "\n")
    except Exception as e:
        print(f"⚠ Error guardando en {archivo}: {e}")


def exportar_historial_csv(historial: List[Tuple[int, str, str]], archivo: str = HISTORIAL_CSV) -> None:
    """Exporta el historial a CSV. historial es lista de tuplas (numero, color, resultado)."""
    try:
        with open(archivo, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Número", "Color", "Resultado"])
            writer.writerows(historial)
        print(f"✅ Historial exportado a {archivo}")
    except Exception as e:
        print(f"⚠ Error exportando CSV: {e}")


# -----------------------
# Configuración y menú
# -----------------------
def configurar_entorno() -> None:
    """Pide al usuario la configuración básica (tipo ruleta, oponente, martingala)."""
    global config, apuesta_actual, nivel_martingala, saldo_martingala
    print("\n=== CONFIGURACIÓN INICIAL ===")

    # Tipo de ruleta
    eleccion = input("Tipo de ruleta: a) Física  b) Virtual  (elije a/b) : ").strip().lower()
    if eleccion == "b":
        config["tipo_ruleta"] = "Virtual"
    else:
        config["tipo_ruleta"] = "Física"

    # Tipo de juego
    eleccion = input("Tipo de oponente: a) Contra humanos  b) Contra la máquina  (a/b): ").strip().lower()
    if eleccion == "b":
        config["tipo_juego"] = "Contra la máquina"
    else:
        config["tipo_juego"] = "Contra humanos"

    # Martingala
    usar = input("¿Deseas usar simulación martingala durante esta sesión? (s/n): ").strip().lower()
    config["usar_martingala"] = usar == "s"
    if config["usar_martingala"]:
        print("\nTipos de simulación de martingala:")
        print("1) Conteo básico (+1 / -1)")
        print("2) Martingala escalonada (niveles)")
        modo = input("Elige (1/2): ").strip()
        config["modo_martingala"] = 2 if modo == "2" else 1

        if config["modo_martingala"] == 2:
            try:
                base = int(input("Ingresa el valor base de la martingala (ej. 500): ").strip())
                # genera 6 niveles (por defecto)
                config["valor_apuesta_base"] = base
                config["niveles_martingala"] = [base * (2 ** i) for i in range(6)]
            except Exception:
                print("⚠ Valor inválido. Se usan niveles por defecto.")
        else:
            try:
                base = int(input("Ingresa el valor base de la apuesta (ej. 1000): ").strip())
                config["valor_apuesta_base"] = base
            except Exception:
                print("⚠ Valor inválido. Se usa 1000 por defecto.")

        # inicializar estado martingala
        apuesta_actual = config["valor_apuesta_base"]
        saldo_martingala = 0.0
        nivel_martingala = 0

    print(f"\n🎮 Configuración aplicada: Ruleta {config['tipo_ruleta']}, jugando {config['tipo_juego']}")
    if config["usar_martingala"]:
        modo = "Conteo" if config["modo_martingala"] == 1 else "Escalonada"
        print(f"🔀 Martingala activada ({modo}). Apuesta base: {config['valor_apuesta_base']}")


def mostrar_menu() -> None:
    """Imprime el menú principal."""
    print("\n--- MENÚ RULETA ---")
    print("1. Ingresar número de ruleta")
    print("2. Cargar números desde archivo")
    print("3. Ver estadísticas de colores")
    print("4. Ver top 15 números más frecuentes")
    print("5. Ver configuración actual")
    print("6. Exportar historial a CSV")
    print("7. Salir")


# -----------------------
# Funciones estadísticas
# -----------------------
def contar_colores(historial: List[int]) -> Dict[str, int]:
    """Cuenta la frecuencia de cada color en el historial de números."""
    contador = {"rojo": 0, "negro": 0, "verde": 0}
    for n in historial:
        color = RULETA_COLORES.get(n, "desconocido")
        if color in contador:
            contador[color] += 1
    return contador


def top_numeros(historial: List[int], top: int = 15) -> List[Tuple[int, int]]:
    """Devuelve los top N números más frecuentes como lista de tuplas (numero, veces)."""
    frecuencia = Counter(historial)
    return frecuencia.most_common(top)


# -----------------------
# Lógica de patrones
# -----------------------
def analizar_patron(numero: int) -> str:
    """
    Analiza el patrón (C, D, E) para el número ingresado.
    Comportamiento:
     - Si cae 0 -> reinicia patrón.
     - Si no hay patrón activo -> activa patrón del número actual y evalúa etapa C.
     - Si hay patrón activo -> compara el color actual con la etapa esperada.
    Devuelve un mensaje con el resultado.
    """
    global patron_activo, patron_actual, etapa_actual

    if numero == 0:
        patron_activo = False
        patron_actual = []
        etapa_actual = 0
        return "Cayó 0. El patrón se reinicia automáticamente."

    color_real = RULETA_COLORES.get(numero, "desconocido")
    # garantía: si el número no tiene patrón definido, lo tratamos como reinicio/ignore
    if numero not in PATRON_COLORES:
        patron_activo = False
        patron_actual = []
        etapa_actual = 0
        return f"Número {numero} sin patrón definido. Se reinicia."

    # Si no hay patrón activo, activamos el del número actual
    if not patron_activo:
        patron_actual = PATRON_COLORES[numero].copy()
        patron_activo = True
        etapa_actual = 0
        esperado = patron_actual[etapa_actual]
        if color_real == esperado:
            etapa_actual += 1
            return f"Patrón activado con número {numero}. Acierto en etapa C. Esperando etapa D..."
        else:
            patron_activo = False
            patron_actual = []
            etapa_actual = 0
            return f"Patrón activado con número {numero}. Fallo en etapa C. Se reinicia."

    # Si ya había patrón activo, comparamos con la etapa correspondiente
    if etapa_actual >= 3:
        # Si por alguna razón está en 3 o más, reiniciamos
        patron_activo = False
        patron_actual = []
        etapa_actual = 0
        return "El patrón ya había finalizado. Se reinicia."

    esperado = patron_actual[etapa_actual]
    if color_real == esperado:
        etapa_actual += 1
        if etapa_actual == 3:
            # Patrón completado exitosamente
            patron_activo = False
            patron_actual = []
            etapa_actual = 0
            return "✅ Acierto en etapa E. ¡Patrón completo exitoso! Se reinicia desde C."
        else:
            letra_actual = chr(67 + etapa_actual - 1)  # C=67
            letra_siguiente = chr(67 + etapa_actual)
            proximo = patron_actual[etapa_actual]
            return f"✅ Acierto en etapa {letra_actual}. Próximo color esperado: {proximo} (etapa {letra_siguiente})"
    else:
        fallo_letra = chr(67 + etapa_actual)
        mensaje = f"❌ Fallo en etapa {fallo_letra}. Color esperado: {esperado}. Salió: {color_real}. Se reinicia."
        # Reiniciamos el estado del patrón
        patron_activo = False
        patron_actual = []
        etapa_actual = 0
        # añadimos nota especial si el fallo fue en E (útil para martingala)
        if fallo_letra == "E":
            mensaje += " [fallo_etapa_E]"
        return mensaje


# -----------------------
# Lógica Martingala (simulación)
# -----------------------
def inicializar_martingala() -> None:
    """Inicializa variables de simulación martingala según config."""
    global apuesta_actual, saldo_martingala, nivel_martingala
    apuesta_actual = config["valor_apuesta_base"]
    saldo_martingala = 0.0
    nivel_martingala = 0


def procesar_resultado_martingala(resultado_patron: str) -> None:
    """
    Actualiza el estado de la martingala según el resultado del patrón.
    - En modo 1 (conteo): saldo +1 / -1.
    - En modo 2 (escalonada): se suman o restan montos según niveles.
    Observación: por diseño de la app, solo se aplica martingala cuando se entra en etapa E
    (o cuando el resultado contiene 'etapa E' o 'Acierto en etapa E'/'Fallo en etapa E').
    """
    global saldo_martingala, apuesta_actual, nivel_martingala

    if not config["usar_martingala"]:
        return

    modo = config["modo_martingala"]
    txt = resultado_patron.lower()

    # detectamos si hubo acierto o fallo en etapa E
    acierto_e = "acierto en etapa e" in txt or "acierto en etapa e." in txt or "patrón completo exitoso" in txt
    fallo_e = "fallo_etapa_e" in txt or "fallo en etapa e" in txt or "fallo en etapa e." in txt

    if modo == 1:
        # conteo simple
        if acierto_e:
            saldo_martingala += 1
        elif fallo_e:
            saldo_martingala -= 1
    else:
        # modo escalonado
        if acierto_e:
            # Gana: se suma la apuesta actual y se reinicia nivel
            saldo_martingala += apuesta_actual
            nivel_martingala = 0
            apuesta_actual = config["niveles_martingala"][nivel_martingala]
        elif fallo_e:
            # Pierde: resta apuesta y sube de nivel
            saldo_martingala -= apuesta_actual
            nivel_martingala += 1
            if nivel_martingala >= len(config["niveles_martingala"]):
                # alcanza nivel máximo: queda en el último
                nivel_martingala = len(config["niveles_martingala"]) - 1
            apuesta_actual = config["niveles_martingala"][nivel_martingala]


# -----------------------
# Entrada / Carga de datos
# -----------------------
def ingresar_numero_interactivo() -> Optional[Tuple[int, str, str]]:
    """
    Pide al usuario un número (0-36). Devuelve (numero, color, resultado_patron)
    o None si el usuario decide salir.
    """
    entrada = input("Ingresa el número que salió (0-36), o escribe 'salir' para volver al menú: ").strip().lower()
    if entrada == "salir":
        return None
    if not entrada.isdigit():
        print("Entrada no válida: debe ser un número entre 0 y 36.")
        return None
    numero = int(entrada)
    if numero < 0 or numero > 36:
        print("Número fuera de rango (0-36).")
        return None

    # registrar en memoria
    historial_numeros.append(numero)
    color = RULETA_COLORES.get(numero, "desconocido")
    resultado = analizar_patron(numero)
    # guardar en txt
    linea = f"Número: {numero}, Color: {color}, Resultado patrón: {resultado}"
    guardar_linea_txt(linea)
    # procesar martingala
    procesar_resultado_martingala(resultado)
    # mostrar información resumida al usuario
    print(f"Número {numero} ({color}) agregado.")
    print("▶", resultado)
    if config["usar_martingala"]:
        if config["modo_martingala"] == 1:
            print(f"📊 Saldo martingala (conteo): {saldo_martingala}")
        else:
            print(f"📊 Saldo martingala: {saldo_martingala}  |  Próxima apuesta sugerida: ${apuesta_actual}")
    return numero, color, resultado


def cargar_numeros_desde_archivo(nombre_archivo: str) -> List[Tuple[int, str, str]]:
    """
    Lee un archivo de texto con números separados por comas o saltos de línea,
    filtra los válidos (0-36), los agrega al historial y devuelve lista de tuplas
    (numero, color, resultado).
    """
    leidos = []
    if not os.path.exists(nombre_archivo):
        print("Archivo no encontrado. Asegúrate de que esté en la misma carpeta.")
        return leidos

    try:
        with open(nombre_archivo, "r", encoding="utf-8") as f:
            contenido = f.read()
    except Exception as e:
        print(f"Error leyendo el archivo: {e}")
        return leidos

    # reemplazamos saltos de línea por comas para facilitar split
    tokens = [t.strip() for t in contenido.replace("\n", ",").split(",") if t.strip()]
    for t in tokens:
        if t.isdigit():
            n = int(t)
            if 0 <= n <= 36:
                historial_numeros.append(n)
                color = RULETA_COLORES.get(n, "desconocido")
                resultado = analizar_patron(n)
                guardar_linea_txt(f"Número: {n}, Color: {color}, Resultado patrón: {resultado}")
                procesar_resultado_martingala(resultado)
                leidos.append((n, color, resultado))
    print(f"{len(leidos)} números cargados desde {nombre_archivo}.")
    return leidos


# -----------------------
# Función principal
# -----------------------
def main() -> None:
    """Ciclo principal de la aplicación."""
    global saldo_martingala, apuesta_actual

    configurar_entorno()
    if config["usar_martingala"]:
        inicializar_martingala()

    # Mantener una estructura temporal para exportar CSV si el usuario lo desea
    historial_para_csv: List[Tuple[int, str, str]] = []

    while True:
        mostrar_menu()
        opcion = input("Elige una opción: ").strip()
        if opcion == "1":
            # Permitir múltiples entradas hasta 'salir'
            while True:
                resultado = ingresar_numero_interactivo()
                if resultado is None:
                    break
                historial_para_csv.append(resultado)

        elif opcion == "2":
            archivo = input("Ingresa el nombre del archivo (ej. numeros_ruleta.txt): ").strip()
            cargados = cargar_numeros_desde_archivo(archivo)
            historial_para_csv.extend(cargados)

        elif opcion == "3":
            cont = contar_colores(historial_numeros)
            print("\nEstadísticas de colores:")
            for color, cantidad in cont.items():
                print(f" - {color.capitalize():6}: {cantidad}")

        elif opcion == "4":
            top = top_numeros(historial_numeros)
            print("\nTop 15 números más frecuentes:")
            for numero, veces in top:
                print(f" - Número {numero:2}: {veces} veces")

        elif opcion == "5":
            print("\n🛠️ Configuración actual:")
            print(f" - Tipo de ruleta: {config['tipo_ruleta']}")
            print(f" - Tipo de juego : {config['tipo_juego']}")
            print(f" - Martingala    : {'Activada' if config['usar_martingala'] else 'Desactivada'}")
            if config["usar_martingala"]:
                modo = "Conteo" if config["modo_martingala"] == 1 else "Escalonada"
                print(f"   - Modo        : {modo}")
                print(f"   - Apuesta base: {config['valor_apuesta_base']}")
                if config["modo_martingala"] == 2:
                    print(f"   - Niveles     : {config['niveles_martingala']}")
                if config["modo_martingala"] == 2:
                    print(f"   - Próx apuesta: ${apuesta_actual}")
                else:
                    print(f"   - Saldo sim.  : {saldo_martingala}")

        elif opcion == "6":
            # Exportar el historial que hemos ido capturando en la sesión
            if not historial_para_csv:
                # intentar construir a partir del archivo txt guardado
                print("No hay historial en memoria de la sesión. Creando CSV desde el txt existente...")
                # leer historial_txt
                datos_csv = []
                if os.path.exists(HISTORIAL_TXT):
                    with open(HISTORIAL_TXT, "r", encoding="utf-8") as f:
                        for linea in f:
                            linea = linea.strip()
                            # intentar parsear: Número: X, Color: Y, Resultado patrón: Z
                            try:
                                partes = linea.split(",")
                                numero = int(partes[0].split(":")[1].strip())
                                color = partes[1].split(":")[1].strip()
                                resultado = partes[2].split(":", 1)[1].strip()
                                datos_csv.append((numero, color, resultado))
                            except Exception:
                                # linea no parsable -> se ignora
                                continue
                    if datos_csv:
                        exportar_historial_csv(datos_csv)
                    else:
                        print("No se encontró información válida en el txt.")
                else:
                    print("No existe historial .txt para convertir.")
            else:
                exportar_historial_csv(historial_para_csv)

        elif opcion == "7":
            print("Saliendo del programa. ¡Hasta pronto!")
            break

        else:
            print("Opción no válida. Intenta de nuevo.")


# -----------------------
# Punto de entrada
# -----------------------
if __name__ == "__main__":
    main()
